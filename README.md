# Service Booking & Order Management System

A complete full-stack Service Booking & Order Management System built for the Fourteen Zones Technology PL Full-Stack Developer Technical Assessment.

## Technology Stack

### Backend
- Python 3.11+
- FastAPI
- SQLAlchemy 2.x (modern typed ORM with Mapped/mapped_column)
- PostgreSQL
- psycopg v3
- Alembic (database migrations)
- Pydantic v2
- JWT authentication (python-jose)
- Argon2 password hashing (passlib)
- Pytest (testing)

### Frontend
- Next.js 14 (App Router)
- React
- TypeScript
- Tailwind CSS
- Axios (API client)

### Infrastructure
- Docker & Docker Compose
- PostgreSQL
- Redis

## Features

### Customer
- Register and log in
- Browse available services with search and pagination
- View service details
- Create bookings
- View personal booking history
- Cancel eligible bookings (PENDING/CONFIRMED only)

### Admin
- Log in
- Create, update, deactivate services
- View all customer bookings
- Filter bookings by status
- Update booking statuses (with valid transitions)
- List registered users

## Architecture

The backend follows a clean, modular monolithic architecture:

```
backend/
  app/
    main.py           # FastAPI application factory
    core/             # Config, security, dependencies, logging
    db/               # SQLAlchemy base, database connection
    models/           # SQLAlchemy models (User, Service, Booking)
    schemas/          # Pydantic v2 request/response schemas
    api/              # API route handlers (v1)
    services/         # Business logic layer
  alembic/            # Database migrations
  tests/              # Pytest test suite
```

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 22+
- PostgreSQL
- Docker & Docker Compose (recommended)

### Using Docker Compose (Recommended)

```bash
# Copy environment variables
cp .env.example .env
# Edit .env with your settings

# Start all services
docker compose up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

### Backend (Manual)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your DATABASE_URL and SECRET_KEY

# Run migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

### Frontend (Manual)

```bash
cd frontend
npm install
cp .env.example .env.local  # if needed
npm run dev
# Frontend: http://localhost:3000
```

## Testing

```bash
cd backend
source .venv/bin/activate
pytest tests/ -v
```

## API Documentation

Interactive API documentation is available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Database Schema

Three core entities: Users, Services, Bookings.

See `docs/database-design.md` for detailed schema information.

## Demo Credentials

Create an admin account manually via the database or API. Customer accounts can be created through the registration page.

## License

MIT
