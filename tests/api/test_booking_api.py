import allure
import pytest
from jsonschema import validate

from api.clients import BookingApi
from api.schemas import BOOKING
from core import settings
from data import factories
from data.loader import load_cases

pytestmark = [pytest.mark.api, allure.feature("Booking API")]


@pytest.fixture
def booking(booking_api, room, guest):
    response = booking_api.create(factories.new_booking(room["roomid"], guest))
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.tc("TC24")
@pytest.mark.smoke
def test_created_booking_can_be_read_back(booking_api, room, guest, booking):
    response = booking_api.get(booking["bookingid"])

    assert response.status_code == 200
    saved = response.json()
    validate(saved, BOOKING)
    assert saved["roomid"] == room["roomid"]
    assert saved["lastname"] == guest["lastname"]
    assert saved["bookingdates"] == factories.stay()


@pytest.mark.tc("TC26")
def test_booked_room_is_not_available_for_same_dates(room_api, room, booking):
    booked = factories.stay()
    free = factories.stay(start_in_days=60)

    assert room["roomid"] not in room_api.ids(**booked)
    assert room["roomid"] in room_api.ids(**free)


@pytest.mark.tc("TC27")
def test_same_dates_cannot_be_booked_twice(booking_api, room, guest, booking):
    response = booking_api.create(factories.new_booking(room["roomid"], guest))

    assert response.status_code == 409


@pytest.mark.tc("TC28")
def test_deleted_booking_makes_room_available_again(booking_api, room_api, room, booking):
    assert booking_api.delete(booking["bookingid"]).status_code == 202
    assert room["roomid"] in room_api.ids(**factories.stay())


@pytest.mark.tc("TC31")
def test_checkout_before_checkin_is_rejected(booking_api, room, guest):
    dates = factories.stay()
    reversed_dates = {"checkin": dates["checkout"], "checkout": dates["checkin"]}

    response = booking_api.create(
        factories.new_booking(room["roomid"], guest, reversed_dates)
    )

    assert response.status_code == 409


@pytest.mark.parametrize("case", load_cases("invalid_guests.json"))
def test_invalid_guest_details_are_rejected(booking_api, room, guest, case):
    booking = factories.new_booking(room["roomid"], guest, **case["change"])

    assert booking_api.create(booking).status_code == case["status"]


@pytest.mark.tc("TC36")
def test_bookings_are_private(base_url, room):
    anonymous = BookingApi(base_url, settings.API_TIMEOUT)

    assert anonymous.list_for_room(room["roomid"]).status_code == 403
