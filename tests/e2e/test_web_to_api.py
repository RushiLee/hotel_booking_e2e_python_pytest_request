import allure
import pytest
from playwright.sync_api import expect

from data import factories
from pages.admin_page import AdminRoomsPage
from pages.home_page import HomePage
from pages.reservation_page import ReservationPage

pytestmark = [pytest.mark.e2e, allure.feature("Web to API")]


@pytest.mark.tc("TC37")
@pytest.mark.smoke
def test_contact_form_message_is_saved(page, message_api, guest):
    message = factories.new_message(guest)
    home = HomePage(page).open()

    home.send_message(message)
    expect(home.contact_section).to_contain_text(f"Thanks for getting in touch {message['name']}!")

    inbox = message_api.find_by_sender(message["name"])
    assert len(inbox) == 1
    saved = message_api.get(inbox[0]["id"]).json()
    assert {field: saved[field] for field in message} == message


@pytest.mark.tc("TC25")
@pytest.mark.smoke
def test_booking_made_on_web_is_saved(page, booking_api, room, guest):
    dates = factories.stay()
    reservation = ReservationPage(page, room["roomid"], dates).open()

    reservation.book(guest)
    expect(reservation.confirmation).to_be_visible()

    bookings = booking_api.list_for_room(room["roomid"]).json()["bookings"]
    assert len(bookings) == 1
    assert bookings[0]["firstname"] == guest["firstname"]
    assert bookings[0]["lastname"] == guest["lastname"]
    assert bookings[0]["bookingdates"] == dates


@pytest.mark.tc("TC21")
def test_room_created_in_admin_panel_is_saved(admin_page, room_api, request):
    room = factories.new_room(type="Family", accessible=True, roomPrice=175)
    rooms_page = AdminRoomsPage(admin_page).open()

    rooms_page.create_room(room)
    expect(rooms_page.row(room["roomName"])).to_be_visible()

    saved = room_api.find_by_name(room["roomName"])
    request.addfinalizer(lambda: room_api.delete(saved["roomid"]))
    for field in ("type", "accessible", "roomPrice"):
        assert saved[field] == room[field]
    assert sorted(saved["features"]) == sorted(room["features"])


@pytest.mark.tc("TC22")
def test_room_deleted_in_admin_panel_is_removed(admin_page, room_api, room):
    rooms_page = AdminRoomsPage(admin_page).open()

    rooms_page.delete_room(room["roomName"])
    expect(rooms_page.row(room["roomName"])).to_have_count(0)

    assert room["roomid"] not in room_api.ids()
