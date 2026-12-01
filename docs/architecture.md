# Architecture

## Backend Architecture

The backend uses a clean, modular monolithic architecture with clear separation of concerns:

```
app/
├── main.py           # FastAPI application factory, CORS, exception handlers
├── core/
│   ├── config.py     # Pydantic Settings (environment configuration)
│   ├── security.py   # Password hashing (Argon2), JWT creation/validation
│   ├── dependencies.py  # DB session, get_current_user, role-based deps
│   └── logging.py    # Application logging configuration
├── db/
│   ├── base.py       # SQLAlchemy DeclarativeBase with timestamps
│   └── database.py   # PostgreSQL engine, session factory
├── models/           # SQLAlchemy 2.x typed ORM models
├── schemas/          # Pydantic v2 request/response validation
├── api/
│   ├── router.py     # Route aggregation
│   └── v1/           # API version 1 endpoints
│       ├── auth.py       # Register, login, profile
│       ├── services.py   # Service CRUD (public + admin)
│       ├── bookings.py   # Booking CRUD (customer)
│       ├── admin.py      # Admin booking status, user listing
│       └── users.py      # User profile management
└── services/         # Business logic layer
    └── auth_service.py   # Registration, authentication
```

### Layers

1. **Models** - SQLAlchemy ORM models defining database tables and relationships
2. **Schemas** - Pydantic v2 models for request validation and response serialization
3. **API** - FastAPI route handlers, HTTP status codes, dependency injection
4. **Services** - Business logic (auth service)
5. **Core** - Cross-cutting concerns (config, security, logging, dependencies)

### Authentication Flow

1. Client sends credentials to `POST /api/v1/auth/login`
2. Server verifies password using Argon2
3. Server creates JWT access token with user UUID as subject
4. Client stores token in cookie and sends it in `Authorization: Bearer` header
5. Server validates JWT on each request via `get_current_user` dependency
6. Role-based authorization checked via `require_admin` / `require_customer`

### Booking Creation Flow

1. Customer selects a service and booking date
2. Frontend sends `POST /api/v1/bookings/` with service_id and booking_date
3. Backend verifies service exists and is active
4. Backend checks for duplicate active bookings for the same slot (409 Conflict)
5. Backend creates booking with `total_price` snapped from service price
6. Backend sets status to PENDING

### Booking Status Transition Handling

Status transitions are validated on the server side:
- PENDING → CONFIRMED, CANCELLED
- CONFIRMED → IN_PROGRESS, CANCELLED
- IN_PROGRESS → COMPLETED
- COMPLETED → (terminal)
- CANCELLED → (terminal)

Invalid transitions return HTTP 400.

## Frontend Architecture

Next.js 14 App Router with:

- **AuthContext** - JWT token management, login/register/logout
- **API Client** - Axios instance with automatic token attachment and 401 handling
- **Components** - Reusable UI components (Navbar, ServiceCard, BookingCard, StatusBadge, Feedback)
- **Pages** - Server and client components for customer and admin workflows

### State Management

Authentication state (user, token, authentication status) is managed via React Context and persisted in browser cookies.

## Infrastructure

- **PostgreSQL** - Primary database
- **Redis** - Available for caching (configured but not yet used in code)
- **Docker Compose** - Orchestrates all services with health checks
