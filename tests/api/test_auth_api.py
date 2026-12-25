import allure
import pytest

from core import settings
from data.loader import load_cases

pytestmark = [pytest.mark.api, allure.feature("Auth API")]


@pytest.mark.tc("TC01")
@pytest.mark.smoke
def test_valid_login_returns_working_token(auth_api):
    token = auth_api.get_token(settings.ADMIN_USER, settings.ADMIN_PASSWORD)

    assert auth_api.validate(token).status_code == 200


@pytest.mark.parametrize("case", load_cases("invalid_logins.json"))
def test_invalid_login_is_rejected(auth_api, case):
    response = auth_api.login(case["username"], case["password"])

    assert response.status_code in (401, 403)
    assert "token" not in response.cookies


@pytest.mark.tc("TC05")
def test_token_stops_working_after_logout(auth_api):
    token = auth_api.get_token(settings.ADMIN_USER, settings.ADMIN_PASSWORD)

    assert auth_api.logout(token).status_code == 200
    assert auth_api.validate(token).status_code == 403
