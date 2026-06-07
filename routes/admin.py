from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from core.database import get_db
from core.permissions import require_admin
from models.models import User

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
def list_all_users(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 10
):
    """List all users (Admin only)"""
    users = db.query(User).offset(skip).limit(limit).all()
    
    return [
        {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "is_active": user.is_active,
            "created_at": user.created_at,
            "activity_count": len(user.activity_logs) if user.activity_logs else 0
        }
        for user in users
    ]


@router.get("/users/{user_id}")
def get_user_details(
    user_id: int,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get detailed user information (Admin only)"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "age": user.age,
        "weight": user.weight,
        "height": user.height,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
        "health_goals_count": len(user.health_goals),
        "food_entries_count": len(user.food_entries),
        "exercise_entries_count": len(user.exercise_entries),
        "habits_count": len(user.habits),
        "achievements_count": len(user.achievements),
        "activity_logs_count": len(user.activity_logs)
    }


@router.get("/system-stats")
def get_system_statistics(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get system-wide statistics (Admin only)"""
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    staff_count = db.query(User).filter(User.role == "staff").count()
    admin_count = db.query(User).filter(User.role == "admin").count()
    
    return {
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": total_users - active_users,
        "staff_members": staff_count,
        "admins": admin_count,
        "regular_users": total_users - staff_count - admin_count
    }


@router.get("/audit-log")
def get_audit_log(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """Get system audit log (Admin only)"""
    from models.models import ActivityLog
    
    logs = db.query(ActivityLog).order_by(
        ActivityLog.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return [
        {
            "id": log.id,
            "user_id": log.user_id,
            "activity_type": log.activity_type,
            "description": log.description,
            "created_at": log.created_at
        }
        for log in logs
    ]


@router.get("/permissions-info")
def get_permissions_info(
    user: User = Depends(require_admin)
):
    """Get information about permission levels (Admin/Staff only)"""
    return {
        "permission_levels": {
            "user": {
                "description": "Regular user - can manage own data only",
                "permissions": [
                    "view_own_profile",
                    "edit_own_profile",
                    "create_goals",
                    "log_food",
                    "log_exercises",
                    "track_habits",
                    "view_own_analytics"
                ]
            },
            "staff": {
                "description": "Staff member - can view user data for support",
                "permissions": [
                    "all_user_permissions",
                    "view_all_user_profiles",
                    "view_all_activity_logs",
                    "generate_reports"
                ]
            },
            "admin": {
                "description": "Administrator - full system access",
                "permissions": [
                    "all_staff_permissions",
                    "manage_user_roles",
                    "deactivate_users",
                    "view_system_statistics",
                    "access_audit_logs",
                    "system_configuration"
                ]
            }
        },
        "your_role": user.role,
        "your_permissions": get_user_permissions(user)
    }


def get_user_permissions(user: User) -> list:
    """Get list of permissions for user based on role"""
    if user.role == "admin":
        return [
            "view_own_profile", "edit_own_profile",
            "create_goals", "log_food", "log_exercises", "track_habits",
            "view_own_analytics",
            "view_all_user_profiles", "view_all_activity_logs",
            "generate_reports",
            "manage_user_roles", "deactivate_users",
            "view_system_statistics", "access_audit_logs",
            "system_configuration"
        ]
    elif user.role == "staff":
        return [
            "view_own_profile", "edit_own_profile",
            "create_goals", "log_food", "log_exercises", "track_habits",
            "view_own_analytics",
            "view_all_user_profiles", "view_all_activity_logs",
            "generate_reports"
        ]
    else:  # regular user
        return [
            "view_own_profile", "edit_own_profile",
            "create_goals", "log_food", "log_exercises", "track_habits",
            "view_own_analytics"
        ]


@router.post("/create-initial-admin")
def create_initial_admin(
    db: Session = Depends(get_db)
):
    """
    Create initial admin user if no admin exists (security endpoint).
    Can only be called if no admin exists yet.
    """
    from models.models import User
    from core.security import get_password_hash
    
    admin_exists = db.query(User).filter(User.role == "admin").first()
    if admin_exists:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin user already exists"
        )
    
    # Create admin with secure password
    admin_user = User(
        email="admin@healthtracker.local",
        username="admin",
        hashed_password=get_password_hash("ChangeMe123!SecurePass"),
        full_name="System Administrator",
        role="admin",
        is_admin=True,
        is_staff=True
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    
    return {
        "message": "Initial admin user created",
        "username": admin_user.username,
        "email": admin_user.email,
        "warning": "IMPORTANT: Change the admin password immediately! Default password is 'ChangeMe123!SecurePass'",
        "user_id": admin_user.id
    }
