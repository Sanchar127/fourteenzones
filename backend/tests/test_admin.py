"""Admin API tests for booking status and user management."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.models.booking import Booking, BookingStatus


class TestAdminListBookings:
    def test_admin_list_all_bookings(
        self, client, admin_headers, test_customer, test_service, db_session
    ):
        """Admin can list all bookings."""
        from app.models.booking import Booking
        from uuid import uuid4

        booking = Booking(
            id=uuid4(),
            user_id=test_customer.id,
            service_id=test_service.id,
            booking_date=datetime.now(timezone.utc) + timedelta(days=1),
            total_price=test_service.price,
            status=BookingStatus.PENDING,
        )
        db_session.add(booking)
        db_session.commit()

        response = client.get("/api/v1/admin/bookings", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1

    def test_admin_filter_by_status(
        self, client, admin_headers, test_customer, test_service, db_session
    ):
        """Admin can filter bookings by status."""
        from app.models.booking import Booking
        from uuid import uuid4

        booking = Booking(
            id=uuid4(),
            user_id=test_customer.id,
            service_id=test_service.id,
            booking_date=datetime.now(timezone.utc) + timedelta(days=1),
            total_price=test_service.price,
            status=BookingStatus.COMPLETED,
        )
        db_session.add(booking)
        db_session.commit()

        response = client.get(
            "/api/v1/admin/bookings?status=COMPLETED", headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert all(b["status"] == "COMPLETED" for b in data["items"])

    def test_customer_cannot_access_admin_bookings(self, client, customer_headers):
        """Customers cannot access admin booking list."""
        response = client.get("/api/v1/admin/bookings", headers=customer_headers)
        assert response.status_code == 403


class TestAdminUpdateBookingStatus:
    def test_admin_confirm_pending(
        self, client, admin_headers, test_customer, test_service, db_session
    ):
        """Admin can confirm a PENDING booking."""
        from app.models.booking import Booking
        from uuid import uuid4

        booking = Booking(
            id=uuid4(),
            user_id=test_customer.id,
            service_id=test_service.id,
            booking_date=datetime.now(timezone.utc) + timedelta(days=1),
            total_price=test_service.price,
            status=BookingStatus.PENDING,
        )
        db_session.add(booking)
        db_session.commit()

        response = client.put(
            f"/api/v1/admin/bookings/{booking.id}/status",
            json={"status": "CONFIRMED"},
            headers=admin_headers,
        )
        assert response.status_code == 200
        assert response.json()["status"] == "CONFIRMED"

    def test_admin_invalid_transition(
        self, client, admin_headers, test_customer, test_service, db_session
    ):
        """Admin cannot make invalid status transitions."""
        from app.models.booking import Booking
        from uuid import uuid4

        booking = Booking(
            id=uuid4(),
            user_id=test_customer.id,
            service_id=test_service.id,
            booking_date=datetime.now(timezone.utc) + timedelta(days=1),
            total_price=test_service.price,
            status=BookingStatus.COMPLETED,
        )
        db_session.add(booking)
        db_session.commit()

        response = client.put(
            f"/api/v1/admin/bookings/{booking.id}/status",
            json={"status": "PENDING"},
            headers=admin_headers,
        )
        assert response.status_code == 400
        assert "Invalid status transition" in response.json()["detail"]

    def test_customer_cannot_update_status(self, client, customer_headers, test_customer, test_service, db_session):
        """Customers cannot update booking status via admin endpoint."""
        from app.models.booking import Booking
        from uuid import uuid4

        booking = Booking(
            id=uuid4(),
            user_id=test_customer.id,
            service_id=test_service.id,
            booking_date=datetime.now(timezone.utc) + timedelta(days=1),
            total_price=test_service.price,
            status=BookingStatus.PENDING,
        )
        db_session.add(booking)
        db_session.commit()

        response = client.put(
            f"/api/v1/admin/bookings/{booking.id}/status",
            json={"status": "CONFIRMED"},
            headers=customer_headers,
        )
        assert response.status_code == 403


class TestAdminListUsers:
    def test_admin_list_users(self, client, admin_headers, test_customer, test_admin):
        """Admin can list users."""
        response = client.get("/api/v1/admin/users", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 2

    def test_customer_cannot_list_users(self, client, customer_headers):
        """Customers cannot list users."""
        response = client.get("/api/v1/admin/users", headers=customer_headers)
        assert response.status_code == 403
