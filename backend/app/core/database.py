import os
from typing import Iterator

import dotenv
from sqlmodel import Session, SQLModel, create_engine

# Load environment variables from .env file
dotenv.load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
	raise ValueError("DATABASE_URL environment variable is not set.")

# Create the database engine
engine = create_engine(DATABASE_URL)


def create_db_and_tables() -> None:
	"""Create the database and tables if they do not exist."""
	SQLModel.metadata.create_all(engine)


def drop_db_and_tables() -> None:
	"""Drop the database and tables."""
	SQLModel.metadata.drop_all(engine)


def get_session() -> Iterator[Session]:
	"""Get a new SQLModel session."""
	with Session(engine) as session:
		yield session
