from sqlmodel import Session, select

from app.core.security import get_password_hash
from app.models.user import User

import logging

logger = logging.getLogger("router")

def create_default_user(session: Session) -> None:
	"""Create a default user if it does not exist."""

	default_username = "admin"
	default_password = "admin123"

	user = session.exec(select(User).where(User.username == default_username)).first()
	if not user:
		hashed_password = get_password_hash(default_password)
		new_user = User(username=default_username, hashed_password=hashed_password)
		session.add(new_user)
		session.commit()
		session.refresh(new_user)