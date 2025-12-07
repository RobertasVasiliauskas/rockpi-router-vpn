from fastapi import APIRouter, Depends
from app.schemas.user import UserDevice
from app.core.auth import get_current_user
from app.models.user import User

import subprocess

user_router = APIRouter()


@user_router.get(
    "/users/devices",
    summary="Get all users connected devices to the router",
    response_model=list[UserDevice],
)
async def get_user_devices(user: User = Depends(get_current_user)):
    """
    Returns a list of devices currently connected to the router, combining
    data from 'iw' (wireless stations) and dnsmasq leases.
    """
    # Step 1: Get connected clients via iw
    iw_output = subprocess.check_output(["iw", "dev", "wlan0", "station", "dump"], text=True)
    devices = []
    current_client = {}
    for line in iw_output.splitlines():
        line = line.strip()
        if line.startswith("Station"):
            if current_client:
                devices.append(current_client)
            current_client = {"mac": line.split()[1]}
        elif line.startswith("rx bytes:"):
            current_client["rx_bytes"] = int(line.split()[2])
        elif line.startswith("tx bytes:"):
            current_client["tx_bytes"] = int(line.split()[2])
        elif line.startswith("signal:"):
            current_client["signal"] = int(line.split()[1])
        elif line.startswith("connected time:"):
            current_client["connected_time"] = int(line.split()[2])
    if current_client:
        devices.append(current_client)

    # Step 2: Load dnsmasq leases
    leases = {}
    try:
        with open("/var/lib/misc/dnsmasq.leases") as f:
            for l in f:
                parts = l.strip().split()
                if len(parts) >= 4:
                    mac = parts[1].lower()
                    ip = parts[2]       # IP is the 3rd field
                    hostname = parts[3] # Hostname is the 4th field
                    leases[mac] = {"ip": ip, "hostname": hostname}
    except FileNotFoundError:
        pass

    # Step 3: Map devices to UserDevice schema
    mapped_devices = []
    for device in devices:
        mac_lower = device["mac"].lower()
        info = leases.get(mac_lower, {"hostname": None, "ip": None})
        mapped_devices.append({
            "device_id": device["mac"],  
            "device_name": info.get("hostname") or "Unknown",  
            "mac_address": device["mac"],
            "ip_address": info.get("ip") or "Unknown",        
            "rx_bytes": device.get("rx_bytes"),
            "tx_bytes": device.get("tx_bytes"),
            "connected_time": device.get("connected_time")
        })

    return mapped_devices
