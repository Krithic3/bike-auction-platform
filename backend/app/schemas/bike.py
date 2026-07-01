import json
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BikeBase(BaseModel):
    make: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=1900, le=2030)
    mileage: int = Field(ge=0)
    engine_cc: int = Field(ge=50)
    color: str
    condition: str
    description: str | None = None
    images: list[str] = Field(default_factory=list)
    vin: str | None = None
    location: str | None = None

    @field_validator("images", mode="before")
    @classmethod
    def parse_images(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [v] if v else []
        return v or []


class BikeCreate(BikeBase):
    pass


class BikeUpdate(BaseModel):
    make: str | None = None
    model: str | None = None
    year: int | None = Field(default=None, ge=1900, le=2030)
    mileage: int | None = Field(default=None, ge=0)
    engine_cc: int | None = Field(default=None, ge=50)
    color: str | None = None
    condition: str | None = None
    description: str | None = None
    images: list[str] | None = None
    vin: str | None = None
    location: str | None = None


class BikeResponse(BikeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
