from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class EventCreate(BaseModel):
    summary: str = Field(min_length=1, max_length=200)
    start: datetime
    end: datetime
    timezone: str = "Asia/Kolkata"
    description: str = ""

    @field_validator("start", "end")
    @classmethod
    def aware(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Datetime must include a timezone offset")
        if value.tzinfo is not None:
            return value
        return value

class EventUpdate(BaseModel):
    summary: str | None = Field(default=None, max_length=200)
    start: datetime | None = None
    end: datetime | None = None
    timezone: str | None = None
    description: str | None = None

    @field_validator("start", "end")
    @classmethod
    def aware_if_present(cls, value):
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("Datetime must include a timezone offset")
        return value

class ConflictCheck(BaseModel):
    start: datetime
    end: datetime
    timezone: str = "Asia/Kolkata"

    @field_validator("start", "end")
    @classmethod
    def aware(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Datetime must include a timezone offset")
        return value
