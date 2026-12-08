# restful-booker-api-tests

Playing around with API testing in Python (`requests` + `pytest`) against [Restful-Booker](https://restful-booker.herokuapp.com/apidoc/index.html), a public practice API.

Work in progress.

## Stack

- Python 3
- `requests` for HTTP calls
- `pytest` for tests

## Setup

```bash
git clone <repo-url>
cd restful-booker-api-tests
python -m venv .venv
.venv\Scripts\activate
pip install requests pytest
```

## Running

Exploratory script (health check, list bookings, create and verify a booking):

```bash
python main.py
```

Tests:

```bash
pytest
```

## How the tests work

The API is shared and resets every few minutes, so IDs and data keep changing. Because of that each test creates its own booking, reads it back and compares it with what was sent.

## Done / next

- [x] ping, list bookings, create a booking and check it
- [x] auth token
- [x] Fixtures and clean up
- [ ] PUT and PATCH
- [x] negative cases (no token, bad ID, bad payload)
- [ ] GitHub Actions

## Things I noticed

- `GET /ping` returns `201` instead of `200`
