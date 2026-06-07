from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from core.database import get_db
from core.security import get_current_user
from models.models import Achievement, ActivityLog
from schemas.schemas import AchievementResponse, ActivityLogResponse

router = APIRouter(tags=["achievements-and-logs"])


# Achievements Endpoints
@router.get("/achievements/", response_model=list[AchievementResponse], tags=["achievements"])
def list_achievements(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    achievements = db.query(Achievement).filter(
        Achievement.user_id == current_user["user_id"]
    ).order_by(Achievement.unlocked_at.desc()).offset(skip).limit(limit).all()
    
    return achievements


@router.get("/achievements/{achievement_id}", response_model=AchievementResponse, tags=["achievements"])
def get_achievement(
    achievement_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    achievement = db.query(Achievement).filter(
        Achievement.id == achievement_id,
        Achievement.user_id == current_user["user_id"]
    ).first()
    
    if not achievement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Achievement not found"
        )
    
    return achievement


@router.get("/achievements/stats/summary", tags=["achievements"])
def get_achievements_summary(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    achievements = db.query(Achievement).filter(
        Achievement.user_id == current_user["user_id"]
    ).all()
    
    total_achievements = len(achievements)
    total_points = sum(a.points for a in achievements)
    
    return {
        "total_achievements": total_achievements,
        "total_points": total_points,
        "level": calculate_level(total_points)
    }


# Activity Logs Endpoints
@router.get("/activity-logs/", response_model=list[ActivityLogResponse], tags=["activity-logs"])
def list_activity_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    activity_type: str = Query(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(ActivityLog).filter(
        ActivityLog.user_id == current_user["user_id"]
    )
    
    if activity_type:
        query = query.filter(ActivityLog.activity_type == activity_type)
    
    logs = query.order_by(ActivityLog.created_at.desc()).offset(skip).limit(limit).all()
    
    return logs


@router.get("/activity-logs/{log_id}", response_model=ActivityLogResponse, tags=["activity-logs"])
def get_activity_log(
    log_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    log = db.query(ActivityLog).filter(
        ActivityLog.id == log_id,
        ActivityLog.user_id == current_user["user_id"]
    ).first()
    
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity log not found"
        )
    
    return log


def calculate_level(points: int) -> int:
    """Calculate user level based on total points"""
    if points < 100:
        return 1
    elif points < 250:
        return 2
    elif points < 500:
        return 3
    elif points < 1000:
        return 4
    else:
        return 5
