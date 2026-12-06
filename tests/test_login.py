import re
import uuid
import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.login_page import LoginPage
from utils.data_loader import load_json

INVALID_LOGINS = load_json("login_data.json")

def email_for(case, registered_user):
    if case["email"] == "__REGISTERED__":
        return registered_user["email"]
    if case["email"] == "__RANDOM__":
        return f"nobody_{uuid.uuid4().hex[:8]}@example.com"   # unique every run: avoids the lockout
    return case["email"]

@pytest.mark.smoke
def test_valid_login_then_logout(page, registered_user):
    LoginPage(page).open().login(registered_user["email"], registered_user["password"])
    account = AccountPage(page)
    expect(page).to_have_url(re.compile("route=account/account"))
    expect(account.account_heading).to_have_text("My Account")

    account.logout()
    expect(account.heading).to_have_text("Account Logout")


@pytest.mark.regression
@pytest.mark.parametrize("case", INVALID_LOGINS, ids=[c["id"] for c in INVALID_LOGINS])
def test_invalid_login_is_rejected(page, registered_user, case):
    email = email_for(case, registered_user)
    login = LoginPage(page).open()
    login.login(email, case["password"])

    expect(page.locator(".alert-danger")).to_contain_text(case["message"])
    expect(page).to_have_url(re.compile("route=account/login"))


@pytest.mark.regression
def test_account_page_redirects_to_login_when_not_logged_in(page):
    AccountPage(page).open()
    expect(page).to_have_url(re.compile("route=account/login"))


@pytest.mark.smoke
def test_saved_session_logs_user_in_without_the_login_form(logged_in_page):
    """Proves the performance trick works: the page is logged in although we never used the login form."""
    account = AccountPage(logged_in_page).open()
    expect(account.account_heading).to_have_text("My Account")
