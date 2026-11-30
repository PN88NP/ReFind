from pydantic import BaseModel, ConfigDict, Field


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    full_name: str | None = Field(default=None, min_length=2, max_length=100)

    department: str | None = Field(default=None, min_length=2, max_length=100)

    semester: int | None = Field(default=None, ge=1, le=12)
