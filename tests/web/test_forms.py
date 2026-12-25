import allure
import pytest
from playwright.sync_api import expect

from core import settings
from data import factories
from data.loader import load_cases
from pages.admin_page import AdminLoginPage, AdminRoomsPage
from pages.home_page import HomePage

pytestmark = [pytest.mark.web, allure.feature("Website forms")]


@pytest.mark.parametrize("case", load_cases("contact_form_errors.json"))
def test_contact_form_shows_validation_error(page, guest, case):
    home = HomePage(page).open()

    home.send_message(factories.new_message(guest, **case["change"]))

    expect(home.contact_errors.filter(has_text=case["error"])).to_be_visible()


@pytest.mark.tc("TC06")
def test_admin_can_log_in(page):
    AdminLoginPage(page).open().login(settings.ADMIN_USER, settings.ADMIN_PASSWORD)

    expect(AdminRoomsPage(page).create_button).to_be_visible()


@pytest.mark.tc("TC07")
def test_admin_login_with_wrong_password_shows_error(page):
    login_page = AdminLoginPage(page).open()

    login_page.login(settings.ADMIN_USER, "wrong")

    expect(login_page.error).to_be_visible()
