import sqlite3

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

# --- STAGE 0: SQLite setup (replaces the in-memory "database") ---
DB_FILE = "tasks.db"


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    # lets us read columns by name, e.g. row["title"]
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT    NOT NULL,
            done  BOOLEAN NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()

    # Only seed example tasks the very first time (table starts empty)
    cur.execute("SELECT COUNT(*) AS count FROM tasks")
    if cur.fetchone()["count"] == 0:
        example_tasks = [
            ("Learn FastAPI", 0),
            ("Finish FlyRank Assignment", 0),
            ("Celebrate", 1),
        ]
        cur.executemany(
            "INSERT INTO tasks (title, done) VALUES (?, ?)", example_tasks
        )
        conn.commit()

    conn.close()


# Run once on startup - creates tasks.db and the table if they don't exist yet
init_db()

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
    conn = get_connection()
    rows = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    conn.close()

    if row is not None:
        return dict(row)
    # Return 404 if not found
    raise HTTPException(status_code=404, detail="Task not found")

# --- STAGE 3: Create Endpoint ---


@app.post("/tasks", status_code=201)
def create_task(task_data: TaskCreate):
    # Validate: If title is empty, return 400 Bad Request
    if not task_data.title or task_data.title.strip() == "":
        raise HTTPException(status_code=400, detail="Title cannot be empty")

    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        (task_data.title, False),
    )
    conn.commit()

    new_task = conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    conn.close()
    return dict(new_task)

# stage 4: Update Endpoint


class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task_update: TaskUpdate):
    conn = get_connection()
    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()

    if task is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    new_title = task_update.title if task_update.title is not None else task["title"]
    new_done = task_update.done if task_update.done is not None else task["done"]

    conn.execute(
        "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
        (new_title, new_done, task_id),
    )
    conn.commit()

    updated_task = conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    conn.close()
    return dict(updated_task)

# stage 4: Delete Endpoint


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    conn = get_connection()
    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()

    if task is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return
