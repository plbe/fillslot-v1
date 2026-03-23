from __future__ import annotations

from datetime import time
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator


class WaitlistCreateRequest(BaseModel):
    patient_id: UUID
    appointment_type: str = Field(min_length=1, max_length=255)
    preferred_weekdays: list[str] | None = None
    preferred_time_from: time | None = None
    preferred_time_to: time | None = None
    provider_id: UUID | None = None
    location_id: UUID | None = None
    active: bool = True

    @field_validator("preferred_weekdays", mode="before")
    @classmethod
    def parse_weekdays(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            parts = [part.strip() for part in value.split(",") if part.strip()]
            return parts or None
        return value

    @model_validator(mode="after")
    def validate_time_range(self):
        if (
            self.preferred_time_from is not None
            and self.preferred_time_to is not None
            and self.preferred_time_from > self.preferred_time_to
        ):
            raise ValueError("preferred_time_from must be <= preferred_time_to")
        return self


class WaitlistUpdateRequest(BaseModel):
    patient_id: UUID | None = None
    appointment_type: str | None = Field(default=None, min_length=1, max_length=255)
    preferred_weekdays: list[str] | None = None
    preferred_time_from: time | None = None
    preferred_time_to: time | None = None
    provider_id: UUID | None = None
    location_id: UUID | None = None
    active: bool | None = None

    @field_validator("preferred_weekdays", mode="before")
    @classmethod
    def parse_weekdays(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            parts = [part.strip() for part in value.split(",") if part.strip()]
            return parts or None
        return value

    @model_validator(mode="after")
    def validate_time_range(self):
        if (
            self.preferred_time_from is not None
            and self.preferred_time_to is not None
            and self.preferred_time_from > self.preferred_time_to
        ):
            raise ValueError("preferred_time_from must be <= preferred_time_to")
        return self
