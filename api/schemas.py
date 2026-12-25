ROOM = {
    "type": "object",
    "required": ["roomid", "roomName", "type", "accessible", "features", "roomPrice"],
    "properties": {
        "roomid": {"type": "integer"},
        "roomName": {"type": "string"},
        "type": {"enum": ["Single", "Twin", "Double", "Family", "Suite"]},
        "accessible": {"type": "boolean"},
        "features": {"type": "array", "items": {"type": "string"}},
        "roomPrice": {"type": "integer", "minimum": 1, "maximum": 999},
    },
}

BOOKING = {
    "type": "object",
    "required": ["bookingid", "roomid", "firstname", "lastname", "bookingdates"],
    "properties": {
        "bookingid": {"type": "integer"},
        "roomid": {"type": "integer"},
        "firstname": {"type": "string"},
        "lastname": {"type": "string"},
        "depositpaid": {"type": "boolean"},
        "bookingdates": {
            "type": "object",
            "required": ["checkin", "checkout"],
            "properties": {
                "checkin": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
                "checkout": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
            },
        },
    },
}
