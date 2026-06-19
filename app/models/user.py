from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, Union
from datetime import datetime


def clean_str(v: Optional[str]) -> Optional[str]:
    return v.strip() if v else None


def clean_lower(v: Optional[str]) -> Optional[str]:
    return v.strip().lower() if v else None


class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    age: Optional[int] = Field(None, ge=0, le=150)
    weight: Optional[float] = Field(None, gt=0)
    height: Optional[float] = Field(None, gt=0)
    goal: Optional[str] = Field(None, max_length=500)
    level: Optional[str] = Field(None, max_length=100)
    sport: Optional[str] = Field(None, max_length=100)

    @field_validator("name")
    @classmethod
    def sanitize_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be empty")
        return v

    @field_validator("goal")
    @classmethod
    def sanitize_goal(cls, v):
        return clean_str(v)

    @field_validator("level")
    @classmethod
    def sanitize_level(cls, v):
        return clean_lower(v)

    @field_validator("sport")
    @classmethod
    def sanitize_sport(cls, v):
        return clean_str(v)


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    age: Optional[int] = Field(None, ge=0, le=150)
    weight: Optional[float] = Field(None, gt=0)
    height: Optional[float] = Field(None, gt=0)
    goal: Optional[str] = Field(None, max_length=500)
    level: Optional[str] = Field(None, max_length=100)
    sport: Optional[str] = Field(None, max_length=100)

    @field_validator("goal")
    @classmethod
    def sanitize_goal(cls, v):
        return clean_str(v)

    @field_validator("level")
    @classmethod
    def sanitize_level(cls, v):
        return clean_lower(v)

    @field_validator("sport")
    @classmethod
    def sanitize_sport(cls, v):
        return clean_str(v)


class UserResponse(UserBase):
    id: str
    clerk_id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserInDB(UserBase):
    id: str
    clerk_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ClerkTokenPayload(BaseModel):
    sub: str
    aud: Union[str, list[str]]
    exp: int
    iat: int