import allure

from pages.base_page import BasePage


class HomePage(BasePage):
    path = "/"

    def __init__(self, page):
        super().__init__(page)
        self.name = page.get_by_test_id("ContactName")
        self.email = page.get_by_test_id("ContactEmail")
        self.phone = page.get_by_test_id("ContactPhone")
        self.subject = page.get_by_test_id("ContactSubject")
        self.description = page.get_by_test_id("ContactDescription")
        self.submit = page.get_by_role("button", name="Submit")
        self.contact_section = page.locator("#contact")
        self.contact_errors = self.contact_section.get_by_role("paragraph")

    @allure.step("Send the contact form")
    def send_message(self, message):
        self.name.fill(message["name"])
        self.email.fill(message["email"])
        self.phone.fill(message["phone"])
        self.subject.fill(message["subject"])
        self.description.fill(message["description"])
        self.submit.click()
