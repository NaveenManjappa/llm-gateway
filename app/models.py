
from typing import Optional

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password_hash:str
    role: str = Field(default="user")
    tier: str = Field(default="basic")

class UserCreate(SQLModel):
    username: str
    password: str=Field(min_length=8)

class UserPublic(SQLModel):
    id: int
    username: str
    role: str
    tier: str

class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"