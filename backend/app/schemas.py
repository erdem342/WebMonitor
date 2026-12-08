from pydantic import BaseModel, HttpUrl, ConfigDict
from datetime import datetime
from typing import Optional


# Данные для добавления сайта
class SiteCreate(BaseModel):
    name: str
    url: HttpUrl


# Данные сайта в ответе API
class SiteResponse(BaseModel):
    id: int
    name: str
    url: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Данные одной проверки
class CheckHistoryResponse(BaseModel):
    id: int
    site_id: int
    status_code: Optional[int] = None
    response_time: Optional[float] = None
    is_available: bool
    checked_at: datetime
    error_message: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)