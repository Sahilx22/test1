from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Literal
from pydantic import Field as field


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str = field(min_length=8, max_length=72)
    role: Literal["manager", "developer"]


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
