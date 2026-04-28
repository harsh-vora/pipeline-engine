from __future__ import annotations

from pydantic import BaseModel

from pipeline_engine_schemas.jobs import JobEventModel


class JobEventEnvelope(BaseModel):
    event: str = "job"
    data: JobEventModel
