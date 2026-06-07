# Quick Reference: Security Features

## Permission Matrix

```
┌─────────────────────┬──────────┬────────┬───────┐
│ Operation           │ Regular  │ Staff  │ Admin │
├─────────────────────┼──────────┼────────┼───────┤
│ View own data       │    ✅    │   ✅   │   ✅  │
│ Edit own data       │    ✅    │   ✅   │   ✅  │
│ View all users      │    ❌    │   ✅   │   ✅  │
│ View audit logs     │    ❌    │   ✅   │   ✅  │
│ Promote to staff    │    ❌    │   ❌   │   ✅  │
│ Promote to admin    │    ❌    │   ❌   │   ✅  │
│ Deactivate user     │    ❌    │   ❌   │   ✅  │
│ Access SECRET_KEY   │    ❌    │   ❌   │   ❌  │
│ Access API keys     │    ❌    │   ❌   │   ❌  │
└─────────────────────┴──────────┴────────┴───────┘
```

## Protected Data (Inaccessible via API)

| Data | Location | Access |
|------|----------|--------|
| SECRET_KEY | `.env` file | Environment only |
| USDA_API_KEY | `.env` file | Environment only |
| WGER_API_KEY | `.env` file | Environment only |
| FIREBASE_API_KEY | `.env` file | Environment only |
| hashed_password | Database | Never in API responses |
| Database URL | `.env` file | Environment only |

## API Endpoints Security Level

### Authentication (Public)
- `POST /auth/register` - ⭐ Public
- `POST /auth/login` - ⭐ Public
- `GET /auth/me` - 🔒 User token required
- `POST /auth/admin/promote-to-staff/{user_id}` - 🔴 Admin only
- `POST /auth/admin/promote-to-admin/{user_id}` - 🔴 Admin only
- `POST /auth/admin/demote-to-user/{user_id}` - 🔴 Admin only
- `POST /auth/admin/deactivate-user/{user_id}` - 🔴 Admin only
- `POST /auth/admin/reactivate-user/{user_id}` - 🔴 Admin only

### Admin Panel
- `GET /admin/users` - 🔴 Admin only
- `GET /admin/users/{user_id}` - 🔴 Admin only
- `GET /admin/system-stats` - 🔴 Admin only
- `GET /admin/audit-log` - 🔴 Admin only
- `GET /admin/permissions-info` - 🟡 Staff + Admin

### User Data (Protected)
- All endpoints require user token
- Each query filters by `current_user["user_id"]`
- Users can only see their own data
- Staff can see all data
- Admin can see all data

## Password Policy

- **Length:** Minimum 8 characters (enforced by client)
- **Hashing:** Bcrypt with salt rounds
- **Expiration:** No forced expiration (optional feature)
- **History:** Not enforced (optional feature)
- **Complexity:** Not enforced (optional feature)

## Token Security

- **Type:** JWT (JSON Web Token)
- **Algorithm:** HS256 (default)
- **Expiration:** 30 minutes (configurable)
- **Includes:** User ID only (no sensitive data)
- **Signing:** SECRET_KEY from environment

## Common Scenarios

### Scenario 1: Regular User Tries to Access Another User's Data
```
Request: GET /health-goals/ (with user123's token)
         Filter applied: WHERE user_id = 123
         
Attacker tries: GET /users/999 (with user123's token)
Response: 404 Not Found (they don't exist for this user)
```

### Scenario 2: User Tries to Access Admin Endpoint
```
Request: POST /admin/promote-to-staff/5 (with user token)
Response: 403 Forbidden
Error: "Staff access required"
```

### Scenario 3: Admin Tries to Retrieve SECRET_KEY
```
Request: GET /config (with admin token)
Response: 200 OK
Content: {"status": "ok", "version": "1.0.0"}
         (No SECRET_KEY exposed)

Reality: SECRET_KEY only exists in environment, never in memory variables
```

### Scenario 4: Someone Tries to Access .env File
```
If .env is committed to git: ❌ LEAKED (don't do this!)
If .env is in .gitignore: ✅ PROTECTED (correct)
If .env is on server: ✅ Protected by OS permissions
```

## Setup Security Checklist

- [ ] Copy `.env.example` to `.env`
- [ ] Generate strong SECRET_KEY
- [ ] Set `ENVIRONMENT=production` for production
- [ ] Set `DEBUG=false` for production
- [ ] Specify CORS origins for production
- [ ] Create initial admin: `POST /admin/create-initial-admin`
- [ ] Change admin password immediately
- [ ] Store `.env` securely (not in git)
- [ ] Use different `.env` per environment
- [ ] Rotate API keys regularly

## Development vs Production

### Development (.env)
```
DATABASE_URL=postgresql://user:password@localhost:5432/health_tracker
SECRET_KEY=dev-key-for-testing-only
ENVIRONMENT=development
DEBUG=true
```

### Production (.env)
```
DATABASE_URL=postgresql://produser:SecurePass123@prod-db.com:5432/health_tracker
SECRET_KEY=<generate-with: python -c "import secrets; print(secrets.token_urlsafe(32))">
ENVIRONMENT=production
DEBUG=false
```

## Monitoring

### What to Watch
- `GET /admin/audit-log` - Check for unusual role changes
- `GET /admin/system-stats` - Monitor user growth
- Database logs - Check for failed login attempts
- Error logs - Look for security-related errors

### Red Flags
- ⚠️ Multiple failed login attempts from same IP
- ⚠️ Unusual role promotions to admin
- ⚠️ Access from unexpected locations
- ⚠️ High volume of requests in short time
- ⚠️ Users accessing other users' data

## Password Reset Flow (Future Enhancement)

```
1. User clicks "Forgot Password"
2. User enters email
3. System generates reset token
4. Token sent to user's email (not in URL)
5. User clicks link, redirected to frontend
6. Frontend uses token to validate reset
7. User sets new password
8. System hashes and stores new password
9. Old tokens invalidated
```

## Two-Factor Authentication (Future Enhancement)

```
1. User enables 2FA in settings
2. System generates QR code (TOTP)
3. User scans with authenticator app
4. User enters code to verify
5. System stores backup codes
6. On login: password + TOTP code required
7. Login logs show 2FA used
```

## Rate Limiting (Recommended Implementation)

```python
from slowapi import Limiter

# Prevent brute force
@app.post("/auth/login")
@limiter.limit("5/minute")
def login(...):
    pass

# Prevent spam
@app.post("/food-entries/")
@limiter.limit("100/hour")
def create_food_entry(...):
    pass

# Prevent enumeration
@app.get("/users/{user_id}")
@limiter.limit("60/hour")
def get_user(...):
    pass
```

## Key Takeaways

1. **SECRET_KEY stays in .env** - Never in code or responses
2. **Passwords are hashed** - Never sent over API
3. **Tokens expire** - Forces re-authentication
4. **Permissions enforced** - Even admins can't access secrets
5. **Data isolated** - Users can only see their own
6. **Audit trail** - All admin actions logged
7. **SQL safe** - ORM prevents injection
8. **CORS protected** - Prevents cross-site attacks

## Support

- See `SECURITY.md` for detailed documentation
- See `SECURITY_EXPLANATION.md` for examples
- Check `/admin/permissions-info` for role details
- View `API_ROUTES.md` for all endpoints
