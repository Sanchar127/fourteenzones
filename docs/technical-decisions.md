# Technical Decisions

## Why PostgreSQL?

PostgreSQL was selected because:
- Native UUID support for primary keys
- ENUM types for role and status fields
- Numeric type for precise monetary values (no floating-point errors)
- TIMESTAMPTZ for timezone-aware timestamps
- Mature, production-grade relational database
- Excellent SQLAlchemy integration

## Why SQLAlchemy 2.x?

SQLAlchemy 2.x was selected because:
- Modern typed ORM syntax with `Mapped` and `mapped_column`
- `DeclarativeBase` for clean model definitions
- Strong type checking support
- Alembic integration for migrations
- Industry-standard Python ORM

## Why UUIDs as Primary Keys?

UUIDs were chosen over auto-incrementing integers because:
- Prevents ID enumeration attacks
- Safe for distributed systems (no central ID coordinator)
- Can be generated client-side without database round-trip
- Industry best practice for public-facing APIs

## Why Roles in Users Table?

Roles are stored in the `users.role` column rather than separate tables because:
- The application only has two roles (CUSTOMER, ADMIN)
- Simpler schema, fewer joins
- No need for complex RBAC at this scale
- Can be migrated to a separate table later if needed

## How Booking Ownership is Enforced

Booking ownership is enforced at multiple levels:
1. **Database**: Foreign key `bookings.user_id → users.id` ensures referential integrity
2. **API**: `get_current_user` extracts the authenticated user's ID from the JWT
3. **Endpoints**: Customer booking endpoints filter by `user_id == current_user.id`; admin endpoints bypass this filter
4. **Frontend**: UI only shows relevant actions based on user role (backend is the source of truth)

## How Concurrent Booking Conflicts are Handled

An exact service/date/time slot can have only one active booking per user. The application checks for existing active (PENDING/CONFIRMED/IN_PROGRESS) bookings for the same user/service/date combination before creating a new one. If a conflict exists, HTTP 409 Conflict is returned. Cancelled bookings do not block the slot.

## Why Price Snapshots are Stored

The `total_price` on a booking is a snapshot copied from the service price at booking time. This ensures:
- Historical booking prices never change when service prices are updated
- Accurate financial records
- Customers are charged the price they agreed to at booking time

## Caching

Redis is configured in Docker Compose for future caching of service listings. Cache invalidation would occur on service creation, update, or deactivation.
