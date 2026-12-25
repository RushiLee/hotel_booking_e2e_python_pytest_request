import uuid
from datetime import date, timedelta


def unique_id():
    # other people use the same demo site, so names must not clash
    return uuid.uuid4().hex[:8]


def new_room(**changes):
    tag = unique_id()
    room = {
        "roomName": f"QA{tag}",
        "type": "Double",
        "accessible": True,
        "description": f"Room created by automated test {tag}",
        "image": "/images/room2.jpg",
        "roomPrice": 120,
        "features": ["WiFi", "TV"],
    }
    room.update(changes)
    return room


def new_guest():
    tag = unique_id()
    return {
        "firstname": "Test",
        "lastname": f"Guest{tag}",
        "email": f"guest_{tag}@example.com",
        "phone": "01234567890",
    }


def stay(start_in_days=30, nights=2):
    checkin = date.today() + timedelta(days=start_in_days)
    checkout = checkin + timedelta(days=nights)
    return {"checkin": checkin.isoformat(), "checkout": checkout.isoformat()}


def new_booking(room_id, guest, dates=None, **changes):
    booking = {
        "roomid": room_id,
        "depositpaid": False,
        "bookingdates": dates or stay(),
    }
    booking.update(guest)
    booking.update(changes)
    return booking


def new_message(guest, **changes):
    message = {
        "name": f"{guest['firstname']} {guest['lastname']}",
        "email": guest["email"],
        "phone": guest["phone"],
        "subject": "Question about parking",
        "description": "Do you have free parking for two cars next weekend?",
    }
    message.update(changes)
    return message
