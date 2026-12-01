"""Lightweight SQLAlchemy metadata validation (no live DB required)."""

from sqlalchemy import inspect

from app.db.base import Base
from app.db.database import metadata
from app.models import Booking, BookingStatus, Service, User, UserRole


def check_imports():
    print("== Imports ==")
    assert User is not None
    assert Service is not None
    assert Booking is not None
    assert UserRole.CUSTOMER == "CUSTOMER"
    assert UserRole.ADMIN == "ADMIN"
    assert BookingStatus.PENDING == "PENDING"
    assert BookingStatus.CONFIRMED == "CONFIRMED"
    assert BookingStatus.IN_PROGRESS == "IN_PROGRESS"
    assert BookingStatus.COMPLETED == "COMPLETED"
    assert BookingStatus.CANCELLED == "CANCELLED"
    print("  OK: all models and enums imported successfully")


def check_metadata():
    print("== Metadata ==")
    expected_tables = {"users", "services", "bookings"}
    actual_tables = set(metadata.tables.keys())
    assert expected_tables.issubset(actual_tables), actual_tables
    print(f"  OK: tables registered -> {sorted(actual_tables)}")


def check_columns_and_types():
    print("== Columns & Types ==")

    # Reflect table metadata without connecting to a live DB.
    for table_name in ["users", "services", "bookings"]:
        table = metadata.tables[table_name]
        cols = {c.name: c for c in table.columns}
        print(f"  {table_name}: {list(cols.keys())}")

    # User checks
    users = metadata.tables["users"]
    assert users.c.email.unique is True
    assert users.c.email.index is True
    assert users.c.role.nullable is False
    assert users.c.role.default is not None
    assert users.c.is_active.default is not None
    assert users.c.is_active.nullable is False

    # Service checks
    services = metadata.tables["services"]
    assert services.c.price.nullable is False
    assert services.c.is_active.nullable is False

    # Booking checks
    bookings = metadata.tables["bookings"]
    assert bookings.c.user_id.nullable is False
    assert bookings.c.service_id.nullable is False
    assert bookings.c.total_price.nullable is False
    assert bookings.c.status.nullable is False
    assert bookings.c.booking_date.nullable is False

    print("  OK: column nullability/defaults correct")


def check_relationships():
    print("== Relationships ==")

    mapper_user = inspect(User)
    mapper_service = inspect(Service)
    mapper_booking = inspect(Booking)

    rel_names_user = {r.key for r in mapper_user.relationships}
    rel_names_service = {r.key for r in mapper_service.relationships}
    rel_names_booking = {r.key for r in mapper_booking.relationships}

    assert "bookings" in rel_names_user, rel_names_user
    assert "bookings" in rel_names_service, rel_names_service
    assert "user" in rel_names_booking, rel_names_booking
    assert "service" in rel_names_booking, rel_names_booking

    # Verify back_populates pairing
    user_bookings_rel = mapper_user.relationships["bookings"]
    booking_user_rel = mapper_booking.relationships["user"]
    assert user_bookings_rel.back_populates == "user"
    assert booking_user_rel.back_populates == "bookings"

    service_bookings_rel = mapper_service.relationships["bookings"]
    booking_service_rel = mapper_booking.relationships["service"]
    assert service_bookings_rel.back_populates == "service"
    assert booking_service_rel.back_populates == "bookings"

    print("  OK: back_populates relationships correctly paired")


def check_foreign_keys():
    print("== Foreign Keys ==")
    bookings = metadata.tables["bookings"]
    fks = bookings.foreign_keys
    fk_targets = {fk.column.table.name for fk in fks}
    assert "users" in fk_targets, fk_targets
    assert "services" in fk_targets, fk_targets

    # Check ondelete behavior
    for fk in fks:
        if fk.column.table.name == "users":
            assert fk.ondelete == "RESTRICT", fk.ondelete
        if fk.column.table.name == "services":
            assert fk.ondelete == "RESTRICT", fk.ondelete

    print("  OK: booking.user_id -> users.id (RESTRICT)")
    print("  OK: booking.service_id -> services.id (RESTRICT)")


def check_indexes_and_constraints():
    print("== Indexes & Constraints ==")

    users = metadata.tables["users"]
    bookings = metadata.tables["bookings"]

    # users.email unique index
    email_indexes = [ix for ix in users.indexes if "email" in ix.columns]
    assert len(email_indexes) >= 1, email_indexes
    assert email_indexes[0].unique is True

    # booking indexes
    booking_index_cols = {tuple(ix.columns.keys()) for ix in bookings.indexes}
    expected = {
        ("user_id",),
        ("service_id",),
        ("status",),
        ("booking_date",),
    }
    missing = expected - booking_index_cols
    assert not missing, f"missing indexes: {missing}"

    # check constraints
    booking_checks = {c.name for c in bookings.constraints}
    assert "ck_booking_total_price_non_negative" in booking_checks, booking_checks

    service_constraints = metadata.tables["services"].constraints
    service_check_names = {c.name for c in service_constraints}
    assert "ck_service_price_non_negative" in service_check_names, service_check_names

    print("  OK: users.email unique index")
    print("  OK: bookings indexes on user_id, service_id, status, booking_date")
    print("  OK: check constraint ck_service_price_non_negative")
    print("  OK: check constraint ck_booking_total_price_non_negative")


def main():
    check_imports()
    check_metadata()
    check_columns_and_types()
    check_relationships()
    check_foreign_keys()
    check_indexes_and_constraints()
    print("\nALL VALIDATION CHECKS PASSED (metadata only; no live PostgreSQL required)")


if __name__ == "__main__":
    main()
