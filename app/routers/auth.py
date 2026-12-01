from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db import get_session
from app.models import User, UserCreate, UserPublic
from app.security import hash_password

SessionDep = Annotated[Session, Depends(get_session)]
router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register",status_code=201,response_model=UserPublic)
def register_user(user:UserCreate,session:SessionDep):
    existing_user = session.exec(
        select(User).where(User.username == user.username)
    ).first()
    if existing_user:
        raise HTTPException(status_code=409,detail="Username already exists")
    new_user = User(username=user.username,password_hash=hash_password(user.password))
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user