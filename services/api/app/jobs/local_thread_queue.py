from fastapi import BackgroundTasks


def schedule_worker(background_tasks: BackgroundTasks, worker: object) -> None:
    background_tasks.add_task(worker.run_until_idle)
