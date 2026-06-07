from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from core.database import get_db
from core.security import get_current_user
from models.models import FoodEntry, ActivityLog
from schemas.schemas import FoodEntryCreate, FoodEntryResponse

router = APIRouter(prefix="/food-entries", tags=["food-entries"])


@router.post("/", response_model=FoodEntryResponse, status_code=status.HTTP_201_CREATED)
def create_food_entry(
    entry_data: FoodEntryCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_entry = FoodEntry(
        user_id=current_user["user_id"],
        food_name=entry_data.food_name,
        calories=entry_data.calories,
        protein=entry_data.protein,
        carbs=entry_data.carbs,
        fat=entry_data.fat,
        quantity=entry_data.quantity,
        unit=entry_data.unit
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    # Log activity
    activity = ActivityLog(
        user_id=current_user["user_id"],
        activity_type="food_entry",
        description=f"Logged food: {entry_data.food_name} ({entry_data.calories} cal)"
    )
    db.add(activity)
    db.commit()
    
    return db_entry


@router.get("/", response_model=list[FoodEntryResponse])
def list_food_entries(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    entries = db.query(FoodEntry).filter(
        FoodEntry.user_id == current_user["user_id"]
    ).order_by(FoodEntry.entry_date.desc()).offset(skip).limit(limit).all()
    
    return entries


@router.get("/{entry_id}", response_model=FoodEntryResponse)
def get_food_entry(
    entry_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    entry = db.query(FoodEntry).filter(
        FoodEntry.id == entry_id,
        FoodEntry.user_id == current_user["user_id"]
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food entry not found"
        )
    
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_food_entry(
    entry_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    entry = db.query(FoodEntry).filter(
        FoodEntry.id == entry_id,
        FoodEntry.user_id == current_user["user_id"]
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food entry not found"
        )
    
    db.delete(entry)
    db.commit()
    
    return None


@router.get("/daily/summary")
def get_daily_food_summary(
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
    
    entries = db.query(FoodEntry).filter(
        FoodEntry.user_id == current_user["user_id"],
        FoodEntry.entry_date >= datetime.combine(target_date, datetime.min.time()),
        FoodEntry.entry_date < datetime.combine(target_date, datetime.max.time())
    ).all()
    
    total_calories = sum(e.calories for e in entries) if entries else 0
    total_protein = sum(e.protein for e in entries if e.protein) if entries else 0
    total_carbs = sum(e.carbs for e in entries if e.carbs) if entries else 0
    total_fat = sum(e.fat for e in entries if e.fat) if entries else 0
    
    return {
        "date": date,
        "entries_count": len(entries),
        "total_calories": total_calories,
        "total_protein": total_protein,
        "total_carbs": total_carbs,
        "total_fat": total_fat,
        "entries": entries
    }
