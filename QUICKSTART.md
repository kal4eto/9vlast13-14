# Quick Start Guide

## Run the full app (website + backend) in 2 steps

The backend now serves the web app itself, so the whole thing runs at one address.
The backend uses SQLite by default, so there is nothing to install for the database.
See `ИНСТАЛАЦИЯ.md` for the Bulgarian guide, including how to install it as an app.

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Start the backend (creates health_tracker.db automatically on first run)
uvicorn main:app --reload
```

```text
# 3. Open the app
Go to http://localhost:8000 in your browser, then register an account.
In Chrome you can also click "Install" in the address bar to install it as an app.
```

Your food, exercise and habit data is saved to the backend database.
Keep the `uvicorn` window open while using the app.

## Get Started with the API only (Swagger)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
uvicorn main:app --reload

# 3. Visit API documentation
# Open in browser: http://localhost:8000/api/docs
```

## First Steps

### 1. Register a User
Open Swagger UI at `http://localhost:8000/api/docs` and:

1. Click "Try it out" on `/auth/register`
2. Fill in the request body:
```json
{
  "email": "user@example.com",
  "username": "user123",
  "password": "securepass",
  "full_name": "John Doe",
  "age": 30,
  "weight": 75.5,
  "height": 180
}
```
3. Click "Execute"

### 2. Login
1. Click "Try it out" on `/auth/login`
2. Fill in username and password from step 1
3. Copy the `access_token` from the response

### 3. Create a Health Goal
1. Click "Try it out" on `POST /health-goals/`
2. Click "Authorize" button at top and paste your token
3. Fill in the request body:
```json
{
  "goal_type": "weight_loss",
  "title": "Lose 5kg",
  "target_value": 70,
  "unit": "kg",
  "target_date": "2024-12-31"
}
```
4. Click "Execute"

### 4. Log Food Entry
1. Click "Try it out" on `POST /food-entries/`
2. Make sure you're authorized with your token
3. Fill in:
```json
{
  "food_name": "Chicken Breast",
  "calories": 165,
  "protein": 31,
  "carbs": 0,
  "fat": 3.6
}
```
4. Click "Execute"

### 5. Log Exercise
1. Click "Try it out" on `POST /exercise-entries/`
2. Fill in:
```json
{
  "exercise_name": "Running",
  "duration": 30,
  "intensity": "high"
}
```
3. Click "Execute"

## Useful Commands

### Check API Status
```bash
curl http://localhost:8000/health
```

### View Database (if using local PostgreSQL)
```bash
psql -U user -d health_tracker -h localhost
# Then query: SELECT * FROM users;
```

### Stop Docker Services
```bash
docker-compose down
```

### View Docker Logs
```bash
docker-compose logs -f api
```

## API Endpoints Overview

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/auth/register` | POST | Create new account |
| `/auth/login` | POST | Get access token |
| `/health-goals/` | POST | Create goal |
| `/food-entries/` | POST | Log food |
| `/exercise-entries/` | POST | Log exercise |
| `/habits/` | POST | Create habit |
| `/achievements/` | GET | View achievements |

## Troubleshooting

### Database
- By default the app uses SQLite (file `health_tracker.db`), so no database server is needed
- To use PostgreSQL instead, set `DATABASE_URL` in a `.env` file and install the driver
  (uncomment `psycopg2-binary` in `requirements.txt`)

### "Invalid token"
- Make sure you're using the token from login (not registration)
- Tokens expire after 60 minutes
- Re-login to get a new token

### "Port 8000 already in use"
- Change port: `uvicorn main:app --port 8001 --reload`
- Or kill existing process: `lsof -ti:8000 | xargs kill -9`

## Next Steps

1. Read the full README.md for comprehensive documentation
2. Explore all endpoints in Swagger UI
3. Check test examples in `tests/test_api.py`
4. Integrate with your frontend application

## Support

- API Docs: `http://localhost:8000/api/docs`
- See README.md for more details
- Check github issues for common problems

Happy tracking! 💪
