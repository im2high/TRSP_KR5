from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.schemas import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=User)
def get_me(user: User = Depends(get_current_user)):
    return user


@router.get("/{user_id}", response_model=User)
def get_user(
    user_id: int,
    current: User = Depends(get_current_user),
):
    # Демонстрационная логика: возвращаем пользователя по id.
    # Пользователь может смотреть только себя, админ — любого.
    if current.role != "admin" and current.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to view this user",
        )
    role = current.role if current.id == user_id else "user"
    return User(id=user_id, role=role)
