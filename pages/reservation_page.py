import allure

from pages.base_page import BasePage


class ReservationPage(BasePage):
    def __init__(self, page, room_id, dates):
        super().__init__(page)
        self.path = (
            f"/reservation/{room_id}"
            f"?checkin={dates['checkin']}&checkout={dates['checkout']}"
        )
        self.heading = page.get_by_role("heading", level=1)
        self.card = page.locator(".booking-card")
        self.total_price = self.card.locator(".justify-content-between.fw-bold span").last
        self.select_dates = page.locator("#doReservation")
        self.firstname = page.get_by_placeholder("Firstname")
        self.lastname = page.get_by_placeholder("Lastname")
        self.email = page.get_by_placeholder("Email")
        self.phone = page.get_by_placeholder("Phone")
        self.reserve = self.card.get_by_role("button", name="Reserve Now")
        self.confirmation = page.get_by_role("heading", name="Booking Confirmed")
        self.error = self.card.get_by_role("alert")

    @allure.step("Book the room")
    def book(self, guest):
        self.select_dates.click()
        self.firstname.fill(guest["firstname"])
        self.lastname.fill(guest["lastname"])
        self.email.fill(guest["email"])
        self.phone.fill(guest["phone"])
        self.reserve.click()
