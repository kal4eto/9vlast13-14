from fastapi import HTTPException, status, Depends
from functools import wraps
from sqlalchemy.orm import Session
from core.database import get_db
from core.security import get_current_user
from models.models import User, UserRole


class PermissionDenied(HTTPException):
    def __init__(self, detail: str = "Permission denied"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )


async def get_current_user_from_db(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> User:
    """Get current user object from database"""
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user


async def require_staff(
    current_user: User = Depends(get_current_user_from_db)
) -> User:
    """Verify user is staff or admin"""
    if current_user.role not in [UserRole.STAFF.value, UserRole.ADMIN.value]:
        raise PermissionDenied("Staff access required")
    if not current_user.is_active:
        raise PermissionDenied("Account is inactive")
    return current_user


async def require_admin(
    current_user: User = Depends(get_current_user_from_db)
) -> User:
    """Verify user is admin"""
    if current_user.role != UserRole.ADMIN.value:
        raise PermissionDenied("Admin access required")
    if not current_user.is_active:
        raise PermissionDenied("Account is inactive")
    return current_user


def is_staff(user: User) -> bool:
    """Check if user is staff or admin"""
    return user.role in [UserRole.STAFF.value, UserRole.ADMIN.value]


def is_admin(user: User) -> bool:
    """Check if user is admin"""
    return user.role == UserRole.ADMIN.value


def is_user_owner_or_staff(user_id: int, current_user: User) -> bool:
    """Check if current user owns the resource or is staff/admin"""
    return current_user.id == user_id or is_staff(current_user)


def is_user_owner_or_admin(user_id: int, current_user: User) -> bool:
    """Check if current user owns the resource or is admin"""
    return current_user.id == user_id or is_admin(current_user)
