# Health Tracker API Routes Documentation

## Overview
Complete list of all available API endpoints grouped by functionality.

---

## Authentication Routes (`/auth`)

### Register User
- **POST** `/auth/register`
- **Request Body:**
  ```json
  {
    "email": "user@example.com",
    "username": "username",
    "password": "password",
    "full_name": "John Doe",
    "age": 30,
    "weight": 75.5,
    "height": 180
  }
  ```
- **Response:** User profile (201 Created)

### Login
- **POST** `/auth/login`
- **Query Parameters:** 
  - `username` (string) - Username or email
  - `password` (string) - User password
- **Response:** Access token (200 OK)
  ```json
  {
    "access_token": "eyJhbGc...",
    "token_type": "bearer"
  }
  ```

### Get Current User
- **GET** `/auth/me`
- **Authentication:** Required
- **Response:** Current user profile (200 OK)

---

## User Routes (`/users`)

### Get User Profile
- **GET** `/users/{user_id}`
- **Response:** User profile with stats (200 OK)

### Update User Profile
- **PUT** `/users/{user_id}`
- **Authentication:** Required (own profile only)
- **Request Body:**
  ```json
  {
    "full_name": "John Updated",
    "age": 31,
    "weight": 74,
    "height": 180
  }
  ```
- **Response:** Updated user profile (200 OK)

### Get User Statistics
- **GET** `/users/{user_id}/stats`
- **Authentication:** Required (own stats only)
- **Response:** User statistics (200 OK)
  ```json
  {
    "user_id": 1,
    "total_goals": 5,
    "completed_goals": 2,
    "total_exercises": 15,
    "total_calories_logged": 45000,
    "total_achievements": 8,
    "total_points": 150
  }
  ```

---

## Health Goals Routes (`/health-goals`)

### Create Health Goal
- **POST** `/health-goals/`
- **Authentication:** Required
- **Request Body:**
  ```json
  {
    "goal_type": "weight_loss",
    "title": "Lose 5kg",
    "description": "Achieve target weight",
    "target_value": 70,
    "unit": "kg",
    "target_date": "2024-12-31"
  }
  ```
- **Response:** Created goal (201 Created)

### List Health Goals
- **GET** `/health-goals/`
- **Authentication:** Required
- **Query Parameters:**
  - `skip` (int, default: 0) - Pagination offset
  - `limit` (int, default: 10) - Results per page
- **Response:** List of goals (200 OK)

### Get Single Goal
- **GET** `/health-goals/{goal_id}`
- **Authentication:** Required
- **Response:** Goal details (200 OK)

### Update Goal Progress
- **PUT** `/health-goals/{goal_id}`
- **Authentication:** Required
- **Request Body:**
  ```json
  {
    "current_value": 72,
    "is_completed": false
  }
  ```
- **Response:** Updated goal (200 OK)

### Delete Goal
- **DELETE** `/health-goals/{goal_id}`
- **Authentication:** Required
- **Response:** No content (204 No Content)

### Get Goals Progress Overview
- **GET** `/health-goals/status/progress`
- **Authentication:** Required
- **Response:** Progress statistics (200 OK)
  ```json
  {
    "total_goals": 5,
    "completed_goals": 2,
    "in_progress_goals": 3,
    "progress_percentage": 40
  }
  ```

---

## Food Entries Routes (`/food-entries`)

### Log Food Entry
- **POST** `/food-entries/`
- **Authentication:** Required
- **Request Body:**
  ```json
  {
    "food_name": "Chicken Breast",
    "calories": 165,
    "protein": 31,
    "carbs": 0,
    "fat": 3.6,
    "quantity": 100,
    "unit": "g"
  }
  ```
- **Response:** Created entry (201 Created)

### List Food Entries
- **GET** `/food-entries/`
- **Authentication:** Required
- **Query Parameters:**
  - `skip` (int, default: 0)
  - `limit` (int, default: 10)
- **Response:** List of entries (200 OK)

### Get Single Entry
- **GET** `/food-entries/{entry_id}`
- **Authentication:** Required
- **Response:** Entry details (200 OK)

### Delete Entry
- **DELETE** `/food-entries/{entry_id}`
- **Authentication:** Required
- **Response:** No content (204 No Content)

### Get Daily Nutrition Summary
- **GET** `/food-entries/daily/summary`
- **Authentication:** Required
- **Query Parameters:**
  - `date` (string, required) - Date in YYYY-MM-DD format
- **Response:** Daily summary (200 OK)
  ```json
  {
    "date": "2024-06-07",
    "entries_count": 3,
    "total_calories": 2500,
    "total_protein": 150,
    "total_carbs": 200,
    "total_fat": 80
  }
  ```

---

## Exercise Entries Routes (`/exercise-entries`)

### Log Exercise
- **POST** `/exercise-entries/`
- **Authentication:** Required
- **Request Body:**
  ```json
  {
    "exercise_name": "Running",
    "duration": 30,
    "intensity": "high",
    "notes": "Morning jog"
  }
  ```
- **Response:** Created entry (201 Created)

### List Exercises
- **GET** `/exercise-entries/`
- **Authentication:** Required
- **Query Parameters:**
  - `skip` (int, default: 0)
  - `limit` (int, default: 10)
- **Response:** List of exercises (200 OK)

### Get Single Exercise
- **GET** `/exercise-entries/{entry_id}`
- **Authentication:** Required
- **Response:** Exercise details (200 OK)

### Delete Exercise
- **DELETE** `/exercise-entries/{entry_id}`
- **Authentication:** Required
- **Response:** No content (204 No Content)

### Get Daily Exercise Summary
- **GET** `/exercise-entries/daily/summary`
- **Authentication:** Required
- **Query Parameters:**
  - `date` (string, required) - Date in YYYY-MM-DD format
- **Response:** Daily summary (200 OK)
  ```json
  {
    "date": "2024-06-07",
    "entries_count": 2,
    "total_duration_minutes": 60,
    "total_calories_burned": 600
  }
  ```

---

## Habits Routes (`/habits`)

### Create Habit
- **POST** `/habits/`
- **Authentication:** Required
- **Request Body:**
  ```json
  {
    "habit_name": "Quit Smoking",
    "description": "Stop smoking cigarettes",
    "habit_type": "bad_habit_to_quit",
    "target_quit_date": "2024-12-31"
  }
  ```
- **Response:** Created habit (201 Created)

### List Habits
- **GET** `/habits/`
- **Authentication:** Required
- **Query Parameters:**
  - `skip` (int, default: 0)
  - `limit` (int, default: 10)
- **Response:** List of habits (200 OK)

### Get Single Habit
- **GET** `/habits/{habit_id}`
- **Authentication:** Required
- **Response:** Habit details (200 OK)

### Update Habit
- **PUT** `/habits/{habit_id}`
- **Authentication:** Required
- **Request Body:**
  ```json
  {
    "streak_days": 10,
    "is_active": true
  }
  ```
- **Response:** Updated habit (200 OK)

### Increment Habit Streak
- **POST** `/habits/{habit_id}/increment-streak`
- **Authentication:** Required
- **Response:** Updated streak (200 OK)
  ```json
  {
    "streak_days": 11,
    "habit_id": 1
  }
  ```

### Delete Habit
- **DELETE** `/habits/{habit_id}`
- **Authentication:** Required
- **Response:** No content (204 No Content)

### Get Habits Overview
- **GET** `/habits/stats/overview`
- **Authentication:** Required
- **Response:** Habits statistics (200 OK)
  ```json
  {
    "total_habits": 3,
    "active_habits": 2,
    "bad_habits_tracked": 1,
    "good_habits_tracked": 2,
    "average_streak": 7.33,
    "max_streak": 15
  }
  ```

---

## Achievements Routes (`/achievements`)

### List Achievements
- **GET** `/achievements/`
- **Authentication:** Required
- **Query Parameters:**
  - `skip` (int, default: 0)
  - `limit` (int, default: 10)
- **Response:** List of achievements (200 OK)

### Get Single Achievement
- **GET** `/achievements/{achievement_id}`
- **Authentication:** Required
- **Response:** Achievement details (200 OK)

### Get Achievements Summary
- **GET** `/achievements/stats/summary`
- **Authentication:** Required
- **Response:** Achievements summary (200 OK)
  ```json
  {
    "total_achievements": 8,
    "total_points": 150,
    "level": 3
  }
  ```

---

## Activity Logs Routes (`/activity-logs`)

### List Activity Logs
- **GET** `/activity-logs/`
- **Authentication:** Required
- **Query Parameters:**
  - `skip` (int, default: 0)
  - `limit` (int, default: 20)
  - `activity_type` (string, optional) - Filter by type
- **Response:** List of logs (200 OK)

### Get Single Log
- **GET** `/activity-logs/{log_id}`
- **Authentication:** Required
- **Response:** Log details (200 OK)

---

## Health Check Routes

### Health Status
- **GET** `/health`
- **Authentication:** Not required
- **Response:** Server health status (200 OK)
  ```json
  {
    "status": "healthy",
    "environment": "development",
    "version": "1.0.0"
  }
  ```

### API Information
- **GET** `/api/v1`
- **Authentication:** Not required
- **Response:** API information (200 OK)

---

## Common Status Codes

- **200 OK** - Successful GET/PUT request
- **201 Created** - Successful POST request
- **204 No Content** - Successful DELETE request
- **400 Bad Request** - Invalid request data
- **401 Unauthorized** - Missing or invalid authentication token
- **403 Forbidden** - Not authorized to access resource
- **404 Not Found** - Resource not found
- **500 Internal Server Error** - Server error

## Authentication

All endpoints marked as "Authentication: Required" need a valid JWT token in the Authorization header:

```
Authorization: Bearer <your_access_token>
```

Get your token by calling the `/auth/login` endpoint.
