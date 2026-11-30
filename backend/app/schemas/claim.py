from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class VerificationQuestion(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=5, max_length=300)

    expected_answer: str = Field(min_length=1, max_length=500)


class QuestionsCreate(BaseModel):
    questions: list[VerificationQuestion] = Field(min_length=1, max_length=5)


class ClaimAnswer(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question_id: UUID

    answer: str = Field(min_length=1, max_length=500)


class ClaimCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    report_id: UUID

    lost_report_id: UUID | None = None

    message: str = Field(min_length=10, max_length=2000)

    answers: list[ClaimAnswer] = Field(default_factory=list, max_length=5)


class ClaimAction(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    action: Literal["approve", "reject", "withdraw", "complete"]

    note: str | None = Field(default=None, max_length=1000)
