from sqlmodel import Session, select

import subprocess

from app.models.country import Country
from app.models.city import City

import logging

import pycountry
from geopy.geocoders import Nominatim

logger = logging.getLogger("router")

def get_all_countries(session: Session) -> list[Country]:
    """Retrieve all countries from the database"""
    countries = session.exec(select(Country)).all()
    return list(countries)


def get_all_cities(session: Session) -> list[City]:
    """Retrieve all cities from the database"""
    cities = session.exec(select(City)).all()
    return list(cities)

def get_cities_by_country(session: Session, country: str) -> list[City]:
    """Retrieve all cities for a given country from the database"""
    statement = select(City).join(Country, City.country_id == Country.id).where(Country.name == country)
    cities = session.exec(statement).all()
    return list(cities)


def get_city_coordinates(session: Session, city: str) -> tuple[float, float] | None:
    """Retrieve the coordinates (latitude, longitude) for a given city name"""
    db_city = session.exec(select(City).where(City.name == city)).first()
    if db_city and db_city.lat is not None and db_city.lon is not None:
        return (db_city.lat, db_city.lon)
    return None

def get_status() -> str:
    """Get the current connection status"""
    res = subprocess.run(["nordvpn", "status"], capture_output=True, text=True)
    if res.returncode == 0:
        return res.stdout.strip()
    logger.error(f"Failed to get status: {res.stderr}")
    return "Unknown"

def connect_to_country(country: str) -> bool:
    """Connect to a server in the specified country using NordVPN"""
    res = subprocess.run(["nordvpn", "connect", country], capture_output=True, text=True)
    if res.returncode == 0:
        logger.info(f"Connected to {country} successfully.")
        return True
    else:
        logger.error(f"Failed to connect to {country}: {res.stderr}")
        return False
    
def connect_to_city(city: str) -> bool:
    """Connect to a server in the specified city using NordVPN"""
    res = subprocess.run(["nordvpn", "connect", city], capture_output=True, text=True)
    if res.returncode == 0:
        logger.info(f"Connected to {city} successfully.")
        return True
    else:
        logger.error(f"Failed to connect to {city}: {res.stderr}")
        return False
    
def disconnect() -> bool:
    """Disconnect from the current NordVPN server"""
    res = subprocess.run(["nordvpn", "disconnect"], capture_output=True, text=True)
    if res.returncode == 0:
        logger.info("Disconnected successfully.")
        return True
    else:
        logger.error(f"Failed to disconnect: {res.stderr}")
        return False


def populate_country_table(session: Session) -> None:
    """Populate the country table"""

    res = subprocess.run(["nordvpn", "countries"], capture_output=True, text=True)

    if res.returncode == 0:
        lines = res.stdout.splitlines()
        for line in lines:
            if line.strip() and not line.startswith('*'):
                parts = line.split()
                for country_name in parts:
                    try:
                        country = pycountry.countries.get(name=country_name)
                        if country:
                            code = country.alpha_2
                            db_country = session.exec(select(Country).where(Country.name == country_name)).first()
                            if not db_country:
                                new_country = Country(name=country_name, code=code)
                                session.add(new_country)
                        else:
                            logger.warning(f"Country '{country_name}' not found in pycountry")
                    except Exception as e:
                        logger.error(f"Error processing country '{country_name}': {e}")
        session.commit()
    else:
        logger.error(f"Failed to retrieve countries: {res.stderr}")

def populate_city_table(session: Session) -> None:
    """Populate the city table for all countries using NordVPN cities and geocode coordinates."""

    geolocator = Nominatim(user_agent="router_api")

    countries = session.exec(select(Country)).all()
    for country in countries:
        nordvpn_country_name = country.name.replace(" ", "_")
        res = subprocess.run(["nordvpn", "cities", nordvpn_country_name], capture_output=True, text=True)
        print(res)
        if res.returncode == 0:
            lines = res.stdout.splitlines()
            for line in lines:
                if line.strip() and not line.startswith('*'):
                    parts = line.split()
                    for city_name in parts:
                        # Check if city already exists
                        existing_city = session.exec(
                            select(City).where(City.name == city_name, City.country_id == country.id)
                        ).first()
                        if not existing_city:
                            # Geocode to get coordinates
                            try:
                                location = geolocator.geocode(f"{city_name}, {country.name}")
                                if location:
                                    lat, lon = location.latitude, location.longitude
                                    new_city = City(name=city_name, country_id=country.id, lat=lat, lon=lon)
                                    session.add(new_city)
                                else:
                                    logger.warning(f"Could not geocode {city_name}, {country.name}")
                            except Exception as e:
                                logger.error(f"Error geocoding {city_name}, {country.name}: {e}")
        else:
            logger.error(f"Failed to retrieve cities for {country.name}: {res.stderr}")
    session.commit()
