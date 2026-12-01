# API Documentation

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Most endpoints require a JWT access token in the `Authorization: Bearer <token>` header.

## Endpoints

### Authentication

#### POST /auth/register
Register a new customer account.

**Request:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword123"
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "name": "John Doe",
  "email": "john@example.com",
  "role": "CUSTOMER",
  "is_active": true,
  "created_at": "...",
  "updated_at": "..."
}
```

#### POST /auth/login
Authenticate and receive a JWT access token.

**Request:**
```json
{
  "email": "john@example.com",
  "password": "securepassword123"
}
```

**Response (200):**
```json
{
  "access_token": "jwt-token",
  "token_type": "bearer"
}
```

#### GET /auth/profile
Get the current authenticated user's profile.

**Requires:** Authentication

**Response (200):** User object

### Services

#### GET /services/
List active services with pagination, search, and filtering.

**Query Parameters:**
- `page` (int, default 1)
- `page_size` (int, default 10, max 100)
- `active_only` (bool, default true)
- `search` (string, optional)

**Response (200):**
```json
{
  "items": [...],
  "total": 10,
  "page": 1,
  "page_size": 10,
  "pages": 1
}
```

#### GET /services/{service_id}
Get service details by ID.

**Response (200):** Service object

#### POST /services/ (Admin only)
Create a new service.

**Request:**
```json
{
  "name": "Haircut",
  "description": "Professional haircut service",
  "price": 25.00,
  "is_active": true
}
```

**Requires:** ADMIN role

#### PUT /services/{service_id} (Admin only)
Update a service.

**Requires:** ADMIN role

#### DELETE /services/{service_id} (Admin only)
Deactivate a service (soft delete).

**Requires:** ADMIN role

### Bookings

#### POST /bookings/
Create a new booking.

**Request:**
```json
{
  "service_id": "uuid",
  "booking_date": "2024-01-15T14:00:00Z",
  "details": "Please arrive early"
}
```

**Requires:** Authentication, CUSTOMER role

#### GET /bookings/
List bookings. Customers see their own; admins see all.

**Query Parameters:**
- `page`, `page_size`, `status`

**Requires:** Authentication

#### GET /bookings/{booking_id}
Get booking details.

**Requires:** Authentication (customers only see their own)

#### PUT /bookings/{booking_id}/cancel
Cancel an eligible booking (PENDING or CONFIRMED).

**Requires:** Authentication, CUSTOMER role, booking ownership

### Admin

#### GET /admin/bookings
List all bookings with optional status filter.

**Query Parameters:** `page`, `page_size`, `status`

**Requires:** ADMIN role

#### PUT /admin/bookings/{booking_id}/status
Update booking status with valid transitions.

**Allowed transitions:**
- PENDING → CONFIRMED, CANCELLED
- CONFIRMED → IN_PROGRESS, CANCELLED
- IN_PROGRESS → COMPLETED

**Requires:** ADMIN role

#### GET /admin/users
List all registered users.

**Requires:** ADMIN role

### Users

#### GET /users/me
Get current user profile.

#### PUT /users/me
Update current user profile.

#### GET /users/{user_id}
Get user by ID (self or admin).

#### PUT /users/{user_id} (Admin only)
Update user (admin only).

### Health

#### GET /health
Health check endpoint.

**Response (200):**
```json
{"status": "healthy"}
```

## Error Responses

All errors follow this format:
```json
{
  "detail": "Error message"
}
```

Common status codes:
- 400 - Bad Request (validation error, invalid transition)
- 401 - Unauthorized (missing/invalid token)
- 403 - Forbidden (insufficient permissions)
- 404 - Not Found
- 409 - Conflict (duplicate booking, constraint violation)
- 500 - Internal Server Error

## Interactive Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
