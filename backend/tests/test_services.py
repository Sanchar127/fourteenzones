"""Service management API tests."""


class TestListServices:
    def test_list_active_services(self, client, test_service, inactive_service, customer_headers):
        """Only active services are listed by default."""
        response = client.get("/api/v1/services/", headers=customer_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Test Service"

    def test_list_includes_inactive(self, client, test_service, inactive_service, admin_headers):
        """Including inactive shows all services."""
        response = client.get("/api/v1/services/?active_only=false", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2

    def test_search_services(self, client, test_service, inactive_service, customer_headers):
        """Search filters services by name."""
        response = client.get("/api/v1/services/?search=Test Service", headers=customer_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_pagination(self, client, db_session, customer_headers):
        """Pagination limits the number of results."""
        from app.models.service import Service
        from uuid import uuid4

        for i in range(15):
            service = Service(
                id=uuid4(),
                name=f"Service {i}",
                price=10.00 + i,
                is_active=True,
            )
            db_session.add(service)
        db_session.commit()

        response = client.get("/api/v1/services/?page=1&page_size=5", headers=customer_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 5
        assert data["total"] == 15
        assert data["pages"] == 3


class TestGetService:
    def test_get_existing_service(self, client, test_service, customer_headers):
        """Get a single service by ID."""
        response = client.get(f"/api/v1/services/{test_service.id}", headers=customer_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Service"
        assert data["price"] == "99.99"

    def test_get_nonexistent_service(self, client, customer_headers):
        """Getting a nonexistent service returns 404."""
        response = client.get("/api/v1/services/00000000-0000-0000-0000-000000000000", headers=customer_headers)
        assert response.status_code == 404


class TestCreateService:
    def test_create_service_admin(self, client, admin_headers):
        """Admin can create a service."""
        response = client.post(
            "/api/v1/services/",
            json={
                "name": "New Service",
                "description": "A new service",
                "price": 149.99,
                "is_active": True,
            },
            headers=admin_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Service"
        assert data["price"] == "149.99"

    def test_create_service_customer_forbidden(self, client, customer_headers):
        """Customers cannot create services."""
        response = client.post(
            "/api/v1/services/",
            json={
                "name": "New Service",
                "price": 149.99,
            },
            headers=customer_headers,
        )
        assert response.status_code == 403

    def test_create_service_unauthenticated(self, client):
        """Unauthenticated requests cannot create services."""
        response = client.post(
            "/api/v1/services/",
            json={"name": "New Service", "price": 149.99},
        )
        assert response.status_code == 401


class TestUpdateService:
    def test_update_service_admin(self, client, admin_headers, test_service):
        """Admin can update a service."""
        response = client.put(
            f"/api/v1/services/{test_service.id}",
            json={"name": "Updated Service", "price": 199.99},
            headers=admin_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Service"
        assert data["price"] == "199.99"

    def test_update_service_customer_forbidden(self, client, customer_headers, test_service):
        """Customers cannot update services."""
        response = client.put(
            f"/api/v1/services/{test_service.id}",
            json={"name": "Updated Service"},
            headers=customer_headers,
        )
        assert response.status_code == 403


class TestDeactivateService:
    def test_deactivate_service_admin(self, client, admin_headers, test_service, customer_headers):
        """Admin can deactivate a service (soft delete)."""
        response = client.delete(
            f"/api/v1/services/{test_service.id}", headers=admin_headers
        )
        assert response.status_code == 204

        # Verify it's inactive but still exists
        response = client.get(f"/api/v1/services/{test_service.id}", headers=customer_headers)
        assert response.status_code == 200
        assert response.json()["is_active"] is False

    def test_deactivate_service_customer_forbidden(self, client, customer_headers, test_service):
        """Customers cannot deactivate services."""
        response = client.delete(
            f"/api/v1/services/{test_service.id}", headers=customer_headers
        )
        assert response.status_code == 403
