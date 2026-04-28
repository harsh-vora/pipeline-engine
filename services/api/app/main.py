from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.events import EventBroker
from core.worker import PipelineWorker

from .api.routes.health import router as health_router
from .api.routes.jobs import router as jobs_router
from .jobs.config import build_settings
from .services.persistence import build_persistence_store
from .services.queue import build_queue


def create_app() -> FastAPI:
    settings = build_settings()
    store = build_persistence_store(settings.state_path)
    broker = EventBroker()
    queue = build_queue(settings)
    worker = PipelineWorker(queue=queue, store=store, broker=broker)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await store.initialize()
        yield

    app = FastAPI(title="pipeline-engine-api", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.store = store
    app.state.broker = broker
    app.state.queue = queue
    app.state.worker = worker
    app.include_router(health_router)
    app.include_router(jobs_router)
    return app


app = create_app()
