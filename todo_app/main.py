import os
import sqlite3
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

DATA_DIR = os.getenv("DATA_DIR", "/app/data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "todo.db")

app = FastAPI(title="API", version="1.0.0")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


init_db()


class TaskIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str | None = Field(None, max_length=1000)
    completed: bool = False


class Task(TaskIn):
    id: int


class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None, max_length=1000)
    completed: bool | None = None


def row_to_dict(row):
    return {
        "id": row[0],
        "title": row[1],
        "description": row[2],
        "completed": bool(row[3]),
    }


@app.get("/items", response_model=list[Task], tags=["tasks"])
def list_tasks():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT * FROM items").fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


@app.get("/items/{item_id}", response_model=Task, tags=["tasks"])
def get_task(item_id: int):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(404, "Task not found")
    return row_to_dict(row)


@app.post("/items", response_model=Task, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(payload: TaskIn):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
        (payload.title, payload.description, int(payload.completed)),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, **payload.model_dump()}


@app.put("/items/{item_id}", response_model=Task, tags=["tasks"])
def update_task(item_id: int, payload: TaskUpdate):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(404, "Task not found")

    title = payload.title if payload.title is not None else row[1]
    description = payload.description if payload.description is not None else row[2]
    completed = payload.completed if payload.completed is not None else bool(row[3])

    conn.execute(
        "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
        (title, description, int(completed), item_id),
    )
    conn.commit()
    conn.close()
    return {"id": item_id, "title": title, "description": description, "completed": completed}


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(item_id: int):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(404, "Task not found")
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return None