from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import (
    TaskCreate,
    TaskOut,
    TaskStatus,
    TaskStatusUpdate,
    User,
)
from app.storage import Storage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    data: TaskCreate,
    user: User = Depends(get_current_user),
    store: Storage = Depends(get_storage),
):
    task = store.create(
        title=data.title,
        description=data.description,
        status=data.status,
        priority=data.priority,
        owner_id=user.id,
    )
    return task.to_dict()


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: TaskStatus | None = None,
    min_priority: int | None = None,
    user: User = Depends(get_current_user),
    store: Storage = Depends(get_storage),
):
    tasks = store.list_for_owner(user.id, status=status, min_priority=min_priority)
    return [t.to_dict() for t in tasks]


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    user: User = Depends(get_current_user),
    store: Storage = Depends(get_storage),
):
    task = store.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task.to_dict()


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_status(
    task_id: int,
    data: TaskStatusUpdate,
    user: User = Depends(get_current_user),
    store: Storage = Depends(get_storage),
):
    task = store.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task.status = data.status
    return task.to_dict()


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    store: Storage = Depends(get_storage),
):
    task = store.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    store.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
