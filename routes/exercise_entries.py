from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from core.database import get_db
from core.security import get_current_user
from models.models import ExerciseEntry, ActivityLog, User
from schemas.schemas import ExerciseEntryCreate, ExerciseEntryResponse
from routes.billing import premium_active, workouts_used_this_week, FREE_WORKOUT_LIMIT

router = APIRouter(prefix="/exercise-entries", tags=["exercise-entries"])


@router.post("/", response_model=ExerciseEntryResponse, status_code=status.HTTP_201_CREATED)
def create_exercise_entry(
    entry_data: ExerciseEntryCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not premium_active(user):
        used = workouts_used_this_week(current_user["user_id"], db)
        if used >= FREE_WORKOUT_LIMIT:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Достигна безплатния лимит от 2 тренировки седмично. Стани Премиум за неограничени тренировки."
            )

    intensity_multiplier = {
        "low": 3.0,
        "medium": 5.0,
        "high": 7.0
    }
    
    calories_burned = entry_data.duration * intensity_multiplier.get(entry_data.intensity, 5.0)
    
    db_entry = ExerciseEntry(
        user_id=current_user["user_id"],
        exercise_name=entry_data.exercise_name,
        duration=entry_data.duration,
        intensity=entry_data.intensity,
        calories_burned=calories_burned,
        notes=entry_data.notes
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    # Log activity
    activity = ActivityLog(
        user_id=current_user["user_id"],
        activity_type="exercise",
        description=f"Completed exercise: {entry_data.exercise_name} ({entry_data.duration} min, {entry_data.intensity} intensity)"
    )
    db.add(activity)
    db.commit()
    
    return db_entry


@router.get("/", response_model=list[ExerciseEntryResponse])
def list_exercise_entries(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    entries = db.query(ExerciseEntry).filter(
        ExerciseEntry.user_id == current_user["user_id"]
    ).order_by(ExerciseEntry.entry_date.desc()).offset(skip).limit(limit).all()
    
    return entries


@router.get("/{entry_id}", response_model=ExerciseEntryResponse)
def get_exercise_entry(
    entry_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    entry = db.query(ExerciseEntry).filter(
        ExerciseEntry.id == entry_id,
        ExerciseEntry.user_id == current_user["user_id"]
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise entry not found"
        )
    
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exercise_entry(
    entry_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    entry = db.query(ExerciseEntry).filter(
        ExerciseEntry.id == entry_id,
        ExerciseEntry.user_id == current_user["user_id"]
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise entry not found"
        )
    
    db.delete(entry)
    db.commit()
    
    return None


@router.get("/daily/summary")
def get_daily_exercise_summary(
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD"
        )
    
    entries = db.query(ExerciseEntry).filter(
        ExerciseEntry.user_id == current_user["user_id"],
        ExerciseEntry.entry_date >= datetime.combine(target_date, datetime.min.time()),
        ExerciseEntry.entry_date < datetime.combine(target_date, datetime.max.time())
    ).all()
    
    total_duration = sum(e.duration for e in entries) if entries else 0
    total_calories_burned = sum(e.calories_burned for e in entries if e.calories_burned) if entries else 0
    
    return {
        "date": date,
        "entries_count": len(entries),
        "total_duration_minutes": total_duration,
        "total_calories_burned": total_calories_burned,
        "entries": entries
    }
