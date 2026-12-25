import allure
import pytest
from playwright.sync_api import expect

from data import factories
from pages.admin_page import AdminRoomsPage
from pages.reservation_page import ReservationPage

pytestmark = [pytest.mark.e2e, allure.feature("API to web")]

CLEANING_AND_SERVICE_FEE = 40  # 25 + 15


@pytest.mark.tc("TC23")
@pytest.mark.smoke
def test_new_room_page_shows_correct_total_price(page, room):
    nights = 3

    reservation = ReservationPage(page, room["roomid"], factories.stay(nights=nights)).open()

    expected_total = room["roomPrice"] * nights + CLEANING_AND_SERVICE_FEE
    expect(reservation.heading).to_have_text(f"{room['type']} Room")
    expect(page.get_by_text(room["description"])).to_be_visible()
    expect(reservation.total_price).to_have_text(f"£{expected_total}")


@pytest.mark.tc("TC19")
def test_new_room_is_listed_in_admin_panel(admin_page, room):
    row = AdminRoomsPage(admin_page).open().row(room["roomName"])

    expect(row).to_contain_text(room["type"])
    expect(row).to_contain_text(str(room["roomPrice"]))


@pytest.mark.tc("TC20")
def test_deleted_room_disappears_from_admin_panel(admin_page, room_api, room):
    rooms_page = AdminRoomsPage(admin_page).open()
    expect(rooms_page.row(room["roomName"])).to_be_visible()

    room_api.delete(room["roomid"])
    rooms_page.open()

    expect(rooms_page.room_rows.first).to_be_visible()
    expect(rooms_page.row(room["roomName"])).to_have_count(0)


@pytest.fixture
def refused_booking(page, booking_api, room, guest):
    # book by API first, then try the same dates on the website
    dates = factories.stay()
    created = booking_api.create(factories.new_booking(room["roomid"], guest, dates))
    created.raise_for_status()

    reservation = ReservationPage(page, room["roomid"], dates).open()
    with page.expect_response(
        lambda r: r.request.method == "POST" and "/booking" in r.url
    ) as booking_call:
        reservation.book(guest)
    return reservation, booking_call.value


@pytest.mark.tc("TC29")
def test_dates_booked_by_api_cannot_be_booked_on_web(refused_booking, booking_api, room):
    _, response = refused_booking

    assert response.status == 409
    bookings = booking_api.list_for_room(room["roomid"]).json()["bookings"]
    assert len(bookings) == 1


@pytest.mark.tc("TC30")
@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="BUG-2: page crashes when the dates are taken"
)
def test_guest_sees_error_when_dates_are_taken(refused_booking):
    reservation, _ = refused_booking

    expect(reservation.error).to_be_visible(timeout=5000)
