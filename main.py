from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

# --- STAGE 2: Our in-memory "database" ---
tasks = [
    {"id": 1, "title": "Learn FastAPI", "done": False},
    {"id": 2, "title": "Finish FlyRank Assignment", "done": False},
    {"id": 3, "title": "Celebrate", "done": True}
]

# We need to keep track of the ID for new tasks
current_id = 3

# Pydantic model to define what a incoming task looks like


class TaskCreate(BaseModel):
    title: str

# --- STAGE 1: Root & Health ---


@app.get("/")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health")
def health_check():
    return {"status": "ok"}

# --- STAGE 2: Read Endpoints ---


@app.get("/tasks")
def get_all_tasks():
    return tasks


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    # Return 404 if not found
    raise HTTPException(status_code=404, detail="Task not found")

# --- STAGE 3: Create Endpoint ---


@app.post("/tasks", status_code=201)
def create_task(task_data: TaskCreate):
    # Validate: If title is empty, return 400 Bad Request
    if not task_data.title or task_data.title.strip() == "":
        raise HTTPException(status_code=400, detail="Title cannot be empty")

    global current_id
    current_id += 1

    new_task = {
        "id": current_id,
        "title": task_data.title,
        "done": False
    }
    tasks.append(new_task)
    return new_task

# stage 4: Update Endpoint


class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task_update: TaskUpdate):
    for task in tasks:
        if task["id"] == task_id:
            if task_update.title is not None:
                task["title"] = task_update.title
            if task_update.done is not None:
                task["done"] = task_update.done
            return task
    raise HTTPException(status_code=404, detail="Task not found")

# stage 4: Delete Endpoint


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return
    raise HTTPException(status_code=404, detail="Task not found")
