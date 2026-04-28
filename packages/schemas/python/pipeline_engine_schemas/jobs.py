from __future__ import annotations

from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field


class JobStatusModel(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class JobCreateRequest(BaseModel):
    job_type: Literal["score", "evaluate", "noop"]
    payload: dict[str, Any] = Field(default_factory=dict)
    max_attempts: int | None = Field(default=None, ge=1, le=10)


class JobExecuteRequest(BaseModel):
    job_type: Literal["score", "evaluate", "noop"]
    payload: dict[str, Any] = Field(default_factory=dict)


class JobCreateResponse(BaseModel):
    job_id: str
    status: JobStatusModel


class JobResponse(BaseModel):
    job_id: str
    status: JobStatusModel
    result: dict[str, Any] | None = None
    error: str | None = None


class JobEventModel(BaseModel):
    sequence: int
    job_id: str
    status: JobStatusModel
    message: str
    timestamp: str
    attempt: int
    result: dict[str, Any] | None = None
    error: str | None = None
