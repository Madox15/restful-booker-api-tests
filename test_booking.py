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


# @pytest.fixture(scope="session")
def auth_token():
    token = requests.post(
        f"{API_BASE_URL}/auth", json={"username": "admin", "password": "password123"}
    )
    assert token.status_code == 200
    return token.json()["token"]


def test_new_entry_and_check_response():
    new_entry = {
        "firstname": "John",
        "lastname": "Smith",
        "totalprice": 2385,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-12-30", "checkout": "2027-01-02"},
        "additionalneeds": "Parking",
    }

    create_response = requests.post(
        f"{API_BASE_URL}/booking", json=new_entry, timeout=5
    )
    assert create_response.status_code == 200

    booking_id = create_response.json()["bookingid"]
    assert isinstance(booking_id, int)

    get_response = requests.get(f"{API_BASE_URL}/booking/{booking_id}", timeout=5)
    assert get_response.status_code == 200

    data = get_response.json()
    assert data == new_entry
