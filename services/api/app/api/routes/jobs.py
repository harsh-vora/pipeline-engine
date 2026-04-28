from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, status
from fastapi.responses import StreamingResponse

from core.events import stream_job_events
from core.job_state import create_job
from pipeline_engine_schemas.jobs import JobCreateRequest, JobCreateResponse, JobResponse

from ...jobs.local_thread_queue import schedule_worker


router = APIRouter()


@router.post("/jobs", response_model=JobCreateResponse, status_code=status.HTTP_202_ACCEPTED)
async def submit_job(
    payload: JobCreateRequest,
    background_tasks: BackgroundTasks,
    request: Request,
) -> JobCreateResponse:
    settings = request.app.state.settings
    store = request.app.state.store
    broker = request.app.state.broker
    queue = request.app.state.queue
    worker = request.app.state.worker

    job, event = create_job(
        payload.job_type,
        payload.payload,
        max_attempts=payload.max_attempts or settings.max_attempts,
    )
    await store.create_job(job, event)
    await queue.enqueue(job.job_id)
    await broker.publish(event)
    schedule_worker(background_tasks, worker)
    return JobCreateResponse(job_id=job.job_id, status=job.status.value)


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str, request: Request) -> JobResponse:
    store = request.app.state.store
    job = await store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    return JobResponse.model_validate(job.to_public_dict())


@router.get("/jobs/{job_id}/events")
async def get_job_events(job_id: str, request: Request) -> StreamingResponse:
    store = request.app.state.store
    job = await store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    broker = request.app.state.broker
    return StreamingResponse(
        stream_job_events(store, broker, job_id),
        media_type="text/event-stream",
    )
