from __future__ import annotations

from fastapi import APIRouter

from pipeline_engine_schemas.jobs import JobExecuteRequest

from .feedback.pipeline import ingest_feedback
from .feedback.store import FeedbackStore
from .lifecycle.store import LifecycleStore
from .pipeline.starter import execute_job


router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/execute")
async def execute(request: JobExecuteRequest) -> dict[str, object]:
    return execute_job(request.job_type, request.payload)


@router.post("/feedback")
async def feedback(payload: dict[str, object]) -> dict[str, object]:
    store = FeedbackStore()
    lifecycle_store = LifecycleStore()
    observation, signals = ingest_feedback(payload, store, lifecycle_store)
    summary = store.get_quality_summary(observation.subject_id)
    return {
        "subject_id": observation.subject_id,
        "item_id": observation.item_id,
        "signal_count": len(signals),
        "quality_summary": None if summary is None else {
            "mean_absolute_error": summary.mean_absolute_error,
            "error_variance": summary.error_variance,
        },
    }
