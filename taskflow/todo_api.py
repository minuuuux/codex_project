import os
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel


app = FastAPI()
DATABASE_PATH = Path(os.environ.get("TASKFLOW_DB_PATH", "taskflow.sqlite3"))


class TodoCreate(BaseModel):
    title: str
    due: date | None = None


class Todo(BaseModel):
    id: int
    title: str
    done: bool = False
    due: date | None = None


def configure_database(database_path: str | Path) -> None:
    global DATABASE_PATH

    DATABASE_PATH = Path(database_path)
    initialize_database()


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                due TEXT
            )
            """
        )


def row_to_todo(row: sqlite3.Row) -> Todo:
    due_value: Any = row["due"]

    return Todo(
        id=row["id"],
        title=row["title"],
        done=bool(row["done"]),
        due=date.fromisoformat(due_value) if due_value else None,
    )


@app.post("/todos", response_model=Todo, status_code=status.HTTP_201_CREATED)
def create_todo(todo_create: TodoCreate) -> Todo:
    title = todo_create.title.strip()
    if not title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title is required",
        )

    # 날짜는 SQLite에서 정렬과 복원이 쉬운 ISO 문자열로 저장한다.
    due_value = todo_create.due.isoformat() if todo_create.due else None
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO todos (title, due) VALUES (?, ?)",
            (title, due_value),
        )
        row = connection.execute(
            "SELECT id, title, done, due FROM todos WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

    return row_to_todo(row)


@app.get("/todos", response_model=list[Todo])
def list_todos(q: str | None = None) -> list[Todo]:
    if q is not None:
        keyword = q.strip()
        if not keyword:
            return []

        # 검색어는 제목에 포함되는지 확인하고, SQL 인자는 바인딩으로 전달한다.
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, title, done, due
                FROM todos
                WHERE title LIKE ?
                ORDER BY id
                """,
                (f"%{keyword}%",),
            ).fetchall()

        return [row_to_todo(row) for row in rows]

    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, title, done, due FROM todos ORDER BY id"
        ).fetchall()

    return [row_to_todo(row) for row in rows]


@app.patch("/todos/{todo_id}/toggle", response_model=Todo)
def toggle_todo(todo_id: int) -> Todo:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id, title, done, due FROM todos WHERE id = ?",
            (todo_id,),
        ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo not found",
            )

        next_done = 0 if row["done"] else 1
        connection.execute(
            "UPDATE todos SET done = ? WHERE id = ?",
            (next_done, todo_id),
        )
        updated_row = connection.execute(
            "SELECT id, title, done, due FROM todos WHERE id = ?",
            (todo_id,),
        ).fetchone()

    return row_to_todo(updated_row)


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int) -> Response:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM todos WHERE id = ?",
            (todo_id,),
        )

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


initialize_database()
