# Database Design

## Entities

### Users

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | User unique identifier |
| name | VARCHAR(255) | NOT NULL | User full name |
| email | VARCHAR(255) | UNIQUE, INDEX, NOT NULL | User email address |
| hashed_password | VARCHAR(255) | NOT NULL | Argon2-hashed password |
| role | ENUM(CUSTOMER, ADMIN) | NOT NULL, DEFAULT CUSTOMER | RBAC role |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | Account active status |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Last update timestamp |

### Services

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Service unique identifier |
| name | VARCHAR(255) | NOT NULL | Service name |
| description | TEXT | NULLABLE | Service description |
| price | NUMERIC(10,2) | NOT NULL, CHECK >= 0 | Service price |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | Whether bookable |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Last update timestamp |

### Bookings

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Booking unique identifier |
| user_id | UUID | FK → users.id, NOT NULL, ON DELETE RESTRICT | Customer who booked |
| service_id | UUID | FK → services.id, NOT NULL, ON DELETE RESTRICT | Service booked |
| booking_date | TIMESTAMPTZ | NOT NULL | Scheduled booking time |
| details | TEXT | NULLABLE | Customer requirements |
| total_price | NUMERIC(10,2) | NOT NULL, CHECK >= 0 | Price snapshot at booking |
| status | ENUM(PENDING, CONFIRMED, IN_PROGRESS, COMPLETED, CANCELLED) | NOT NULL, DEFAULT PENDING | Booking lifecycle status |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Last update timestamp |

## Indexes

- `ix_users_email` - UNIQUE on users.email
- `ix_bookings_user_id` - on bookings.user_id
- `ix_bookings_service_id` - on bookings.service_id
- `ix_bookings_status` - on bookings.status
- `ix_bookings_booking_date` - on bookings.booking_date

## Check Constraints

- `ck_service_price_non_negative` - services.price >= 0
- `ck_booking_total_price_non_negative` - bookings.total_price >= 0

## Foreign Keys

- `bookings.user_id → users.id` with ON DELETE RESTRICT
- `bookings.service_id → services.id` with ON DELETE RESTRICT

## Relationships

```
User 1 ──∞ Booking
Service 1 ──∞ Booking
Booking →1 User
Booking →1 Service
```

## RBAC Role Storage

Roles are stored directly in the `users.role` column as a database ENUM with values `CUSTOMER` and `ADMIN`. New users default to `CUSTOMER`. Public registration never assigns `ADMIN`. No separate roles/permissions tables are used.

## Booking Status Lifecycle

```
PENDING  → CONFIRMED → IN_PROGRESS → COMPLETED
   ↘                    ↘
    CANCELLED ←─────────┘
```

- PENDING → CONFIRMED or CANCELLED
- CONFIRMED → IN_PROGRESS or CANCELLED
- IN_PROGRESS → COMPLETED
- COMPLETED → (no further transitions)
- CANCELLED → (no further transitions)

## Concurrency Handling

An exact service/date/time slot can have only one active (PENDING/CONFIRMED/IN_PROGRESS) booking per user. Duplicate active bookings for the same slot are prevented at the application level with HTTP 409 Conflict. Cancelled bookings free up the slot.

## Price Snapshot

The `total_price` on a booking is copied from the service price at booking time. Later service price changes do not affect existing bookings.
