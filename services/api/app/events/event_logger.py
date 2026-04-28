from __future__ import annotations

from core.events import format_sse
from core.job_state import JobEvent


def serialize_job_event(event: JobEvent) -> dict[str, object]:
    return event.to_dict()


def to_sse(event: JobEvent) -> str:
    return format_sse(event)
