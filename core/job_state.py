from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from uuid import uuid4


SUPPORTED_JOB_TYPES = frozenset({"score", "evaluate", "noop"})


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


TERMINAL_STATUSES = frozenset({JobStatus.COMPLETED, JobStatus.FAILED})


class JobTransitionError(ValueError):
    pass


@dataclass(slots=True)
class JobEvent:
    sequence: int
    job_id: str
    status: str
    message: str
    timestamp: str
    attempt: int
    result: dict[str, Any] | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "sequence": self.sequence,
            "job_id": self.job_id,
            "status": self.status,
            "message": self.message,
            "timestamp": self.timestamp,
            "attempt": self.attempt,
            "result": self.result,
            "error": self.error,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "JobEvent":
        return cls(
            sequence=int(data["sequence"]),
            job_id=str(data["job_id"]),
            status=str(data["status"]),
            message=str(data["message"]),
            timestamp=str(data["timestamp"]),
            attempt=int(data.get("attempt", 0)),
            result=data.get("result"),
            error=data.get("error"),
        )


@dataclass(slots=True)
class JobRecord:
    job_id: str
    job_type: str
    status: JobStatus
    payload: dict[str, Any]
    result: dict[str, Any] | None = None
    error: str | None = None
    attempts: int = 0
    max_attempts: int = 3
    event_sequence: int = 0
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "job_type": self.job_type,
            "status": self.status.value,
            "payload": self.payload,
            "result": self.result,
            "error": self.error,
            "attempts": self.attempts,
            "max_attempts": self.max_attempts,
            "event_sequence": self.event_sequence,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "status": self.status.value,
            "result": self.result,
            "error": self.error,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "JobRecord":
        return cls(
            job_id=str(data["job_id"]),
            job_type=str(data["job_type"]),
            status=JobStatus(str(data["status"])),
            payload=dict(data.get("payload", {})),
            result=data.get("result"),
            error=data.get("error"),
            attempts=int(data.get("attempts", 0)),
            max_attempts=int(data.get("max_attempts", 3)),
            event_sequence=int(data.get("event_sequence", 0)),
            created_at=str(data.get("created_at", utc_now())),
            updated_at=str(data.get("updated_at", utc_now())),
        )

    def next_event(
        self,
        message: str,
        *,
        result: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> JobEvent:
        self.event_sequence += 1
        return JobEvent(
            sequence=self.event_sequence,
            job_id=self.job_id,
            status=self.status.value,
            message=message,
            timestamp=self.updated_at,
            attempt=self.attempts,
            result=result,
            error=error,
        )


def validate_job_type(job_type: str) -> str:
    if job_type not in SUPPORTED_JOB_TYPES:
        supported = ", ".join(sorted(SUPPORTED_JOB_TYPES))
        raise ValueError(f"Unsupported job_type '{job_type}'. Supported values: {supported}.")
    return job_type


def create_job(
    job_type: str,
    payload: dict[str, Any] | None = None,
    *,
    max_attempts: int = 3,
) -> tuple[JobRecord, JobEvent]:
    job = JobRecord(
        job_id=str(uuid4()),
        job_type=validate_job_type(job_type),
        status=JobStatus.QUEUED,
        payload=dict(payload or {}),
        max_attempts=max(1, int(max_attempts)),
    )
    event = job.next_event("job queued")
    return job, event


def is_terminal(status: JobStatus | str) -> bool:
    return JobStatus(str(status)) in TERMINAL_STATUSES


def transition_job(
    job: JobRecord,
    target: JobStatus,
    message: str,
    *,
    result: dict[str, Any] | None = None,
    error: str | None = None,
) -> JobEvent:
    allowed = {
        JobStatus.QUEUED: {JobStatus.RUNNING, JobStatus.FAILED},
        JobStatus.RUNNING: {JobStatus.QUEUED, JobStatus.COMPLETED, JobStatus.FAILED},
        JobStatus.COMPLETED: set(),
        JobStatus.FAILED: set(),
    }
    if job.status != target and target not in allowed[job.status]:
        raise JobTransitionError(f"Invalid transition from {job.status.value} to {target.value}.")
    job.status = target
    job.updated_at = utc_now()
    job.result = result
    job.error = error
    return job.next_event(message, result=result, error=error)
