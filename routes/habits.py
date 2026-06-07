from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from core.database import get_db
from core.security import get_current_user
from models.models import Habit, ActivityLog
from schemas.schemas import HabitCreate, HabitUpdate, HabitResponse

router = APIRouter(prefix="/habits", tags=["habits"])


@router.post("/", response_model=HabitResponse, status_code=status.HTTP_201_CREATED)
def create_habit(
    habit_data: HabitCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_habit = Habit(
        user_id=current_user["user_id"],
        habit_name=habit_data.habit_name,
        description=habit_data.description,
        habit_type=habit_data.habit_type,
        target_quit_date=habit_data.target_quit_date
    )
    db.add(db_habit)
    db.commit()
    db.refresh(db_habit)
    
    # Log activity
    habit_action = "quit" if habit_data.habit_type == "bad_habit_to_quit" else "build"
    activity = ActivityLog(
        user_id=current_user["user_id"],
        activity_type="habit_created",
        description=f"Started tracking habit: {habit_data.habit_name} ({habit_action})"
    )
    db.add(activity)
    db.commit()
    
    return db_habit


@router.get("/", response_model=list[HabitResponse])
def list_habits(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    habits = db.query(Habit).filter(
        Habit.user_id == current_user["user_id"]
    ).offset(skip).limit(limit).all()
    
    return habits


@router.get("/{habit_id}", response_model=HabitResponse)
def get_habit(
    habit_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    habit = db.query(Habit).filter(
        Habit.id == habit_id,
        Habit.user_id == current_user["user_id"]
    ).first()
    
    if not habit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habit not found"
        )
    
    return habit


@router.put("/{habit_id}", response_model=HabitResponse)
def update_habit(
    habit_id: int,
    habit_update: HabitUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    habit = db.query(Habit).filter(
        Habit.id == habit_id,
        Habit.user_id == current_user["user_id"]
    ).first()
    
    if not habit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habit not found"
        )
    
    update_data = habit_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(habit, field, value)
    
    habit.updated_at = datetime.now(timezone.utc)
    db.add(habit)
    db.commit()
    db.refresh(habit)
    
    # Log activity if streak was updated
    if "streak_days" in update_data:
        activity = ActivityLog(
            user_id=current_user["user_id"],
            activity_type="habit_update",
            description=f"Updated habit '{habit.habit_name}' streak to {habit.streak_days} days"
        )
        db.add(activity)
        db.commit()
    
    return habit


@router.post("/{habit_id}/increment-streak")
def increment_streak(
    habit_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    habit = db.query(Habit).filter(
        Habit.id == habit_id,
        Habit.user_id == current_user["user_id"]
    ).first()
    
    if not habit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habit not found"
        )
    
    habit.streak_days += 1
    habit.updated_at = datetime.now(timezone.utc)
    db.add(habit)
    db.commit()
    db.refresh(habit)
    
    # Log activity
    activity = ActivityLog(
        user_id=current_user["user_id"],
        activity_type="habit_update",
        description=f"Habit '{habit.habit_name}' streak increased to {habit.streak_days} days"
    )
    db.add(activity)
    db.commit()
    
    return {"streak_days": habit.streak_days, "habit_id": habit_id}


@router.delete("/{habit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_habit(
    habit_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    habit = db.query(Habit).filter(
        Habit.id == habit_id,
        Habit.user_id == current_user["user_id"]
    ).first()
    
    if not habit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habit not found"
        )
    
    db.delete(habit)
    db.commit()
    
    return None


@router.get("/stats/overview")
def get_habits_overview(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    habits = db.query(Habit).filter(
        Habit.user_id == current_user["user_id"]
    ).all()
    
    active_habits = sum(1 for h in habits if h.is_active)
    bad_habits = sum(1 for h in habits if h.habit_type == "bad_habit_to_quit")
    good_habits = sum(1 for h in habits if h.habit_type == "good_habit_to_build")
    avg_streak = sum(h.streak_days for h in habits) / len(habits) if habits else 0
    max_streak = max((h.streak_days for h in habits), default=0)
    
    return {
        "total_habits": len(habits),
        "active_habits": active_habits,
        "bad_habits_tracked": bad_habits,
        "good_habits_tracked": good_habits,
        "average_streak": round(avg_streak, 2),
        "max_streak": max_streak
    }
