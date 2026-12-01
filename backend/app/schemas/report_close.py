from pydantic import BaseModel, ConfigDict, Field


class ReportClose(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    reason: str = Field(
        default="Closed by report owner",
        min_length=3,
        max_length=500,
    )
