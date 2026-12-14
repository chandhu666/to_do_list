import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from bson import ObjectId
from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pymongo import DESCENDING, MongoClient
from pymongo.errors import PyMongoError


@asynccontextmanager
async def lifespan(app: FastAPI):
    mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    database_name = os.getenv("MONGODB_DATABASE", "todo_list")
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)

    try:
        client.admin.command("ping")
    except PyMongoError:
        client.close()
        raise

    app.state.mongo_client = client
    app.state.tasks = client[database_name]["tasks"]
    yield
    client.close()


app = FastAPI(lifespan=lifespan)


@app.exception_handler(HTTPException)
async def handle_http_exception(request: Request, exception: HTTPException):
    if isinstance(exception.detail, str):
        return JSONResponse(
            status_code=exception.status_code,
            content={"message": exception.detail},
            headers=exception.headers,
        )
    return await http_exception_handler(request, exception)


def task_id_from_path(task_id: str) -> ObjectId:
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Invalid task ID")
    return ObjectId(task_id)


def serialize_task(task: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(task["_id"]),
        "title": task["title"],
        "completed": task["completed"],
    }


@app.post("/api/tasks", status_code=201)
def create_task(request: Request, body: dict[str, Any] = Body(...)):
    title = body.get("title")
    if not isinstance(title, str) or not title.strip():
        raise HTTPException(status_code=400, detail="Enter a valid task")

    request.app.state.tasks.insert_one(
        {"title": title.strip(), "completed": False}
    )
    return {"message": "Task added successfully"}


@app.get("/api/tasks")
def list_tasks(request: Request):
    tasks = request.app.state.tasks.find().sort("_id", DESCENDING)
    return [serialize_task(task) for task in tasks]


@app.put("/api/tasks/{task_id}")
def update_task(
    task_id: str,
    request: Request,
    body: dict[str, Any] = Body(...),
):
    title = body.get("title")
    if not isinstance(title, str) or not title.strip():
        raise HTTPException(status_code=400, detail="Invalid task details")

    result = request.app.state.tasks.update_one(
        {"_id": task_id_from_path(task_id)},
        {"$set": {"title": title.strip()}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task updated successfully"}


@app.patch("/api/tasks/{task_id}")
def set_task_completed(
    task_id: str,
    request: Request,
    body: dict[str, Any] = Body(...),
):
    completed = body.get("completed")
    if not isinstance(completed, bool):
        raise HTTPException(status_code=400, detail="Invalid task details")

    result = request.app.state.tasks.update_one(
        {"_id": task_id_from_path(task_id)},
        {"$set": {"completed": completed}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task status updated"}


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: str, request: Request):
    result = request.app.state.tasks.delete_one(
        {"_id": task_id_from_path(task_id)}
    )
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully"}


public_directory = Path(__file__).resolve().parent / "public"
app.mount("/", StaticFiles(directory=public_directory, html=True), name="public")
