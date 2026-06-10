from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from core.database import get_db
from core.security import get_current_user
from models.models import User, ExerciseEntry, ActivityLog
from schemas.schemas import UserProfile, SubscribeRequest

router = APIRouter(prefix="/billing", tags=["billing"])

FREE_WORKOUT_LIMIT = 2
PLAN_DAYS = {"monthly": 30, "yearly": 365}


def premium_active(user: User) -> bool:
    if not user or not user.is_premium:
        return False
    if user.premium_until is None:
        return True
    until = user.premium_until
    if until.tzinfo is None:
        until = until.replace(tzinfo=timezone.utc)
    return until > datetime.now(timezone.utc)


def workouts_used_this_week(user_id: int, db: Session) -> int:
    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    return db.query(ExerciseEntry).filter(
        ExerciseEntry.user_id == user_id,
        ExerciseEntry.entry_date >= week_ago
    ).count()


def get_user(current_user: dict, db: Session) -> User:
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("/status")
def billing_status(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = get_user(current_user, db)
    active = premium_active(user)
    used = workouts_used_this_week(user.id, db)
    return {
        "is_premium": active,
        "premium_until": user.premium_until,
        "free_workout_limit": FREE_WORKOUT_LIMIT,
        "workouts_used_this_week": used,
        "workouts_remaining": None if active else max(0, FREE_WORKOUT_LIMIT - used),
    }


@router.post("/subscribe", response_model=UserProfile)
def subscribe(
    payload: SubscribeRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    digits = "".join(c for c in payload.card_number if c.isdigit())
    if len(digits) < 12:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Невалиден номер на карта"
        )

    user = get_user(current_user, db)
    days = PLAN_DAYS.get(payload.plan, 30)
    user.is_premium = True
    user.premium_until = datetime.now(timezone.utc) + timedelta(days=days)
    db.add(user)
    db.commit()
    db.refresh(user)

    activity = ActivityLog(
        user_id=user.id,
        activity_type="subscription",
        description=f"Активира Премиум абонамент ({payload.plan})"
    )
    db.add(activity)
    db.commit()

    return user


@router.post("/cancel", response_model=UserProfile)
def cancel(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = get_user(current_user, db)
    user.is_premium = False
    user.premium_until = None
    db.add(user)
    db.commit()
    db.refresh(user)

    activity = ActivityLog(
        user_id=user.id,
        activity_type="subscription",
        description="Отказа Премиум абонамент"
    )
    db.add(activity)
    db.commit()

    return user
