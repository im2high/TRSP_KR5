from typing import Optional

from app.schemas import TaskStatus


class Task:
    def __init__(
        self,
        id: int,
        title: str,
        description: Optional[str],
        status: TaskStatus,
        priority: int,
        owner_id: int,
    ):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.owner_id = owner_id

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "owner_id": self.owner_id,
        }


class Storage:
    """Простое in-memory хранилище задач."""

    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._counter: int = 0

    def clear(self) -> None:
        self._tasks.clear()
        self._counter = 0

    def create(
        self,
        title: str,
        description: Optional[str],
        status: TaskStatus,
        priority: int,
        owner_id: int,
    ) -> Task:
        self._counter += 1
        task = Task(
            id=self._counter,
            title=title,
            description=description,
            status=status,
            priority=priority,
            owner_id=owner_id,
        )
        self._tasks[task.id] = task
        return task

    def get(self, task_id: int) -> Optional[Task]:
        return self._tasks.get(task_id)

    def delete(self, task_id: int) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def list_for_owner(
        self,
        owner_id: int,
        status: Optional[TaskStatus] = None,
        min_priority: Optional[int] = None,
    ) -> list[Task]:
        result = [t for t in self._tasks.values() if t.owner_id == owner_id]
        if status is not None:
            result = [t for t in result if t.status == status]
        if min_priority is not None:
            result = [t for t in result if t.priority >= min_priority]
        return result

    def all(self) -> list[Task]:
        return list(self._tasks.values())


# Единый экземпляр хранилища приложения
storage = Storage()
