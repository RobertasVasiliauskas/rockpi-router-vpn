from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.security import ALGORITHM, SECRET_KEY
from app.models.user import User
from app.schemas.token import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login")


def verify_token(token: str) -> TokenData:
	try:
		payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
		username: str = payload.get("sub")
		if username is None:
			raise credentials_exception()
		return TokenData(username=username)
	except JWTError:
		raise credentials_exception()


def credentials_exception():
	return HTTPException(
		status_code=status.HTTP_401_UNAUTHORIZED,
		detail="Invalid authentication credentials",
		headers={"WWW-Authenticate": "Bearer"},
	)


def get_current_user(
	token: str = Depends(oauth2_scheme),
	session: Session = Depends(get_session),
) -> User:
	token_data = verify_token(token)
	user = session.exec(select(User).where(User.username == token_data.username)).first()
	if not user:
		raise credentials_exception()
	return user
