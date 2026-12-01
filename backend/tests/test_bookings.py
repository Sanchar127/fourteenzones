"""Booking management API tests."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.models.booking import BookingStatus


class TestCreateBooking:
    def test_create_booking_success(
        self, client, customer_headers, test_customer, test_service
    ):
        """Customer can create a booking for an active service."""
        future = datetime.now(timezone.utc) + timedelta(days=1)
        response = client.post(
            "/api/v1/bookings/",
            json={
                "service_id": str(test_service.id),
                "booking_date": future.isoformat(),
                "details": "Please arrive early",
            },
            headers=customer_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["service_id"] == str(test_service.id)
        assert data["user_id"] == str(test_customer.id)
        assert data["total_price"] == "99.99"
        assert data["status"] == "PENDING"
        assert data["details"] == "Please arrive early"

    def test_create_booking_inactive_service(
        self, client, customer_headers, test_customer, inactive_service
    ):
        """Cannot book an inactive service."""
        future = datetime.now(timezone.utc) + timedelta(days=1)
        response = client.post(
            "/api/v1/bookings/",
            json={
                "service_id": str(inactive_service.id),
                "booking_date": future.isoformat(),
            },
            headers=customer_headers,
        )
        assert response.status_code == 400
        assert "not active" in response.json()["detail"]

    def test_create_booking_unauthenticated(self, client, test_service):
        """Unauthenticated users cannot create bookings."""
        future = datetime.now(timezone.utc) + timedelta(days=1)
        response = client.post(
            "/api/v1/bookings/",
            json={
                "service_id": str(test_service.id),
                "booking_date": future.isoformat(),
            },
        )
        assert response.status_code == 401

    def test_create_booking_price_snapshot(
        self, client, customer_headers, test_customer, test_service, db_session
    ):
        """Booking price is a snapshot - service price changes don't affect it."""
        from app.models.service import Service
        from decimal import Decimal

        future = datetime.now(timezone.utc) + timedelta(days=1)
        response = client.post(
            "/api/v1/bookings/",
            json={
                "service_id": str(test_service.id),
                "booking_date": future.isoformat(),
            },
            headers=customer_headers,
        )
        assert response.status_code == 201
        booking_price = response.json()["total_price"]
        assert booking_price == "99.99"

        # Change service price
        service = db_session.query(Service).filter(Service.id == test_service.id).first()
        service.price = Decimal("199.99")
        db_session.commit()

        # Existing booking price stays the same
        response = client.get(
            f"/api/v1/bookings/{response.json()['id']}", headers=customer_headers
        )
        assert response.json()["total_price"] == "99.99"


class TestListBookings:
    def test_customer_sees_own_bookings(
        self, client, customer_headers, test_customer, test_service, db_session
    ):
        """Customers only see their own bookings."""
        from app.models.booking import Booking
        from uuid import uuid4

        # Create a booking for the customer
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

        response = client.get("/api/v1/bookings/", headers=customer_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_admin_sees_all_bookings(
        self, client, admin_headers, test_customer, test_service, db_session
    ):
        """Admins see all bookings."""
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

        response = client.get("/api/v1/bookings/", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1


class TestGetBooking:
    def test_get_own_booking(
        self, client, customer_headers, test_customer, test_service, db_session
    ):
        """Customer can view their own booking."""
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

        response = client.get(
            f"/api/v1/bookings/{booking.id}", headers=customer_headers
        )
        assert response.status_code == 200
        assert response.json()["id"] == str(booking.id)

    def test_customer_cannot_view_others_booking(
        self, client, customer_headers, test_service, db_session
    ):
        """Customer cannot view another customer's booking."""
        from app.models.booking import Booking
        from app.models.user import User, UserRole
        from uuid import uuid4

        other_user = User(
            id=uuid4(),
            name="Other",
            email="other@test.com",
            hashed_password="x",
            role=UserRole.CUSTOMER,
            is_active=True,
        )
        booking = Booking(
            id=uuid4(),
            user_id=other_user.id,
            service_id=test_service.id,
            booking_date=datetime.now(timezone.utc) + timedelta(days=1),
            total_price=test_service.price,
            status=BookingStatus.PENDING,
        )
        db_session.add(other_user)
        db_session.add(booking)
        db_session.commit()

        response = client.get(
            f"/api/v1/bookings/{booking.id}", headers=customer_headers
        )
        assert response.status_code == 403


class TestCancelBooking:
    def test_cancel_pending_booking(
        self, client, customer_headers, test_customer, test_service, db_session
    ):
        """Customer can cancel a PENDING booking."""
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
            f"/api/v1/bookings/{booking.id}/cancel", headers=customer_headers
        )
        assert response.status_code == 200
        assert response.json()["status"] == "CANCELLED"

    def test_cancel_confirmed_booking(
        self, client, customer_headers, test_customer, test_service, db_session
    ):
        """Customer can cancel a CONFIRMED booking."""
        from app.models.booking import Booking
        from uuid import uuid4

        booking = Booking(
            id=uuid4(),
            user_id=test_customer.id,
            service_id=test_service.id,
            booking_date=datetime.now(timezone.utc) + timedelta(days=1),
            total_price=test_service.price,
            status=BookingStatus.CONFIRMED,
        )
        db_session.add(booking)
        db_session.commit()

        response = client.put(
            f"/api/v1/bookings/{booking.id}/cancel", headers=customer_headers
        )
        assert response.status_code == 200
        assert response.json()["status"] == "CANCELLED"

    def test_cannot_cancel_completed_booking(
        self, client, customer_headers, test_customer, test_service, db_session
    ):
        """Customer cannot cancel a COMPLETED booking."""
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
            f"/api/v1/bookings/{booking.id}/cancel", headers=customer_headers
        )
        assert response.status_code == 400


class TestDuplicateBooking:
    def test_duplicate_active_booking_conflict(
        self, client, customer_headers, test_customer, test_service, db_session
    ):
        """Creating a duplicate active booking for same slot returns 409."""
        from app.models.booking import Booking
        from uuid import uuid4

        booking_date = datetime.now(timezone.utc) + timedelta(days=1)
        existing = Booking(
            id=uuid4(),
            user_id=test_customer.id,
            service_id=test_service.id,
            booking_date=booking_date,
            total_price=test_service.price,
            status=BookingStatus.CONFIRMED,
        )
        db_session.add(existing)
        db_session.commit()

        response = client.post(
            "/api/v1/bookings/",
            json={
                "service_id": str(test_service.id),
                "booking_date": booking_date.isoformat(),
            },
            headers=customer_headers,
        )
        assert response.status_code == 409

    def test_duplicate_booking_different_user_conflict(
        self, client, customer_headers, test_customer, test_service, db_session
    ):
        """Different user cannot book the same active slot (global slot lock)."""
        from app.models.booking import Booking
        from app.models.user import User, UserRole
        from uuid import uuid4

        booking_date = datetime.now(timezone.utc) + timedelta(days=2)
        # Another user already has an active booking for this slot
        other_user = User(
            id=uuid4(),
            name="Other User",
            email=f"other{uuid4()}@test.com",
            hashed_password="x",
            role=UserRole.CUSTOMER,
            is_active=True,
        )
        existing = Booking(
            id=uuid4(),
            user_id=other_user.id,
            service_id=test_service.id,
            booking_date=booking_date,
            total_price=test_service.price,
            status=BookingStatus.CONFIRMED,
        )
        db_session.add(other_user)
        db_session.add(existing)
        db_session.commit()

        response = client.post(
            "/api/v1/bookings/",
            json={
                "service_id": str(test_service.id),
                "booking_date": booking_date.isoformat(),
            },
            headers=customer_headers,
        )
        assert response.status_code == 409
