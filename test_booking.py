import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()
API_BASE_URL = os.environ["API_BASE_URL"]
API_LOGIN = os.environ["API_LOGIN"]
API_PASS = os.environ["API_PASS"]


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
        json={"username": API_LOGIN, "password": API_PASS},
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
    auth = {"Cookie": f"token={auth_token}"}
    yield response.json()
    clean_up = requests.delete(
        f"{API_BASE_URL}/booking/{response_id}", headers=auth, timeout=5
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


@pytest.mark.parametrize(
    "login, password",
    [
        pytest.param(API_LOGIN, "wrong_pass", id="valid_login_wrong_pass"),
        pytest.param("wrong_login", API_PASS, id="wrong_login_valid_pass"),
        pytest.param("wrong_login", "wrong_pass", id="both_wrong"),
        pytest.param("", API_PASS, id="empty_login_valid_pass"),
        pytest.param(API_LOGIN, "", id="valid_login_empty_pass"),
    ],
)
def test_invalid_login(login, password):
    response = requests.post(
        f"{API_BASE_URL}/auth",
        json={"username": login, "password": password},
        timeout=5,
    )
    assert response.status_code == 200

    data = response.json()
    assert data.get("reason") == "Bad credentials", f"Unexpected response: {data}"
    assert "token" not in data, f"Token leaked: {data}"


def test_put_booking(booking, auth_token):

    updated_entry = {
        "firstname": "Jane",
        "lastname": "Doe",
        "totalprice": 4234,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-12-15", "checkout": "2027-01-12"},
        "additionalneeds": "Breakfast",
    }

    booking_id = booking["bookingid"]
    assert isinstance(booking_id, int)

    auth = {"Cookie": f"token={auth_token}"}

    put_response = requests.put(
        f"{API_BASE_URL}/booking/{booking_id}",
        headers=auth,
        json=updated_entry,
        timeout=5,
    )

    assert put_response.status_code == 200
    get_booking = requests.get(f"{API_BASE_URL}/booking/{booking_id}", timeout=5)
    assert get_booking.status_code == 200
    assert get_booking.json() == updated_entry


def test_patch_booking(booking, auth_token):
    updated_entry = {"firstname": "Janina"}

    booking_id = booking["bookingid"]
    assert isinstance(booking_id, int)

    auth = {"Cookie": f"token={auth_token}"}
    patch_response = requests.patch(
        f"{API_BASE_URL}/booking/{booking_id}",
        headers=auth,
        json=updated_entry,
        timeout=5,
    )
    assert patch_response.status_code == 200

    get_booking = requests.get(f"{API_BASE_URL}/booking/{booking_id}", timeout=5)
    assert get_booking.status_code == 200
    get_data = get_booking.json()
    original_data = booking["booking"]

    assert get_data["firstname"] == updated_entry["firstname"]

    assert {key: value for key, value in get_data.items() if key != "firstname"} == {
        key: value for key, value in original_data.items() if key != "firstname"
    }
