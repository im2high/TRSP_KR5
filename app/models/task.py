from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


@dataclass
class Task:
    """Доменная модель задачи — внутреннее представление данных в хранилище."""

    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: int
    owner_id: int

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "owner_id": self.owner_id,
        }
