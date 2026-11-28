from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

CommissionType = Literal["bust", "half-body", "full-body", "chibi", "other"]


class CommissionStatus(BaseModel):
    """Public board status for open/closed slots."""

    isOpen: bool
    slotsTotal: int
    slotsTaken: int
    note: str


class CommissionRequestCreate(BaseModel):
    """Incoming commission request from the website form."""

    name: str = Field(min_length=1, max_length=120)
    contact: str = Field(min_length=1, max_length=200)
    commissionType: CommissionType
    description: str = Field(min_length=1, max_length=4000)
    referenceLinks: str = Field(default="", max_length=4000)
    deadline: str = Field(default="", max_length=40)
    budgetNote: str = Field(default="", max_length=200)


class CommissionRequest(CommissionRequestCreate):
    """Stored commission request with id and created timestamp."""

    id: str
    createdAt: datetime
    status: Literal["new"] = "new"
