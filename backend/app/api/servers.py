

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session
from app.core.auth import get_current_user
from app.core.database import get_session
from app.models.user import User

from app.services.country_service import get_all_countries, get_all_cities, get_cities_by_country, get_city_coordinates, connect_to_country, connect_to_city, disconnect, get_status

server_router = APIRouter()

@server_router.get("/servers/countries")
def get_countries(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Get a list of all countries with servers"""
    countries = get_all_countries(session)
    return countries

@server_router.get("/servers/cities")
def get_cities(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Get a list of all cities with servers"""
    cities = get_all_cities(session)
    return cities

@server_router.get("/servers/{country}/cities")
def get_cities(country: str, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Get a list of cities for a given country"""
    cities = get_cities_by_country(session, country)
    return cities

@server_router.get("/servers/{city}/city-coordinates")
def get_city_coords(city: str, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Get the coordinates of a given city by ID"""
    coords = get_city_coordinates(session, city)
    if coords:
        return {"latitude": coords[0], "longitude": coords[1]}
    raise HTTPException(status_code=404, detail="City not found")

@server_router.get("/servers/status")
def get_conncetion_status(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Get the current connection status"""
    status = get_status()
    return {"status": status}

@server_router.get("/servers/{country}/cities")
async def get_cities(country: str, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Get a list of cities for a given country"""
    cities = get_cities_by_country(session, country)
    return {"cities": cities}

@server_router.get("/servers/{city}/city-coordinates")
async def get_city_coords(city: str, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Get the coordinates of a given city by ID"""
    coords = get_city_coordinates(session, city)
    if coords:
        return {"latitude": coords[0], "longitude": coords[1]}
    raise HTTPException(status_code=404, detail="City not found")

@server_router.get("/servers/status")
async def get_connection_status(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Simulating your raw output
    raw = get_status() 
    
    parsed_data = {}

    for line in raw.strip().split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            parsed_data[key.strip()] = value.strip()

    return parsed_data


    
@server_router.post("/servers/connect/country/{country}")
async def connect_country(country: str, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Connect to a server in a given country"""
    success = connect_to_country(country)

    if success is None or success is False:
        raise HTTPException(status_code=404, detail="No servers available in the specified country")

    return {"success": success}


@server_router.post("/servers/connect/city/{city}")
async def connect_city(city: str, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Connect to a server in a given city"""
    success = connect_to_city(city)

    if success is None or success is False:
        raise HTTPException(status_code=404, detail="No servers available in the specified city")

    return {"success": success}

@server_router.post("/servers/disconnect")
async def disconnect_vpn(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """Disconnect from the current server"""
    success = disconnect()

    if success is None or success is False:
        raise HTTPException(status_code=404, detail="No active connection to disconnect")

    return {"success": success}