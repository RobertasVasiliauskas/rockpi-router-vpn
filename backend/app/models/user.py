from typing import Optional

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	username: str = Field(index=True, unique=True, max_length=50)
	hashed_password: str = Field(max_length=256)

	def __repr__(self):
		return f"User(id={self.id}, username='{self.username}', email='{self.email}')"