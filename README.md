# Finance Tracking System

A Python-powered finance tracking backend built with FastAPI, SQLAlchemy, and SQLite. Supports CRUD operations on financial records, analytics/summaries, role-based access control, and data export.

## Tech Stack

- **FastAPI** — Web framework with automatic OpenAPI documentation
- **SQLAlchemy** — ORM for database models and queries
- **SQLite** — Lightweight database (zero configuration)
- **JWT** — Token-based authentication via `python-jose`
- **Pydantic** — Request/response validation
- **pytest** — Test suite

## Setup

```bash
# Clone and enter the project
cd finance_system

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Seed demo data (3 users, 14 transactions)
python -m app.seed

# Start the server
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

Interactive API docs: `http://127.0.0.1:8000/docs`

## Demo Credentials

All demo users have the password `password123`:

| Username  | Role    | Permissions                          |
|-----------|---------|--------------------------------------|
| `admin`   | Admin   | Full access: CRUD, analytics, users  |
| `analyst` | Analyst | View, filter, detailed analytics, export |
| `viewer`  | Viewer  | View records and basic summary only  |

## API Endpoints

### Authentication

| Method | Endpoint             | Description          | Auth Required |
|--------|----------------------|----------------------|---------------|
| POST   | `/api/auth/register` | Create new account   | No            |
| POST   | `/api/auth/login`    | Get JWT token        | No            |
| GET    | `/api/auth/me`       | Current user profile | Yes           |

### Users (Admin only)

| Method | Endpoint                  | Description      |
|--------|---------------------------|------------------|
| GET    | `/api/users/`             | List all users   |
| PATCH  | `/api/users/{id}/role`    | Update user role |

### Transactions

| Method | Endpoint                      | Description              | Roles          |
|--------|-------------------------------|--------------------------|----------------|
| POST   | `/api/transactions/`          | Create record            | Admin          |
| GET    | `/api/transactions/`          | List (with filters)      | All            |
| GET    | `/api/transactions/{id}`      | Get single record        | All            |
| PUT    | `/api/transactions/{id}`      | Update record            | Admin          |
| DELETE | `/api/transactions/{id}`      | Delete record            | Admin          |
| GET    | `/api/transactions/export`    | Export CSV/JSON          | Analyst, Admin |

**Filters** (query params): `type`, `category`, `start_date`, `end_date`, `page`, `per_page`

### Analytics

| Method | Endpoint                    | Description             | Roles          |
|--------|-----------------------------|-------------------------|----------------|
| GET    | `/api/analytics/summary`    | Income, expenses, balance | All          |
| GET    | `/api/analytics/by-category`| Category breakdown      | Analyst, Admin |
| GET    | `/api/analytics/monthly`    | Monthly totals          | Analyst, Admin |
| GET    | `/api/analytics/recent`     | Last 10 transactions    | All            |

## Role Permissions

| Capability                    | Viewer | Analyst | Admin |
|-------------------------------|--------|---------|-------|
| View records & basic summary  | Yes    | Yes     | Yes   |
| Advanced filters & analytics  | No     | Yes     | Yes   |
| Export data (CSV/JSON)        | No     | Yes     | Yes   |
| Create/Update/Delete records  | No     | No      | Yes   |
| Manage users & roles          | No     | No      | Yes   |

## Running Tests

```bash
source venv/bin/activate
python -m pytest tests/ -v
```

22 tests covering authentication, CRUD operations, role enforcement, filtering, analytics, validation, and export.

## Project Structure

```
finance_system/
├── app/
│   ├── main.py           # FastAPI application entry point
│   ├── config.py          # Configuration (DB URL, JWT settings)
│   ├── database.py        # SQLAlchemy engine and session
│   ├── models.py          # ORM models (User, Transaction)
│   ├── schemas.py         # Pydantic validation schemas
│   ├── auth.py            # JWT + password hashing + role guards
│   ├── routers/
│   │   ├── users.py       # Auth and user management routes
│   │   ├── transactions.py # CRUD + filtering + export routes
│   │   └── analytics.py   # Summary and reporting routes
│   └── seed.py            # Database seeding script
├── tests/
│   ├── conftest.py        # Test fixtures (in-memory DB, client)
│   ├── test_auth.py       # Auth and user tests
│   ├── test_transactions.py # CRUD, filter, export tests
│   └── test_analytics.py  # Analytics endpoint tests
├── requirements.txt
└── README.md
```

## Assumptions

- **Single-tenant**: All users share the same set of financial records (suitable for a small team or household finance tracker).
- **SQLite**: Chosen for simplicity and portability. For production, swap to PostgreSQL by changing `DATABASE_URL`.
- **JWT expiry**: Tokens expire after 60 minutes. No refresh token flow — kept simple for assessment scope.
- **Viewer filter restriction**: Viewers can filter by transaction type but not by category or date range, to demonstrate tiered access within a single endpoint.

## Validation & Error Handling

- Pydantic enforces field types, required fields, and constraints (e.g., `amount > 0`, `username >= 3 chars`)
- Invalid requests return `422` with field-level error details
- Unauthorized access returns `401`, insufficient permissions returns `403`
- Missing resources return `404`
- All errors follow a consistent `{"detail": "message"}` format
