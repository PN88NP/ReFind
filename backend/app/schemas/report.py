from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ReportCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    report_type: Literal["lost", "found"]

    title: str = Field(min_length=3, max_length=100)

    description: str = Field(min_length=5, max_length=2000)

    category: str = Field(default="other", min_length=1, max_length=50)

    color: str | None = Field(default=None, max_length=50)

    location_id: UUID | None = None

    location_description: str | None = Field(default=None, max_length=200)

    latitude: float | None = Field(default=None, ge=-90, le=90)

    longitude: float | None = Field(default=None, ge=-180, le=180)

    item_date: date

    @field_validator("item_date")
    @classmethod
    def validate_date(cls, value):

        if value > date.today():
            raise ValueError("Item date cannot be in the future")

        return value

    @field_validator("category")
    @classmethod
    def normalize_category(cls, value):

        return value.lower().strip()

    @model_validator(mode="after")
    def validate_coordinates(self):

        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Both latitude and longitude are required")

        return self
