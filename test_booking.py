import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()
API_BASE_URL = os.environ["API_BASE_URL"].rstrip("/")


def test_ping():
    odp = requests.get(f"{API_BASE_URL}/ping", timeout=5)
    assert odp.status_code == 201  # unusual but 201 is correct here


def test_get_booking_ids():
    odp = requests.get(f"{API_BASE_URL}/booking", timeout=5)
    assert odp.status_code == 200
    assert isinstance(odp.json(), list)


@pytest.fixture(scope="session")
def auth_token():
    response = requests.post(
        f"{API_BASE_URL}/auth",
        json={"username": "admin", "password": "password123"},
        timeout=5,
    )
    assert response.status_code == 200

    data = response.json()
    assert data.get("token"), f"No token in response {data}"
    return data["token"]


@pytest.fixture()
def booking(auth_token):
    new_entry = {
        "firstname": "John",
        "lastname": "Smith",
        "totalprice": 2385,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-12-30", "checkout": "2027-01-02"},
        "additionalneeds": "Parking",
    }

    response = requests.post(f"{API_BASE_URL}/booking", json=new_entry, timeout=5)
    assert response.status_code == 200
    response_id = response.json()["bookingid"]
    yield response.json()
    del_auth = {"Cookie": f"token={auth_token}"}
    clean_up = requests.delete(
        f"{API_BASE_URL}/booking/{response_id}", headers=del_auth, timeout=5
    )
    assert clean_up.status_code == 201


def test_get_returns_posted_data(booking):

    booking_id = booking["bookingid"]
    assert isinstance(booking_id, int)

    get_response = requests.get(f"{API_BASE_URL}/booking/{booking_id}", timeout=5)
    assert get_response.status_code == 200

    data = get_response.json()
    assert data == booking["booking"]


@pytest.mark.parametrize("booking_id", [-1, 0, "abc", 8721439043210985432879235897])
def test_invalid_ids(booking_id):
    get_response = requests.get(f"{API_BASE_URL}/booking/{booking_id}", timeout=5)
    assert get_response.status_code == 404
