from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class BaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(from_attributes=True)


class UserBase(BaseSchema):
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=255)


class UserRegister(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    role: Optional[str] = "qa_engineer"


class UserLogin(BaseSchema):
    email: EmailStr
    password: str


class UserOut(BaseSchema):
    id: int
    name: str
    email: EmailStr
    role: str
    avatar: Optional[str] = None
    google_id: Optional[str] = None
    profile_picture: Optional[str] = None
    is_active: bool
    email_verified: bool
    last_login: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class UserUpdate(BaseSchema):
    name: Optional[str] = None
    avatar: Optional[str] = None
    profile_picture: Optional[str] = None


class TokenResponse(BaseSchema):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class VerifyOTPRequest(BaseSchema):
    email: EmailStr
    otp: str


class OTPResponse(BaseSchema):
    success: bool
    message: str
    email: EmailStr
    otp: str
