# Hotel Booking E2E Automation

Automation tests for the [Restful Booker Platform](https://github.com/mwinteringham/restful-booker-platform),
a demo hotel booking site. I test the website and the backend APIs of the same application,
so I can do something on one side and check it on the other.

For example:

- book a room on the website, then check the booking in the API
- create a room by API, then check the price on the website

**Tools:** Python, pytest, Playwright, requests, Allure

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Running the tests

```bash
pytest                      # everything
pytest -m smoke             # quick check, 6 main tests
pytest -m api               # only API
pytest -m web               # only website
pytest -m e2e --headed      # end to end, with the browser open
pytest -n 4                 # 4 tests in parallel

allure serve allure-results
```

By default the tests run on https://automationintesting.online.
Use `pytest --env local` if the app is running on your machine (port 3003).
For any other URL, copy `.env.example` to `.env` and change `BASE_URL`.

## Folders

```
api/              API clients and response schemas
pages/            page objects
data/             test data, with validation cases in data/cases/*.json
core/             settings
tests/            api, web and e2e tests
testdeliverable/  test plan, test cases, RTM
```

## Adding a validation test

No code needed. Add a line in the JSON file, for example in `data/cases/invalid_rooms.json`:

```json
{"id": "TC45", "title": "negative price", "change": {"roomPrice": -5}, "status": 400}
```

Only validation cases are in JSON. Booking flows stay in Python because every flow has different steps.

## A few things worth knowing

- Every test has the test case ID from `Test_Cases.xlsx`, so a failure can be traced easily.

- Each test creates its own room and guest and deletes them at the end, so tests can run in any order.
- API retry is only for GET. If a POST is retried, the same booking can be created twice.
- Admin tests log in by API and reuse the token. Only the login tests use the login form.
- No XPath and no `time.sleep()`.

## Bugs I found

**BUG-1: Missing room returns 500.**
`GET /api/room/999999` should return 404.

**BUG-2: Booking page crashes when the dates are not available.**
The API returns 409, which is correct, but the website shows "This page couldn't load"
instead of an error message.

Both have a test marked as `xfail`. When the bug gets fixed the test will fail,
and then the marker can be removed.

## Known limitation

The demo site is public and its data gets reset, so sometimes a run can fail because of that.
Run it again, or start the application locally.
