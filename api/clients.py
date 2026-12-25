from api.base_client import BaseClient


class AuthApi(BaseClient):
    service = "auth"

    def login(self, username, password):
        return self._send(
            "POST", "/login", json={"username": username, "password": password}
        )

    def validate(self, token):
        return self._send("POST", "/validate", json={"token": token})

    def logout(self, token):
        return self._send("POST", "/logout", json={"token": token})

    def get_token(self, username, password):
        response = self.login(username, password)
        response.raise_for_status()
        return response.cookies["token"]


class RoomApi(BaseClient):
    service = "room"

    def list(self, checkin=None, checkout=None):
        return self._send("GET", params={"checkin": checkin, "checkout": checkout})

    def get(self, room_id):
        return self._send("GET", f"/{room_id}")

    def create(self, room):
        return self._send("POST", json=room)

    def update(self, room_id, room):
        return self._send("PUT", f"/{room_id}", json=room)

    def delete(self, room_id):
        return self._send("DELETE", f"/{room_id}")

    def ids(self, checkin=None, checkout=None):
        rooms = self.list(checkin, checkout).json()["rooms"]
        return [room["roomid"] for room in rooms]

    def find_by_name(self, name):
        rooms = self.list().json()["rooms"]
        return next((room for room in rooms if room["roomName"] == name), None)


class BookingApi(BaseClient):
    service = "booking"

    def list_for_room(self, room_id):
        return self._send("GET", params={"roomid": room_id})

    def get(self, booking_id):
        return self._send("GET", f"/{booking_id}")

    def create(self, booking):
        return self._send("POST", json=booking)

    def update(self, booking_id, booking):
        return self._send("PUT", f"/{booking_id}", json=booking)

    def delete(self, booking_id):
        return self._send("DELETE", f"/{booking_id}")


class MessageApi(BaseClient):
    service = "message"

    def list(self):
        return self._send("GET")

    def get(self, message_id):
        return self._send("GET", f"/{message_id}")

    def create(self, message):
        return self._send("POST", json=message)

    def delete(self, message_id):
        return self._send("DELETE", f"/{message_id}")

    def find_by_sender(self, name):
        messages = self.list().json()["messages"]
        return [message for message in messages if message["name"] == name]
