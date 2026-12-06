import pytest
from playwright.sync_api import expect

from pages.register_page import RegisterPage
from utils.config import settings
from utils.data_factory import new_user
from utils.data_loader import load_json

NEGATIVE_CASES = load_json("register_negative.json")


@pytest.mark.smoke
def test_register_new_user_successfully(page):
    register = RegisterPage(page).open()
    register.register(new_user(settings.password))
    expect(register.heading).to_have_text("Your Account Has Been Created!")


@pytest.mark.regression
@pytest.mark.parametrize("case", NEGATIVE_CASES, ids=[c["id"] for c in NEGATIVE_CASES])
def test_registration_validation_messages(page, case):
    user = {**new_user(settings.password), **case.get("overrides", {})}
    register = RegisterPage(page).open()
    register.register(user, confirm_password=case.get("confirm"),agree=case.get("agree", True), skip_browser_validation=True)
    expect(page.locator(".text-danger, .alert-danger").first).to_be_visible()
    errors = register.error_texts()
    assert any(case["message"] in text for text in errors), f"Expected '{case['message']}' in {errors}"


@pytest.mark.regression
def test_registration_rejects_an_email_that_already_exists(page, registered_user):
    duplicate = new_user(settings.password)
    duplicate["email"] = registered_user["email"]
    register = RegisterPage(page).open()
    register.register(duplicate)

    expect(page.locator(".alert-danger")).to_contain_text("E-Mail Address is already registered!")
