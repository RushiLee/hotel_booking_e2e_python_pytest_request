from pathlib import Path

import allure
import pytest
from playwright.sync_api import expect

from api.clients import AuthApi, BookingApi, MessageApi, RoomApi
from core import settings
from data import factories

expect.set_options(timeout=settings.UI_TIMEOUT_MS)


def pytest_addoption(parser):
    parser.addoption("--env", choices=settings.ENVIRONMENTS, help="where to run the tests")


def pytest_configure(config):
    # clear old results once, not from every parallel worker
    results = config.getoption("--alluredir")
    is_worker = hasattr(config, "workerinput")
    if results and not is_worker and not config.option.collectonly:
        for old_file in Path(results).glob("*.*"):
            old_file.unlink()


@pytest.fixture(autouse=True)
def tc_id_in_report(request):
    tc = request.node.get_closest_marker("tc")
    if tc:
        allure.dynamic.tag(tc.args[0])


@pytest.fixture(scope="session")
def base_url(request):
    # pytest-playwright picks this up too, so page.goto("/admin") works
    return settings.get_base_url(request.config.getoption("--env"))


@pytest.fixture(scope="session")
def auth_api(base_url):
    return AuthApi(base_url, settings.API_TIMEOUT)


@pytest.fixture(scope="session")
def admin_token(auth_api):
    token = auth_api.get_token(settings.ADMIN_USER, settings.ADMIN_PASSWORD)
    yield token
    auth_api.logout(token)


@pytest.fixture(scope="session")
def room_api(base_url, admin_token):
    return RoomApi(base_url, settings.API_TIMEOUT, admin_token)


@pytest.fixture(scope="session")
def booking_api(base_url, admin_token):
    return BookingApi(base_url, settings.API_TIMEOUT, admin_token)


@pytest.fixture(scope="session")
def message_api(base_url, admin_token):
    return MessageApi(base_url, settings.API_TIMEOUT, admin_token)


@pytest.fixture
def guest(message_api):
    guest = factories.new_guest()
    yield guest

    # every booking also sends a message to the admin, so clean those up
    full_name = f"{guest['firstname']} {guest['lastname']}"
    for message in message_api.find_by_sender(full_name):
        message_api.delete(message["id"])


@pytest.fixture
def room(room_api, booking_api):
    response = room_api.create(factories.new_room())
    response.raise_for_status()
    room = response.json()
    yield room

    bookings = booking_api.list_for_room(room["roomid"]).json()["bookings"]
    for booking in bookings:
        booking_api.delete(booking["bookingid"])
    room_api.delete(room["roomid"])


@pytest.fixture
def admin_page(context, page, base_url, admin_token):
    # use the API token as a cookie, no need to fill the login form every time
    context.add_cookies([{"name": "token", "value": admin_token, "url": base_url}])
    return page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    page = item.funcargs.get("page")
    if report.when == "call" and report.failed and page:
        screenshot = page.screenshot(full_page=True)
        allure.attach(screenshot, "failed page", allure.attachment_type.PNG)
