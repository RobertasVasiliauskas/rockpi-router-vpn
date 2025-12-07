from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from pydantic.networks import IPvAnyAddress
from typing import List
import subprocess
import yaml
import os
import shutil

# Importy z Twojego projektu
from app.core.auth import get_current_user
from app.models.user import User

settings_router = APIRouter()

# --- PLIKI KONFIGURACYJNE ---
NETPLAN_FILE = "/etc/netplan/10-dhcp-all-interfaces.yaml"
DNSMASQ_FILE = "/etc/dnsmasq.conf"

# --- MODELE PYDANTIC ---
class IpConfig(BaseModel):
    ip: IPvAnyAddress

class UpstreamDnsRequest(BaseModel):
    servers: List[IPvAnyAddress]  # np. ["1.1.1.1", "8.8.8.8"]

# --- FUNKCJE POMOCNICZE ---

def load_netplan():
    """
    Wczytuje plik Netplan. 
    Zabezpieczenie: Jeśli plik jest uszkodzony/pusty, rzuca błąd, zamiast zwracać pusty obiekt (co skasowałoby config).
    """
    if not os.path.exists(NETPLAN_FILE):
        # Tylko jeśli plik fizycznie nie istnieje, tworzymy szkielet zgodny z Twoim stylem
        return {"network": {"version": 2, "renderer": "networkd", "ethernets": {}}}
    
    try:
        with open(NETPLAN_FILE, "r") as f:
            data = yaml.safe_load(f)
            
        if data is None:
            raise ValueError("File is empty")
            
        # Upewniamy się, że główne klucze istnieją
        if "network" not in data: data["network"] = {"version": 2, "renderer": "networkd"}
        if "ethernets" not in data["network"]: data["network"]["ethernets"] = {}
        # Nie wymuszamy 'wifis', bo Ty trzymasz wszystko w ethernets
        
        return data
    except Exception as e:
        print(f"Netplan load error: {e}")
        raise HTTPException(status_code=500, detail="Critical: Could not load Netplan config.")

def save_netplan(data):
    """Zapisuje Netplan z kopią zapasową (Backup)."""
    try:
        # 1. Backup
        if os.path.exists(NETPLAN_FILE):
            shutil.copy(NETPLAN_FILE, f"{NETPLAN_FILE}.bak")
        
        # 2. Zapis
        with open(NETPLAN_FILE, "w") as f:
            yaml.dump(data, f, default_flow_style=False)
            
        # 3. Aplikacja
        subprocess.run(["netplan", "apply"], check=True)
        
    except Exception as e:
        # Próba przywrócenia w razie błędu
        if os.path.exists(f"{NETPLAN_FILE}.bak"):
            shutil.copy(f"{NETPLAN_FILE}.bak", NETPLAN_FILE)
        raise HTTPException(status_code=500, detail=f"Failed to save/apply netplan: {str(e)}")

def restart_services():
    try:
        subprocess.run(["systemctl", "restart", "dnsmasq"], check=True)
        subprocess.run(["netplan", "apply"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Service restart error: {e}")

# ==================================================================
# 1. LISTA INTERFEJSÓW
# ==================================================================

@settings_router.get("/settings/interfaces", summary="List physical interfaces")
async def list_interfaces(user: User = Depends(get_current_user)):
    try:
        result = subprocess.run(["ls", "/sys/class/net"], capture_output=True, text=True)
        all_ifaces = result.stdout.split()
        physical = [
            i for i in all_ifaces 
            if not any(x in i for x in ["lo", "tun", "br", "docker", "veth", "nordlynx"])
        ]
        return {"interfaces": physical}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================================================================
# 2. KONFIGURACJA LAN (IP + DHCP)
# ==================================================================

@settings_router.get("/settings/lan/{iface_name}/ip", summary="Get IP for specific interface")
async def get_interface_ip(iface_name: str, user: User = Depends(get_current_user)):
    try:
        netplan = load_netplan()
        
        # Szukamy interfejsu w ethernets (głównie) lub wifis (jeśli jednak tam trafił)
        ethernets = netplan["network"].get("ethernets", {})
        wifis = netplan["network"].get("wifis", {})
        
        config = ethernets.get(iface_name) or wifis.get(iface_name)
        
        if not config:
            # Fallback do systemu
            cmd = f"ip -4 addr show {iface_name} | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){{3}}'"
            sys_check = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if sys_check.stdout.strip():
                return {"interface": iface_name, "ip": sys_check.stdout.strip(), "source": "system"}
            return {"interface": iface_name, "ip": None, "source": "none"}

        addresses = config.get("addresses", [])
        if addresses:
            # Zwracamy samo IP bez maski (np. 192.168.50.1)
            return {"interface": iface_name, "ip": addresses[0].split("/")[0], "source": "netplan"}
        
        return {"interface": iface_name, "ip": None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@settings_router.post("/settings/lan/{iface_name}/ip", summary="Set IP and Configure DNSMasq")
async def set_interface_ip(iface_name: str, config: IpConfig, user: User = Depends(get_current_user)):
    """
    Ustawia IP zachowując Twoją strukturę (wszystko w ethernets).
    """
    try:
        # --- KROK 1: NETPLAN ---
        netplan = load_netplan()
        
        # Logika wyboru sekcji:
        # 1. Jeśli interfejs już jest w 'wifis', zostaje w 'wifis'.
        # 2. W PRZECIWNYM RAZIE wchodzi do 'ethernets' (zgodnie z Twoim configiem).
        section = "ethernets"
        if iface_name in netplan["network"].get("wifis", {}):
            section = "wifis"
        
        # Upewniamy się, że sekcja istnieje w słowniku
        if section not in netplan["network"]:
            netplan["network"][section] = {}

        # Pobieramy (lub tworzymy) konfigurację tego konkretnego interfejsu
        # Dzięki temu NIE KASUJEMY innych pól (jak macaddress: "...")
        if iface_name not in netplan["network"][section]:
            netplan["network"][section][iface_name] = {}
            
        iface_config = netplan["network"][section][iface_name]

        # Aktualizujemy TYLKO adresy i dhcp, resztę (macaddress, renderer) zostawiamy
        iface_config["addresses"] = [f"{config.ip}/24"]
        iface_config["dhcp4"] = False
        
        # Zapisujemy bezpiecznie
        save_netplan(netplan)

        # --- KROK 2: DNSMASQ (Twój format) ---
        subnet_parts = config.ip.split(".")[:3]
        prefix = ".".join(subnet_parts)
        new_start = f"{prefix}.50"
        new_end = f"{prefix}.150"

        new_lines = []
        if os.path.exists(DNSMASQ_FILE):
            with open(DNSMASQ_FILE, "r") as f:
                for line in f:
                    # Usuwamy stare wpisy dla TEGO interfejsu
                    if iface_name in line and any(k in line for k in ["interface=", "interface:", "dhcp-range", "dhcp-option"]):
                        continue
                    new_lines.append(line)
        
        # Dodajemy blok konfiguracyjny
        new_lines.append(f"\n# --- Config for {iface_name} ---\n")
        new_lines.append(f"interface={iface_name}\n")
        new_lines.append(f"dhcp-range=interface:{iface_name},{new_start},{new_end},12h\n")
        new_lines.append(f"dhcp-option=interface:{iface_name},3,{config.ip}\n")
        new_lines.append(f"dhcp-option=interface:{iface_name},6,{config.ip}\n")
        
        with open(DNSMASQ_FILE, "w") as f:
            f.writelines(new_lines)

        # --- KROK 3: Restart ---
        restart_services()

        return {
            "message": f"Interface {iface_name} configured.",
            "ip": config.ip,
            "dhcp_range": f"{new_start} - {new_end}"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Configuration failed: {str(e)}")


# ==================================================================
# 3. UPSTREAM DNS
# ==================================================================

@settings_router.get("/settings/upstream_dns", summary="Get Upstream DNS servers")
async def get_upstream_dns(user: User = Depends(get_current_user)):
    servers = []
    if os.path.exists(DNSMASQ_FILE):
        with open(DNSMASQ_FILE, "r") as f:
            for line in f:
                if line.startswith("server=") and "/" not in line:
                    servers.append(line.strip().split("=")[1])
    return {"servers": servers}

@settings_router.post("/settings/upstream_dns", summary="Set Upstream DNS servers")
async def set_upstream_dns(req: UpstreamDnsRequest, user: User = Depends(get_current_user)):
    try:
        new_lines = []
        if os.path.exists(DNSMASQ_FILE):
            with open(DNSMASQ_FILE, "r") as f:
                for line in f:
                    if line.startswith("server=") and "/" not in line:
                        continue
                    new_lines.append(line)
        
        new_lines.append("\n# Upstream DNS\n")
        for s in req.servers:
            new_lines.append(f"server={s}\n")
            
        with open(DNSMASQ_FILE, "w") as f:
            f.writelines(new_lines)
            
        restart_services()
        return {"message": f"Upstream DNS updated to {req.servers}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================================================================
# 4. WAN GATEWAY (Tylko odczyt)
# ==================================================================

@settings_router.get("/settings/wan_gateway", summary="Get current WAN Gateway")
async def get_wan_gateway(user: User = Depends(get_current_user)):
    try:
        result = subprocess.run("ip route show default dev end0", shell=True, capture_output=True, text=True)
        if "via" in result.stdout:
            parts = result.stdout.split()
            idx = parts.index("via")
            return {"gateway_ip": parts[idx+1]}
        return {"gateway_ip": "DHCP/Unknown"}
    except Exception as e:
        return {"error": str(e)}