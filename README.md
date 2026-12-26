# Business Lead Automation System

An automation system that receives business leads through a webhook, validates and scores them, assigns a priority level, stores them in PostgreSQL, and returns appropriate API responses through a FastAPI backend.

The project demonstrates how **n8n, FastAPI, PostgreSQL, Docker, and REST APIs** can be integrated to automate a business lead management workflow.

---

## Overview

Businesses receive leads from different sources such as websites, forms, advertisements, and messaging platforms. Manually checking every lead and deciding which ones require immediate attention can be time-consuming.

This project automates the initial lead processing workflow.

The system:

- Receives lead data through an n8n webhook
- Validates the incoming information
- Calculates a lead score
- Assigns a priority level
- Sends the processed lead to a FastAPI backend
- Stores the lead in PostgreSQL
- Detects duplicate leads
- Handles validation and backend errors
- Returns appropriate HTTP status codes

---

## Architecture

```text
                    LEAD
                      │
                      ▼
              ┌─────────────┐
              │     n8n     │
              │   Webhook   │
              └──────┬──────┘
                     │
                     ▼
            Validate Lead Data
                     │
                     ▼
             Calculate Score
                     │
                     ▼
             Assign Priority
                     │
                     ▼
              ┌─────────────┐
              │   FastAPI   │
              │   Backend   │
              └──────┬──────┘
                     │
              ┌──────┴──────┐
              │             │
              ▼             ▼
        Validation     Duplicate Check
              │             │
              └──────┬──────┘
                     ▼
               PostgreSQL
                     │
                     ▼
               API Response
                     │
                     ▼
                    n8n
                     │
              ┌──────┴──────┐
              ▼             ▼
           Success         Error
              │             │
              ▼             ▼
        Return Result    Error Response
```

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API |
| PostgreSQL | Database |
| SQLAlchemy | Database ORM |
| Pydantic | Data validation |
| n8n | Workflow automation |
| Docker | Running n8n |
| REST API | Communication between services |
| Webhooks | Receiving lead data |
| Swagger/OpenAPI | API documentation |
| PowerShell | API testing |
| Git/GitHub | Version control |

---

## Project Structure

```text
business-lead-automation/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── routes.py
│   │
│   ├── .env
│   ├── .gitignore
│   └── requirements.txt
│
├── n8n/
│   ├── docker-compose.yml
│   └── lead-automation-workflow.json
│
├── screenshots/
│
├── README.md
└── .gitignore
```

> **Note:** `.env` contains sensitive configuration and should not be pushed to GitHub.

---

# How the System Works

## 1. Lead Submission

A lead is submitted to the n8n webhook.

Example:

```json
{
  "name": "Priya Sharma",
  "email": "priya@xyz.com",
  "company": "XYZ Technologies",
  "message": "We need an automation system for our sales team."
}
```

---

## 2. Webhook

n8n receives the incoming lead through a webhook.

The test webhook endpoint is:

```text
http://localhost:5678/webhook-test/new-lead
```

The webhook passes the lead information to the next processing steps.

---

## 3. Lead Validation

The workflow checks whether the required lead information is present and valid.

The validation process checks fields such as:

- Name
- Email
- Company
- Message

Invalid data is rejected before being sent to the backend.

---

## 4. Lead Scoring

The system calculates a deterministic lead score based on available information.

### Scoring Rules

| Condition | Score |
|---|---:|
| Company provided | +20 |
| Business email | +20 |
| Detailed requirement | +20 |
| Interested in service | +30 |
| Valid phone number | +10 |

### Priority

| Score | Priority |
|---:|---|
| 80–100 | High |
| 50–79 | Medium |
| 0–49 | Low |

Example:

```text
Company provided       +20
Business email         +20
Detailed requirement  +20
Interested in service  +30
--------------------------------
Total                  90
Priority               High
```

---

# FastAPI Backend

FastAPI provides the REST API responsible for storing and managing leads.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/leads` | Create a new lead |
| GET | `/leads` | Get all leads |
| GET | `/leads/{id}` | Get a specific lead |
| PUT | `/leads/{id}` | Update a lead |
| DELETE | `/leads/{id}` | Delete a lead |

Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

---

# Database

The project uses PostgreSQL for persistent lead storage.

## Lead Table

```text
leads
--------------------------------
id
name
email
company
message
score
priority
status
created_at
```

### Lead Status

```text
New
Contacted
Qualified
Converted
Lost
```

---

# Example Stored Lead

```json
{
  "id": 1,
  "name": "Priya Sharma",
  "email": "priya@xyz.com",
  "company": "XYZ Technologies",
  "message": "We need an automation system for our sales team.",
  "score": 90,
  "priority": "High",
  "status": "New"
}
```

The lead is successfully stored in PostgreSQL after passing through the automation workflow.

---

# n8n Workflow

The n8n workflow contains the following major stages:

```text
Webhook
   ↓
Validate Data
   ↓
Calculate Lead Score
   ↓
Set Priority
   ↓
FastAPI
   ↓
PostgreSQL
   ↓
Handle Response
```

n8n is used as the workflow orchestration layer while FastAPI handles the backend API and PostgreSQL handles persistent storage.

---

# Docker

n8n is run using Docker.

## Docker Compose

```yaml
services:
  n8n:
    image: docker.n8n.io/n8nio/n8n:latest
    container_name: business-lead-n8n
    ports:
      - "5678:5678"
    volumes:
      - n8n_data:/home/node/.n8n
    restart: unless-stopped

volumes:
  n8n_data:
```

Start n8n using:

```powershell
docker compose up -d
```

n8n will be available at:

```text
http://localhost:5678
```

---

# Docker Networking

Because n8n is running inside a Docker container while FastAPI is running on the Windows host, `127.0.0.1` cannot be used from inside the n8n container to access FastAPI.

The n8n HTTP Request node therefore uses:

```text
http://host.docker.internal:8000/leads
```

This allows the n8n container to communicate with the FastAPI application running on the host machine.

---

# Running the FastAPI Backend

Navigate to the backend directory:

```powershell
cd "C:\Users\admin\Desktop\business-lead-automation\backend"
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Start FastAPI:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will run at:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

---

# Testing

The system can be tested by sending a POST request to the n8n webhook.

Example PowerShell request:

```powershell
$body = @{
    name = "Priya Sharma"
    email = "priya@xyz.com"
    company = "XYZ Technologies"
    message = "We need an automation system for our sales team."
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://localhost:5678/webhook-test/new-lead" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

The n8n workflow must be running in test/listening mode when using the test webhook URL.

---

# Error Handling

The system handles different types of failures.

| Scenario | Response |
|---|---|
| Valid lead | `201 Created` |
| Duplicate email | `409 Conflict` |
| Invalid input | `400 Bad Request` |
| Invalid request/state | `422 Unprocessable Entity` |
| FastAPI unavailable | `503 Service Unavailable` |
| Database failure | `500 Internal Server Error` from FastAPI |
| n8n backend failure mapping | `502 Bad Gateway` |

The error handling ensures that different failure conditions can be identified and handled separately.

---

# Duplicate Lead Protection

The system prevents duplicate leads based on the configured duplicate-check logic.

If a lead already exists, the backend returns:

```text
409 Conflict
```

This prevents the same lead from being unnecessarily inserted multiple times.

---

# Environment Variables

Sensitive configuration is stored in `.env`.

Example:

```env
DATABASE_URL=your_database_connection_string
```

Do not commit the actual `.env` file to GitHub.

---

# .gitignore

The project uses `.gitignore` to prevent sensitive and unnecessary files from being committed.

```gitignore
.env
venv/
env/
__pycache__/
*.pyc
```

---

## Screenshots

### n8n Automation Workflow

![n8n Workflow](screenshots/01-n8n-workflow.png)

Complete n8n workflow showing webhook ingestion, lead validation, scoring, priority assignment, FastAPI integration, and response handling.

### FastAPI Swagger

![FastAPI Swagger](screenshots/02-fastapi-swagger.png)

FastAPI Swagger UI showing the available lead management API endpoints.

### PostgreSQL Lead Record

![PostgreSQL Lead](screenshots/03-postgresql-lead.png)

Example lead successfully processed through the automation workflow and stored in PostgreSQL, including its score, priority, status, and creation timestamp.

---

# Testing Results

The main workflow has been tested for:

- Valid high-priority lead
- Duplicate lead
- Low-score lead
- Invalid input
- Invalid state/request
- FastAPI unavailable
- PostgreSQL failure
- Successful database persistence

A successful test produced:

```text
HTTP Status: 201 Created

ID: 1
Name: Priya Sharma
Email: priya@xyz.com
Company: XYZ Technologies
Score: 90
Priority: High
Status: New
```

---

# Project Status

## Completed

- [x] n8n webhook
- [x] Lead validation
- [x] Lead scoring
- [x] Priority assignment
- [x] FastAPI backend
- [x] PostgreSQL integration
- [x] CRUD API
- [x] Duplicate lead protection
- [x] Error handling
- [x] Dockerized n8n
- [x] Docker-to-host networking
- [x] API testing
- [x] Workflow testing
- [x] Git/GitHub preparation

---

# Future Improvements

Possible future improvements include:

- AI-based lead qualification
- LLM-powered intent detection
- Automatic follow-up messages
- CRM integration
- Email notifications
- Customer relationship tracking
- Lead analytics dashboard
- Authentication and authorization
- Production cloud deployment
- Monitoring and logging

These features are intentionally outside the current version of the project.

---

# Learning Outcomes

This project provided practical experience with:

- REST API development
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Webhooks
- n8n workflow automation
- Docker
- Docker networking
- API integration
- Error handling
- Database persistence
- Git/GitHub
- Backend architecture

The project also demonstrates how different systems can be connected into a single automated business workflow.

---

# License

This project is intended for educational and portfolio purposes.