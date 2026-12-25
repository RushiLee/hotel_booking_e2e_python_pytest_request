import allure

from pages.base_page import BasePage


class AdminLoginPage(BasePage):
    path = "/admin"

    def __init__(self, page):
        super().__init__(page)
        self.username = page.locator("#username")
        self.password = page.locator("#password")
        self.login_button = page.locator("#doLogin")
        self.error = page.get_by_text("Invalid credentials")

    @allure.step("Log in as {username}")
    def login(self, username, password):
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()


class AdminRoomsPage(BasePage):
    path = "/admin/rooms"

    def __init__(self, page):
        super().__init__(page)
        self.room_rows = page.get_by_test_id("roomlisting")
        self.room_name = page.locator("#roomName")
        self.room_type = page.locator("#type")
        self.accessible = page.locator("#accessible")
        self.room_price = page.locator("#roomPrice")
        self.create_button = page.locator("#createRoom")

    def row(self, room_name):
        return self.room_rows.filter(has_text=room_name)

    @allure.step("Create a room in the admin panel")
    def create_room(self, room):
        self.room_name.fill(room["roomName"])
        self.room_type.select_option(room["type"])
        self.accessible.select_option(str(room["accessible"]).lower())
        self.room_price.fill(str(room["roomPrice"]))
        for feature in room["features"]:
            self.page.get_by_label(feature, exact=True).check()
        self.create_button.click()

    @allure.step("Delete room {room_name} in the admin panel")
    def delete_room(self, room_name):
        self.row(room_name).locator(".roomDelete").click()
