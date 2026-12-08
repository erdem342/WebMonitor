from pydantic import BaseModel, HttpUrl, ConfigDict, Field, field_validator
from datetime import datetime
from typing import Optional


class SiteCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    url: HttpUrl

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Название сайта не может быть пустым")

        return value


class SiteResponse(BaseModel):
    id: int
    name: str
    url: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CheckHistoryResponse(BaseModel):
    id: int
    site_id: int
    status_code: Optional[int] = None
    response_time: Optional[float] = None
    is_available: bool
    checked_at: datetime
    error_message: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
