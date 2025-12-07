from fastapi import APIRouter, Depends, HTTPException, Form
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from app.core.auth import get_current_user
from app.core.database import get_session
from app.schemas.token import Token
from app.schemas.user import UserLogin
from app.models.user import User
from app.services.auth_service import authenticate_user, change_user_password

import logging

logger = logging.getLogger("router")

auth_router = APIRouter()

@auth_router.get("/me")
def get_user(current_user: User = Depends(get_current_user)):
	return {"username": current_user.username}


@auth_router.post("/login", response_model=Token)
def login(
	form_data: OAuth2PasswordRequestForm = Depends(),
	session: Session = Depends(get_session),
):
	user_login = UserLogin(username=form_data.username, password=form_data.password)
	token = authenticate_user(user_login, session)
	if not token:
		raise HTTPException(status_code=401, detail="Invalid credentials")
	logger.info(f"Logged in user: {form_data.username}")
	return {"access_token": token, "token_type": "bearer"}

@auth_router.post("/change_password", response_model=Token)
def change_password(
    old_password: str = Form(...),
    new_password: str = Form(...),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Verify old password
    user_login = UserLogin(username=current_user.username, password=old_password)
    token = authenticate_user(user_login, session)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid old password")

    # Update to new password
    change_user_password(session, current_user.username, new_password)

    # Return new JWT
    new_token = authenticate_user(
        UserLogin(username=current_user.username, password=new_password),
        session
    )

    return {"access_token": new_token, "token_type": "bearer"}

