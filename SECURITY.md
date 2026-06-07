# Security Best Practices Implementation

## Overview
This document explains the security measures implemented in the Health Tracker API to protect sensitive data and system operations.

## User Roles & Permissions

### Three-Tier Permission System

#### 1. **Regular User (default)**
- Can only access and modify their own data
- Cannot access other users' information
- Cannot perform administrative tasks
- Can create goals, log food/exercises, track habits

#### 2. **Staff Member**
- All user permissions
- Can view all user profiles and activity logs
- Can generate reports
- **Cannot** modify system configuration or user roles
- **Cannot** access API keys or secrets

#### 3. **Administrator**
- All staff permissions
- Can promote/demote users to staff or admin
- Can deactivate/reactivate user accounts
- Can view system-wide statistics
- Can access audit logs
- **Cannot** directly access SECRET_KEY - it's stored in environment only

## Key Security Features

### 1. **Secret Key Protection**
```python
# ✅ SECURE: Keys stored in environment variables
SECRET_KEY = os.getenv("SECRET_KEY")  # Never hardcoded

# ✅ SECURE: Never exposed in API responses
# API responses NEVER include SECRET_KEY, API keys, or passwords

# ❌ INSECURE (what we prevent)
# - Logging secrets
# - Including secrets in error messages
# - Sending secrets to frontend
```

### 2. **Role-Based Access Control (RBAC)**
```python
# Admin-only endpoint example
@router.post("/admin/promote-to-staff/{user_id}")
def promote_user_to_staff(
    user_id: int,
    admin_user: User = Depends(require_admin),  # ← Enforces admin check
    db: Session = Depends(get_db)
):
    # Only admins can reach this code
```

### 3. **Permission Decorators**

#### `require_admin`
- Verifies user is admin
- Checks account is active
- Raises 403 Forbidden if unauthorized

#### `require_staff`
- Verifies user is staff or admin
- Checks account is active
- Raises 403 Forbidden if unauthorized

#### Helper Functions
```python
is_staff(user)           # Returns True if user is staff or admin
is_admin(user)           # Returns True if user is admin
is_user_owner_or_staff() # Check resource ownership or staff access
```

### 4. **Data Isolation**

All queries are filtered by user ID:
```python
@router.get("/health-goals/")
def list_health_goals(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only returns goals for current user
    goals = db.query(HealthGoal).filter(
        HealthGoal.user_id == current_user["user_id"]  # ← Data isolation
    ).all()
```

### 5. **Password Security**
- Passwords hashed with bcrypt (never stored plaintext)
- Passwords never returned in API responses
- Password change requires old password verification

### 6. **JWT Token Security**
- Tokens expire after 30 minutes (configurable)
- Tokens include user ID but not sensitive data
- Tokens verified on every protected endpoint

## Admin-Only Endpoints

### User Management
- `POST /admin/promote-to-staff/{user_id}` - Make user a staff member
- `POST /admin/promote-to-admin/{user_id}` - Make user an admin
- `POST /admin/demote-to-user/{user_id}` - Demote back to regular user
- `POST /admin/deactivate-user/{user_id}` - Deactivate account
- `POST /admin/reactivate-user/{user_id}` - Reactivate account

### Monitoring
- `GET /admin/users` - List all users
- `GET /admin/users/{user_id}` - Get detailed user info
- `GET /admin/system-stats` - System statistics
- `GET /admin/audit-log` - View audit trail
- `GET /admin/permissions-info` - Permission levels info

## Environment Variables (Never in Code)

```bash
# .env file - NEVER commit to git
DATABASE_URL=postgresql://user:password@localhost:5432/health_tracker
SECRET_KEY=your-very-secure-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
USDA_API_KEY=***secret***
WGER_API_KEY=***secret***
FIREBASE_API_KEY=***secret***
```

### Why This Matters
```python
# ❌ BAD - Secret in code
SECRET_KEY = "my-secret-key"

# ✅ GOOD - Secret in environment
SECRET_KEY = os.getenv("SECRET_KEY")

# ✅ BEST - With fallback for security
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("SECRET_KEY not configured!")
```

## API Response Filtering

### Never Expose
- `hashed_password` - passwords never sent
- `SECRET_KEY` - never in responses
- API keys (USDA_API_KEY, etc.)
- Database connection strings
- Internal system paths
- Debug information in production

### Safe to Expose
- User ID, email, username
- Public user profile info (name, age, weight, height)
- User's own data (goals, food logs, etc.)
- Timestamps, role
- Public statistics

## Authentication Flow

```
1. User registers with email/password
   ↓
2. Password hashed with bcrypt
   ↓
3. User login with credentials
   ↓
4. Credentials verified against hash
   ↓
5. JWT token created (includes user_id)
   ↓
6. Token sent to frontend
   ↓
7. Frontend includes token in Authorization header
   ↓
8. Backend verifies token on protected endpoints
   ↓
9. Request allowed/denied based on role & permissions
```

## Cross-Site Attack Prevention

### CORS Configuration
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ← Specify actual origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Production Recommendation
```python
allow_origins=[
    "https://frontend.example.com",
    "https://app.example.com"
]
```

## Logging & Audit Trail

All sensitive actions logged in `activity_logs` table:
- User registration
- Goal creation
- Food/exercise entries
- Habit updates
- Achievement unlocks
- Role changes (admin)
- Deactivations (admin)

**Logs include:**
- User ID
- Activity type
- Description
- Timestamp

**Logs do NOT include:**
- Passwords
- API keys
- Secrets

## Rate Limiting (Recommended Future)

```python
# To add rate limiting:
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/auth/login")
@limiter.limit("5/minute")
def login(...):
    # Max 5 login attempts per minute per IP
```

## SQL Injection Protection

Using SQLAlchemy ORM (safe):
```python
# ✅ SAFE - SQLAlchemy handles escaping
user = db.query(User).filter(User.email == email).first()

# ❌ NEVER - Raw SQL queries (vulnerable)
# user = db.execute(f"SELECT * FROM users WHERE email = '{email}'")
```

## Deployment Checklist

- [ ] Change DEBUG to False
- [ ] Set strong SECRET_KEY (random 32+ characters)
- [ ] Specify allowed CORS origins
- [ ] Use HTTPS only
- [ ] Use PostgreSQL (not SQLite) in production
- [ ] Set strong database password
- [ ] Rotate API keys periodically
- [ ] Monitor audit logs
- [ ] Backup database regularly
- [ ] Use environment-specific .env files

## Common Security Mistakes to Avoid

1. ❌ Logging passwords or tokens
2. ❌ Including secrets in error messages
3. ❌ Hardcoding API keys
4. ❌ Returning hashed passwords in responses
5. ❌ Allowing cross-origin requests from any domain
6. ❌ Using SQLite in production
7. ❌ Not validating user input
8. ❌ Storing plain text passwords
9. ❌ Exposing detailed error messages in production
10. ❌ Not checking user permissions

## Additional Resources

- OWASP Top 10: https://owasp.org/www-project-top-ten/
- FastAPI Security: https://fastapi.tiangolo.com/tutorial/security/
- JWT Best Practices: https://tools.ietf.org/html/rfc8949
- CORS Explained: https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS

---

**Last Updated:** June 2024  
**Security Level:** Production-Ready with RBAC
