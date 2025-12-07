from typing import Optional

from sqlmodel import Field, SQLModel


class City(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    country_id: int = Field(foreign_key="country.id")
    lat: float
    lon: float
