from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    age: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None


class UserProfile(UserBase):
    id: int
    role: str
    is_active: bool
    is_premium: bool = False
    premium_until: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SubscribeRequest(BaseModel):
    plan: str = Field("monthly", pattern="^(monthly|yearly)$")
    cardholder: str
    card_number: str


class UserProfileAdmin(UserProfile):
    is_staff: bool
    is_admin: bool


class UserRoleUpdate(BaseModel):
    role: str = Field(..., pattern="^(user|staff|admin)$")


class UserStatusUpdate(BaseModel):
    is_active: bool


# Health Goal Schemas
class HealthGoalBase(BaseModel):
    goal_type: str
    title: str
    description: Optional[str] = None
    target_value: Optional[float] = None
    unit: Optional[str] = None
    target_date: Optional[datetime] = None


class HealthGoalCreate(HealthGoalBase):
    pass


class HealthGoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    current_value: Optional[float] = None
    target_value: Optional[float] = None
    is_completed: Optional[bool] = None


class HealthGoalResponse(HealthGoalBase):
    id: int
    user_id: int
    current_value: float
    is_completed: bool
    start_date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Food Entry Schemas
class FoodEntryBase(BaseModel):
    food_name: str
    calories: float
    protein: Optional[float] = None
    carbs: Optional[float] = None
    fat: Optional[float] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None


class FoodEntryCreate(FoodEntryBase):
    pass


class FoodEntryResponse(FoodEntryBase):
    id: int
    user_id: int
    usda_fdc_id: Optional[str] = None
    entry_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


# Exercise Entry Schemas
class ExerciseEntryBase(BaseModel):
    exercise_name: str
    duration: int = Field(..., gt=0, description="Duration in minutes")
    intensity: str = Field(..., pattern="^(low|medium|high)$")
    notes: Optional[str] = None


class ExerciseEntryCreate(ExerciseEntryBase):
    pass


class ExerciseEntryResponse(ExerciseEntryBase):
    id: int
    user_id: int
    calories_burned: Optional[float] = None
    wger_exercise_id: Optional[str] = None
    entry_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


# Habit Schemas
class HabitBase(BaseModel):
    habit_name: str
    description: Optional[str] = None
    habit_type: str = Field(..., pattern="^(bad_habit_to_quit|good_habit_to_build)$")
    target_quit_date: Optional[datetime] = None


class HabitCreate(HabitBase):
    pass


class HabitUpdate(BaseModel):
    streak_days: Optional[int] = None
    is_active: Optional[bool] = None


class HabitResponse(HabitBase):
    id: int
    user_id: int
    start_date: datetime
    streak_days: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Activity Log Schemas
class ActivityLogBase(BaseModel):
    activity_type: str
    description: str


class ActivityLogResponse(ActivityLogBase):
    id: int
    user_id: int
    extra_data: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Achievement Schemas
class AchievementBase(BaseModel):
    title: str
    description: Optional[str] = None
    points: int = 10


class AchievementResponse(AchievementBase):
    id: int
    user_id: int
    badge_icon: Optional[str] = None
    unlocked_at: datetime

    class Config:
        from_attributes = True


# Authentication Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: int


# Daily Summary Schema
class DailySummary(BaseModel):
    date: datetime
    total_calories_consumed: float
    total_calories_burned: float
    net_calories: float
    protein: float
    carbs: float
    fat: float
    exercises_count: int
    goals_completed: int
