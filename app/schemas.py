from typing import Optional

from pydantic import BaseModel, Field

from app.models import TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: int = Field(..., ge=1, le=5)


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    status: TaskStatus
    priority: int
    owner_id: int


class User(BaseModel):
    id: int
    role: str = "user"


class HealthOut(BaseModel):
    status: str
    env: str


class AdminStats(BaseModel):
    total_tasks: int
    by_status: dict[str, int]


class RoomUsers(BaseModel):
    room_id: str
    users: list[str]
