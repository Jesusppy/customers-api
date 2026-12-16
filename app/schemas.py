from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import CustomerStatus


class CustomerCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(pattern=r"\S")
    email: EmailStr


class CustomerStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: CustomerStatus


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    status: CustomerStatus
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def as_utc(cls, value: datetime) -> datetime:
        # SQLite devuelve sin zona horaria las fechas almacenadas en UTC.
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
