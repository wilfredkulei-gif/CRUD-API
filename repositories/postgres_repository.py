
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database.connection import engine
from database.models import Base, Task
from repositories.task_repository import TaskRepository


SEED_TASKS = [
    ("Study Python", False),
    ("Buy Milk", True),
    ("Exercise", False),
]


class PostgresRepository(TaskRepository):

    def __init__(self):
        Base.metadata.create_all(bind=engine)
        self.seed_tasks()

    def seed_tasks(self):
        with Session(engine) as db:
            count = db.scalar(
                select(func.count()).select_from(Task)
            )

            if count == 0:
                db.add_all([
                    Task(title=title, done=done)
                    for title, done in SEED_TASKS
                ])
                db.commit()

    def row_to_task(self, task):
        return {
            "id": task.id,
            "title": task.title,
            "done": task.done
        }

    def get_all(self, search=None, done=None, sort=None):
        statement = select(Task)

        if search:
            statement = statement.where(
                Task.title.ilike(f"%{search}%")
            )

        if done is not None:
            statement = statement.where(Task.done == done)

        if sort == "title":
            statement = statement.order_by(func.lower(Task.title))
        else:
            statement = statement.order_by(Task.id)

        with Session(engine) as db:
            tasks = db.scalars(statement).all()
            return [self.row_to_task(task) for task in tasks]

    def get_by_id(self, task_id: int):
        with Session(engine) as db:
            task = db.get(Task, task_id)
            return self.row_to_task(task) if task else None

    def create(self, title: str):
        with Session(engine) as db:
            task = Task(title=title, done=False)
            db.add(task)
            db.commit()
            db.refresh(task)
            return self.row_to_task(task)

    def update(
        self,
        task_id: int,
        title: Optional[str],
        done: Optional[bool]
    ):
        with Session(engine) as db:
            task = db.get(Task, task_id)

            if task is None:
                return None

            if title is not None:
                task.title = title

            if done is not None:
                task.done = done

            db.commit()
            db.refresh(task)
            return self.row_to_task(task)

    def delete(self, task_id: int):
        with Session(engine) as db:
            task = db.get(Task, task_id)

            if task is None:
                return False

            db.delete(task)
            db.commit()
            return True

    def get_stats(self):
        with Session(engine) as db:
            total = db.scalar(
                select(func.count()).select_from(Task)
            )

            completed = db.scalar(
                select(func.count()).select_from(Task).where(
                    Task.done.is_(True)
                )
            )

            return {
                "total": total,
                "completed": completed,
                "pending": total - completed
            }
