#!/usr/bin/env python3
"""Complete end-to-end test for the Service Booking system."""

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_full_flow():
    print("=" * 60)
    print("FULL END-TO-END TEST")
    print("=" * 60)

    # Step 1: Setup first admin user
    print("\n1. Setting up first admin user...")
    resp = requests.post(f"{BASE_URL}/auth/setup", json={
        "name": "Admin",
        "email": "admin@test.com",
        "password": "AdminPass123",
        "role": "ADMIN"
    })
    print(f"   Setup: {resp.status_code} - {resp.json().get('name', 'error')} ({resp.json().get('role')})")
    assert resp.status_code == 201, f"Setup failed: {resp.text}"

    # Step 2: Login as admin
    print("\n2. Admin login...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "email": "admin@test.com",
        "password": "AdminPass123"
    })
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    admin_token = resp.json()["access_token"]
    print(f"   Admin logged in successfully")

    # Step 3: Admin creates a service
    print("\n3. Admin creates service...")
    resp = requests.post(f"{BASE_URL}/services/", json={
        "name": "Haircut",
        "description": "Professional haircut service",
        "price": 25.00,
        "is_active": True
    }, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 201, f"Create service failed: {resp.text}"
    service = resp.json()
    print(f"   Created: {service['name']} - ${service['price']} (ID: {service['id'][:8]})")
    service_id = service["id"]

    # Step 4: Customer registration
    print("\n4. Customer registration...")
    resp = requests.post(f"{BASE_URL}/auth/register", json={
        "name": "John Customer",
        "email": "customer@test.com",
        "password": "CustomerPass123"
    })
    assert resp.status_code == 201, f"Registration failed: {resp.text}"
    print(f"   Registered: {resp.json()['name']} ({resp.json()['role']})")

    # Step 5: Customer login
    print("\n5. Customer login...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "email": "customer@test.com",
        "password": "CustomerPass123"
    })
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    cust_token = resp.json()["access_token"]
    print(f"   Customer logged in")

    # Step 6: Customer browses services
    print("\n6. Customer browses services...")
    resp = requests.get(f"{BASE_URL}/services/", headers={"Authorization": f"Bearer {cust_token}"})
    assert resp.status_code == 200, f"List services failed: {resp.text}"
    services = resp.json()["items"]
    print(f"   Found {len(services)} service(s): {services[0]['name']} - ${services[0]['price']}")

    # Step 7: Customer creates booking
    print("\n7. Customer creates booking...")
    resp = requests.post(f"{BASE_URL}/bookings/", json={
        "service_id": services[0]["id"],
        "booking_date": "2026-12-05T10:00:00Z",
        "details": "Please arrive early"
    }, headers={"Authorization": f"Bearer {cust_token}"})
    assert resp.status_code == 201, f"Create booking failed: {resp.text}"
    booking = resp.json()
    print(f"   Created booking: {booking['id'][:8]} - Status: {booking['status']} - Price: ${booking['total_price']}")

    # Step 8: Admin views all bookings
    print("\n8. Admin views all bookings...")
    resp = requests.get(f"{BASE_URL}/admin/bookings/", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200, f"List bookings failed: {resp.text}"
    bookings = resp.json()["items"]
    print(f"   Found {len(bookings)} booking(s)")

    # Step 9: Admin updates booking status to CONFIRMED
    print("\n9. Admin updates booking status to CONFIRMED...")
    resp = requests.put(f"{BASE_URL}/admin/bookings/{booking['id']}/status", json={
        "status": "CONFIRMED"
    }, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200, f"Update status failed: {resp.text}"
    print(f"   Updated booking status to: {resp.json()['status']}")

    # Step 10: Customer views updated booking
    print("\n10. Customer views booking details...")
    resp = requests.get(f"{BASE_URL}/bookings/{booking['id']}", headers={"Authorization": f"Bearer {cust_token}"})
    assert resp.status_code == 200, f"Get booking failed: {resp.text}"
    booking_details = resp.json()
    print(f"   Booking status: {booking_details['status']}")

    # Step 11: Customer cancels booking
    print("\n11. Customer cancels booking...")
    resp = requests.put(f"{BASE_URL}/bookings/{booking['id']}/cancel", headers={"Authorization": f"Bearer {cust_token}"})
    assert resp.status_code == 200, f"Cancel booking failed: {resp.text}"
    print(f"   Booking cancelled: {resp.json()['status']}")

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    test_full_flow()
