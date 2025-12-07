from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.core.security import get_password_hash
from app.schemas.user import UserLogin

import logging

logger = logging.getLogger("router")

def authenticate_user(data: UserLogin, session: Session) -> str:
	"""
	Authenticate a user with username and password.

	Args:
		data (UserLogin): User login data containing username and password.
		session (Session): SQLModel session for database operations.

	Returns:
		str: JWT access token if authentication is successful.
	"""
	user = session.exec(select(User).where(User.username == data.username)).first()
	if not user or not verify_password(data.password, user.hashed_password):
		logger.warning(f"Failed login attempt for user: {data.username}")
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Invalid username or password",
			headers={"WWW-Authenticate": "Bearer"},
		)
	token = create_access_token({"sub": user.username})
	return token


def change_user_password(session: Session, username: str, new_password: str) -> None:
	user = session.exec(select(User).where(User.username == username)).first()
	if user:
		user.hashed_password = get_password_hash(new_password)
		session.add(user)
		session.commit()
		session.refresh(user)
		logger.info(f"Password changed for user: {username}")
	else:
		logger.error(f"Error: User '{username}' not found.")

