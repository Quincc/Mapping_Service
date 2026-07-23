"""API schemas for projects."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=2_000)

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class ProjectCreated(ProjectCreate):
    id: str
    created_at: datetime
    api_key: str

    model_config = ConfigDict(from_attributes=True)


class ProjectRead(BaseModel):
    id: str
    name: str
    description: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
