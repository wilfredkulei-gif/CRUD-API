
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from repositories.postgres_repository import PostgresRepository
from services.task_service import TaskService

@asynccontextmanager
async def lifespan(app: FastAPI):
    repository = PostgresRepository()
    app.state.task_service = TaskService(repository)
    yield



app = FastAPI(lifespan=lifespan)


class TaskCreate(BaseModel):
    title: str


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None


def get_service(request: Request):
    return request.app.state.task_service


def not_found():
    return JSONResponse(
        status_code=404,
        content={"error": "Task not found"}
    )


def bad_request(message: str):
    return JSONResponse(
        status_code=400,
        content={"error": message}
    )


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    return bad_request(
        "Invalid request: a valid 'title' (text) is required"
    )


@app.get("/")
def home():
    return {
        "name": "Task API",
        "version": "2.0",
        "endpoints": ["/tasks", "/tasks/{id}", "/stats", "/health"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks")
def get_tasks(
    request: Request,
    search: Optional[str] = None,
    done: Optional[bool] = None,
    sort: Optional[str] = None,
):
    service = get_service(request)
    return service.get_tasks(search, done, sort)


@app.get("/stats")
def stats(request: Request):
    return get_service(request).get_stats()


@app.get("/tasks/{task_id}")
def get_task(task_id: int, request: Request):
    task = get_service(request).get_task(task_id)

    if task is None:
        return not_found()

    return task


@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate, request: Request):
    try:
        return get_service(request).create_task(task.title)
    except ValueError as exc:
        return bad_request(str(exc))


@app.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    update: TaskUpdate,
    request: Request
):
    if update.title is None and update.done is None:
        return bad_request("Provide 'title' and/or 'done' to update")

    try:
        task = get_service(request).update_task(
            task_id,
            update.title,
            update.done
        )
    except ValueError as exc:
        return bad_request(str(exc))

    if task is None:
        return not_found()

    return task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, request: Request):
    deleted = get_service(request).delete_task(task_id)

    if not deleted:
        return not_found()

    return {"message": f"Task {task_id} deleted"}
