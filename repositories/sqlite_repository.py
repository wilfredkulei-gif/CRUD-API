
import sqlite3
from pathlib import Path
from typing import Optional

from repositories.task_repository import TaskRepository


DB_PATH = Path(__file__).resolve().parent.parent / "tasks.db"

SEED_TASKS = [
    ("Study Python", 0),
    ("Buy Milk", 1),
    ("Exercise", 0),
]


class SQLiteRepository(TaskRepository):

    def __init__(self):
        self.init_db()

    def get_db(self):
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        with self.get_db() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    done BOOLEAN NOT NULL DEFAULT 0
                )
            """)

            count = db.execute(
                "SELECT COUNT(*) FROM tasks"
            ).fetchone()[0]

            if count == 0:
                db.executemany(
                    "INSERT INTO tasks (title, done) VALUES (?, ?)",
                    SEED_TASKS
                )

    def row_to_task(self, row):
        return {
            "id": row["id"],
            "title": row["title"],
            "done": bool(row["done"])
        }

    def get_all(self, search=None, done=None, sort=None):
        query = "SELECT id, title, done FROM tasks"
        clauses = []
        params = []

        if search:
            clauses.append("title LIKE ?")
            params.append(f"%{search}%")

        if done is not None:
            clauses.append("done = ?")
            params.append(1 if done else 0)

        if clauses:
            query += " WHERE " + " AND ".join(clauses)

        query += (
            " ORDER BY title COLLATE NOCASE"
            if sort == "title"
            else " ORDER BY id"
        )

        with self.get_db() as db:
            rows = db.execute(query, params).fetchall()

        return [self.row_to_task(row) for row in rows]

    def get_by_id(self, task_id: int):
        with self.get_db() as db:
            row = db.execute(
                "SELECT id, title, done FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

        return self.row_to_task(row) if row else None

    def create(self, title: str):
        with self.get_db() as db:
            cursor = db.execute(
                "INSERT INTO tasks (title, done) VALUES (?, 0)",
                (title,)
            )
            new_id = cursor.lastrowid

        return {
            "id": new_id,
            "title": title,
            "done": False
        }

    def update(
        self,
        task_id: int,
        title: Optional[str],
        done: Optional[bool]
    ):
        with self.get_db() as db:
            row = db.execute(
                "SELECT id, title, done FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

            if row is None:
                return None

            new_title = title if title is not None else row["title"]
            new_done = done if done is not None else bool(row["done"])

            db.execute(
                "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
                (new_title, int(new_done), task_id)
            )

        return {
            "id": task_id,
            "title": new_title,
            "done": bool(new_done)
        }

    def delete(self, task_id: int):
        with self.get_db() as db:
            cursor = db.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,)
            )

            return cursor.rowcount > 0

    def get_stats(self):
        with self.get_db() as db:
            row = db.execute("""
                SELECT COUNT(*) AS total,
                       COALESCE(SUM(done), 0) AS completed
                FROM tasks
            """).fetchone()

        return {
            "total": row["total"],
            "completed": row["completed"],
            "pending": row["total"] - row["completed"]
        }
