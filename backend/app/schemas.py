from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from .models import PriorityEnum, StatusEnum

def expected_priority(score: int) -> PriorityEnum:
    if score >= 80:
        return PriorityEnum.HIGH
    if score >= 50:
        return PriorityEnum.MEDIUM
    return PriorityEnum.LOW

ALLOWED_STATUS_TRANSITIONS: dict[StatusEnum, set[StatusEnum]] = {
    StatusEnum.NEW: {StatusEnum.NEW, StatusEnum.CONTACTED, StatusEnum.LOST},
    StatusEnum.CONTACTED: {StatusEnum.CONTACTED, StatusEnum.QUALIFIED, StatusEnum.LOST},
    StatusEnum.QUALIFIED: {StatusEnum.QUALIFIED, StatusEnum.CONVERTED, StatusEnum.LOST},
    StatusEnum.CONVERTED: {StatusEnum.CONVERTED},
    StatusEnum.LOST: {StatusEnum.LOST},
}

class LeadCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=120)
    email: EmailStr
    company: str = Field(..., min_length=1, max_length=150)
    message: str = Field(..., min_length=1, max_length=2000)
    score: int = Field(..., ge=0, le=100)
    priority: PriorityEnum

    @model_validator(mode="after")
    def verify_score_matches_priority(self) -> "LeadCreate":
        expected = expected_priority(self.score)
        if self.priority != expected:
            raise ValueError(
                f"Priority '{self.priority.value}' does not match score {self.score} "
                f"(expected '{expected.value}')."
            )
        return self

class LeadUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: Optional[str] = Field(None, min_length=1, max_length=120)
    company: Optional[str] = Field(None, min_length=1, max_length=150)
    message: Optional[str] = Field(None, min_length=1, max_length=2000)
    score: Optional[int] = Field(None, ge=0, le=100)
    priority: Optional[PriorityEnum] = None
    status: Optional[StatusEnum] = None

    @model_validator(mode="after")
    def validate_update_consistency(self) -> "LeadUpdate":
        if not self.model_dump(exclude_unset=True):
            raise ValueError("At least one field must be provided for update.")
        if self.score is not None:
            expected = expected_priority(self.score)
            if self.priority is not None and self.priority != expected:
                raise ValueError(
                    f"Priority '{self.priority.value}' does not match score {self.score} "
                    f"(expected '{expected.value}')."
                )
            self.priority = expected
        return self

class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    company: str
    message: str
    score: int
    priority: PriorityEnum
    status: StatusEnum
    created_at: datetime
