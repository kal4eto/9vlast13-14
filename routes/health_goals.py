from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from core.database import get_db
from core.security import get_current_user
from models.models import HealthGoal, ActivityLog
from schemas.schemas import (
    HealthGoalCreate, HealthGoalUpdate, HealthGoalResponse
)

router = APIRouter(prefix="/health-goals", tags=["health-goals"])


@router.post("/", response_model=HealthGoalResponse, status_code=status.HTTP_201_CREATED)
def create_health_goal(
    goal_data: HealthGoalCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_goal = HealthGoal(
        user_id=current_user["user_id"],
        goal_type=goal_data.goal_type,
        title=goal_data.title,
        description=goal_data.description,
        target_value=goal_data.target_value,
        unit=goal_data.unit,
        target_date=goal_data.target_date
    )
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    
    # Log activity
    activity = ActivityLog(
        user_id=current_user["user_id"],
        activity_type="goal_created",
        description=f"Created goal: {goal_data.title}"
    )
    db.add(activity)
    db.commit()
    
    return db_goal


@router.get("/", response_model=list[HealthGoalResponse])
def list_health_goals(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    goals = db.query(HealthGoal).filter(
        HealthGoal.user_id == current_user["user_id"]
    ).offset(skip).limit(limit).all()
    
    return goals


@router.get("/{goal_id}", response_model=HealthGoalResponse)
def get_health_goal(
    goal_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    goal = db.query(HealthGoal).filter(
        HealthGoal.id == goal_id,
        HealthGoal.user_id == current_user["user_id"]
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Health goal not found"
        )
    
    return goal


@router.put("/{goal_id}", response_model=HealthGoalResponse)
def update_health_goal(
    goal_id: int,
    goal_update: HealthGoalUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    goal = db.query(HealthGoal).filter(
        HealthGoal.id == goal_id,
        HealthGoal.user_id == current_user["user_id"]
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Health goal not found"
        )
    
    update_data = goal_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(goal, field, value)
    
    goal.updated_at = datetime.now(timezone.utc)
    db.add(goal)
    db.commit()
    db.refresh(goal)
    
    # Log activity if progress was updated
    if "current_value" in update_data:
        activity = ActivityLog(
            user_id=current_user["user_id"],
            activity_type="goal_progress",
            description=f"Updated goal '{goal.title}' progress to {goal.current_value} {goal.unit}"
        )
        db.add(activity)
        db.commit()
    
    return goal


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_health_goal(
    goal_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    goal = db.query(HealthGoal).filter(
        HealthGoal.id == goal_id,
        HealthGoal.user_id == current_user["user_id"]
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Health goal not found"
        )
    
    db.delete(goal)
    db.commit()
    
    return None


@router.get("/status/progress")
def get_goals_progress(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    goals = db.query(HealthGoal).filter(
        HealthGoal.user_id == current_user["user_id"]
    ).all()
    
    total_goals = len(goals)
    completed_goals = sum(1 for g in goals if g.is_completed)
    in_progress_goals = total_goals - completed_goals
    
    progress_percentage = (completed_goals / total_goals * 100) if total_goals > 0 else 0
    
    return {
        "total_goals": total_goals,
        "completed_goals": completed_goals,
        "in_progress_goals": in_progress_goals,
        "progress_percentage": round(progress_percentage, 2)
    }
