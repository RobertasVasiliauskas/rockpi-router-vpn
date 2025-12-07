import os
from datetime import datetime, timedelta, timezone

import dotenv
from jose import jwt
from passlib.context import CryptContext

# Load environment variables from .env file
dotenv.load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
	raise ValueError("SECRET_KEY environment variable is not set.")

# Define the algorithm and token expiration time

ALGORITHM = os.getenv("ALGORITHM")
if not ALGORITHM:
	raise ValueError("ALGORITHM environment variable is not set.")

ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
	"""Verify a plain password against a hashed password."""
	return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
	"""Hash a password using bcrypt."""
	return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
	"""Create a JWT access token."""
	to_encode = data.copy()
	if expires_delta:
		expire = datetime.now(timezone.utc) + expires_delta
	else:
		expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
	to_encode.update({"exp": expire})
	return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
