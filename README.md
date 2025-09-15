# Schedule App

A minimal full-stack schedule / event management example:
- Backend: Flask + SQLAlchemy + SQLite
- Frontend: Vanilla HTML/CSS/JavaScript (Fetch API)
- Database: SQLite (file `schedule.db`)

## Features
- Create / Read / Update / Delete events (CRUD)
- Keyword fuzzy search (title & description)
- Time range filtering (extensible)
- Event color & location fields
- Consistent JSON error responses

## Data Model (table: events)
| Field | Type | Description |
|-------|------|-------------|
| id | Integer PK | Auto increment primary key |
| title | String(120) | Title, required |
| description | Text | Description, optional |
| start_time | DateTime | Start time (ISO8601) |
| end_time | DateTime | End time (must be later than start_time) |
| location | String(120) | Location, optional |
| color | String(20) | UI color (e.g. #2196f3) |
| created_at | DateTime | Created timestamp |
| updated_at | DateTime | Updated timestamp |

## API
Base URL: `http://localhost:5000/api`

### Health Check
GET /api/health → {"status":"ok"}

### List Events
GET /api/events
Query params:
- `q` (optional) keyword fuzzy matches title/description
- `start` (optional) ISO8601, include events whose end_time >= start
- `end` (optional) ISO8601, include events whose start_time <= end

Response: `[ {...event}, ... ]`

### Get Single Event
GET /api/events/{id}

### Create Event
POST /api/events
Body (JSON):
```
{
  "title": "Meeting",
  "description": "Project discussion",
  "start_time": "2025-09-15T09:00:00",
  "end_time": "2025-09-15T10:00:00",
  "location": "Room A",
  "color": "#ff9800"
}
```
Returns: 201 + created event JSON

### Update Event
PATCH /api/events/{id}
Body: partial or full fields similar to create

### Delete Event
DELETE /api/events/{id}
Returns: 204 No Content

### Error Format
```
{
  "error": "bad_request",
  "message": "title cannot be empty"
}
```

## Quick Start
### 1. Create & Activate Virtual Environment (Windows PowerShell)
```
python -m venv venv
./venv/Scripts/Activate.ps1
```

### 2. Install Dependencies
```
pip install -r backend/requirements.txt
```

### 3. Run Backend
```
python backend/app.py
```
Default listen: `http://localhost:5000`

### 4. Open Frontend
Open `frontend/index.html` directly in browser (double click or drag). If browser blocks due to CORS/file restrictions, start a lightweight static server:
```
python -m http.server 8000 -d frontend
```
Then visit: http://localhost:8000

## Project Structure
```
backend/
  app.py
  requirements.txt
frontend/
  index.html
  app.js
  styles.css
schedule.db (generated after first run)
```

## Extension Ideas
- User accounts / authentication (JWT / Session)
- Recurring events (RRULE) & reminders
- Pagination & sorting parameters
- Integrate a calendar UI library (e.g. FullCalendar)
- More unit tests + CI workflow
- Alembic migrations (currently simple create_all)
- Dockerized deployment (multi-stage build)

## Simple Test Script (PowerShell)
```
$payload = @{ title='Test'; start_time=(Get-Date).ToString('s'); end_time=(Get-Date).AddHours(1).ToString('s') } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5000/api/events -Method Post -ContentType 'application/json' -Body $payload
```

## License
MIT (add a LICENSE file if needed)
