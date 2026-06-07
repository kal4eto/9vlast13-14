# Health Tracker Backend API

A comprehensive FastAPI-based backend for a personal health advisor and tracker application. This system helps users manage their health goals, track nutrition and exercise, monitor habits, and receive personalized recommendations.

## Features

### 1. **User Management**
- User registration and authentication with JWT
- Profile management with health metrics (age, weight, height)
- User stats and progress tracking

### 2. **Health Goals**
- Create and manage various health goals (weight loss, muscle gain, endurance, etc.)
- Track progress towards goals
- Goal completion status and timeline
- Progress visualization

### 3. **Nutrition Tracking**
- Log food and calorie intake
- Track macronutrients (protein, carbs, fats)
- Integration with USDA FoodData Central API for food database
- Daily nutrition summaries

### 4. **Exercise Tracking**
- Log exercises with duration and intensity
- Automatic calorie burn calculation
- Integration with Wger API for exercise database
- Daily exercise summaries and statistics

### 5. **Habit Tracking**
- Track bad habits to quit and good habits to build
- Streak counter for habit consistency
- Habit status and progress monitoring

### 6. **Achievements & Gamification**
- Unlock achievements and badges
- Point system for user engagement
- Level progression based on points

### 7. **Activity Logging**
- Comprehensive activity history
- Track all user actions and progress
- Filterable activity logs

## Technology Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT with Python-Jose
- **Password Hashing**: Bcrypt
- **External APIs**: USDA FoodData Central, Wger, Firebase
- **Container**: Docker and Docker Compose
- **Testing**: Pytest

## Project Structure

```
health-tracker/
├── core/
│   ├── __init__.py
│   ├── config.py           # Configuration management
│   ├── database.py         # Database setup
│   └── security.py         # JWT and password utilities
├── models/
│   ├── __init__.py
│   └── models.py           # SQLAlchemy models
├── schemas/
│   ├── __init__.py
│   └── schemas.py          # Pydantic schemas
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Authentication endpoints
│   ├── users.py            # User management endpoints
│   ├── health_goals.py     # Health goals endpoints
│   ├── food_entries.py     # Food logging endpoints
│   ├── exercise_entries.py # Exercise logging endpoints
│   ├── habits.py           # Habit tracking endpoints
│   └── achievements_and_logs.py  # Achievements and activity logs
├── services/
│   ├── __init__.py
│   └── integrations.py     # External API integrations
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
├── Dockerfile              # Container configuration
└── docker-compose.yml      # Multi-container setup
```

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- Docker and Docker Compose (optional)

### Local Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd health-tracker
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your configuration:
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/health_tracker
   SECRET_KEY=your-secret-key-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

5. **Create database**
   ```bash
   # The database tables are created automatically when the app starts
   ```

6. **Run the application**
   ```bash
   uvicorn main:app --reload
   ```
   The API will be available at `http://localhost:8000`

### Docker Setup

1. **Using Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Access the application**
   - API: `http://localhost:8000`
   - API Docs: `http://localhost:8000/api/docs`
   - Database: `postgresql://localhost:5432/health_tracker`

## API Documentation

### Interactive API Docs
Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/api/docs`
- **ReDoc**: `http://localhost:8000/api/redoc`

### Authentication

All protected endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <token>
```

### Main Endpoints

#### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get access token
- `GET /auth/me` - Get current user profile

#### Users
- `GET /users/{user_id}` - Get user profile
- `PUT /users/{user_id}` - Update user profile
- `GET /users/{user_id}/stats` - Get user statistics

#### Health Goals
- `POST /health-goals/` - Create health goal
- `GET /health-goals/` - List user's health goals
- `GET /health-goals/{goal_id}` - Get specific goal
- `PUT /health-goals/{goal_id}` - Update goal progress
- `DELETE /health-goals/{goal_id}` - Delete goal
- `GET /health-goals/status/progress` - Get overall goal progress

#### Food Entries
- `POST /food-entries/` - Log food
- `GET /food-entries/` - List food entries
- `GET /food-entries/{entry_id}` - Get specific entry
- `DELETE /food-entries/{entry_id}` - Delete entry
- `GET /food-entries/daily/summary` - Get daily nutrition summary

#### Exercise Entries
- `POST /exercise-entries/` - Log exercise
- `GET /exercise-entries/` - List exercises
- `GET /exercise-entries/{entry_id}` - Get specific exercise
- `DELETE /exercise-entries/{entry_id}` - Delete exercise
- `GET /exercise-entries/daily/summary` - Get daily exercise summary

#### Habits
- `POST /habits/` - Create habit
- `GET /habits/` - List habits
- `GET /habits/{habit_id}` - Get specific habit
- `PUT /habits/{habit_id}` - Update habit
- `POST /habits/{habit_id}/increment-streak` - Increment streak
- `DELETE /habits/{habit_id}` - Delete habit
- `GET /habits/stats/overview` - Get habits overview

#### Achievements
- `GET /achievements/` - List achievements
- `GET /achievements/{achievement_id}` - Get achievement
- `GET /achievements/stats/summary` - Get achievements summary

#### Activity Logs
- `GET /activity-logs/` - List activity logs
- `GET /activity-logs/{log_id}` - Get specific log

## Example Usage

### 1. Register a User
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "user123",
    "password": "securepassword",
    "full_name": "John Doe",
    "age": 30,
    "weight": 75,
    "height": 180
  }'
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "user123",
    "password": "securepassword"
  }'
```

### 3. Create a Health Goal
```bash
curl -X POST "http://localhost:8000/health-goals/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "goal_type": "weight_loss",
    "title": "Lose 5kg",
    "description": "Lose 5kg in 3 months",
    "target_value": 70,
    "unit": "kg",
    "target_date": "2024-12-31"
  }'
```

### 4. Log Food
```bash
curl -X POST "http://localhost:8000/food-entries/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Chicken Breast",
    "calories": 165,
    "protein": 31,
    "carbs": 0,
    "fat": 3.6,
    "quantity": 100,
    "unit": "g"
  }'
```

### 5. Log Exercise
```bash
curl -X POST "http://localhost:8000/exercise-entries/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "exercise_name": "Running",
    "duration": 30,
    "intensity": "high",
    "notes": "Morning run in park"
  }'
```

## External API Integrations

### USDA FoodData Central
- Provides comprehensive food nutrition database
- API Key required: `USDA_API_KEY`
- Get API key from: https://fdc.nal.usda.gov/api-key-signup.html

### Wger (Exercise Database)
- Open exercise database
- Optional API Key: `WGER_API_KEY`
- No key required for basic access
- API: https://wger.de

### Firebase / HealthKit / Google Fit
- Health data synchronization
- Optional integrations for mobile apps
- API Key required: `FIREBASE_API_KEY`

## Security Considerations

- JWT tokens expire after 30 minutes (configurable)
- Passwords are hashed with bcrypt
- CORS is configured for frontend integration
- All user data is isolated by user_id
- Input validation with Pydantic schemas
- SQL injection protection via SQLAlchemy ORM

## Production Deployment

### Environment Variables for Production
```
DATABASE_URL=postgresql://user:password@prod-db.com:5432/health_tracker
SECRET_KEY=your-very-secure-secret-key-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
ENVIRONMENT=production
DEBUG=false
```

### Recommended Improvements for Production
1. Use environment-based CORS configuration
2. Implement rate limiting
3. Add API request logging
4. Use HTTPS only
5. Implement input sanitization
6. Add database backups
7. Use connection pooling
8. Implement API versioning

## Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest tests/test_auth.py
```

## Development

### Adding New Endpoints
1. Create schema in `schemas/schemas.py`
2. Create database model in `models/models.py`
3. Create routes in `routes/your_feature.py`
4. Include router in `main.py`

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migration
alembic upgrade head
```

## Troubleshooting

### Database Connection Error
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify database exists

### Authentication Issues
- Ensure SECRET_KEY is set correctly
- Check token expiration
- Verify Authorization header format

### CORS Errors
- Check allowed_origins in main.py
- Ensure frontend URL is in the list

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Open an issue on GitHub
- Contact: support@healthtracker.local

## Roadmap

- [ ] Email notifications for goal achievements
- [ ] Advanced analytics dashboard
- [ ] Social features (friend challenges, leaderboards)
- [ ] Mobile app integration
- [ ] AI-powered recommendations
- [ ] Integration with smartwatches
- [ ] Meal planning features
- [ ] Social media sharing

---

**Version**: 1.0.0  
**Last Updated**: June 2024
