import allure
import pytest
from jsonschema import validate

from api.clients import RoomApi
from api.schemas import ROOM
from core import settings
from data import factories
from data.loader import load_cases

pytestmark = [pytest.mark.api, allure.feature("Room API")]


@pytest.mark.tc("TC08")
@pytest.mark.smoke
def test_created_room_can_be_read_back(room_api, room):
    response = room_api.get(room["roomid"])

    assert response.status_code == 200
    validate(response.json(), ROOM)
    assert response.json() == room


@pytest.mark.tc("TC09")
def test_room_can_be_updated(room_api, room):
    response = room_api.update(room["roomid"], {**room, "roomPrice": 250, "type": "Suite"})
    assert response.status_code == 202

    saved = room_api.get(room["roomid"]).json()
    assert saved["roomPrice"] == 250
    assert saved["type"] == "Suite"


@pytest.mark.tc("TC10")
def test_deleted_room_is_removed_from_list(room_api, room):
    assert room_api.delete(room["roomid"]).status_code == 202
    assert room["roomid"] not in room_api.ids()


@pytest.mark.parametrize("case", load_cases("room_price_limits.json"))
def test_price_limits_are_accepted(room_api, case):
    response = room_api.create(factories.new_room(roomPrice=case["price"]))
    assert response.status_code == 201

    room = response.json()
    room_api.delete(room["roomid"])
    assert room["roomPrice"] == case["price"]


@pytest.mark.parametrize("case", load_cases("invalid_rooms.json"))
def test_invalid_room_is_rejected(room_api, case):
    room = factories.new_room(**case["change"])

    response = room_api.create(room)

    if response.status_code == 201:
        room_api.delete(response.json()["roomid"])
    assert response.status_code == case["status"]


@pytest.mark.tc("TC17")
def test_room_cannot_be_created_without_login(base_url):
    anonymous = RoomApi(base_url, settings.API_TIMEOUT)

    assert anonymous.create(factories.new_room()).status_code == 403


@pytest.mark.tc("TC18")
@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="BUG-1: missing room returns 500, not 404"
)
def test_missing_room_returns_404(room_api):
    assert room_api.get(999999).status_code == 404
