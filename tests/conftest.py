"""Shared fixtures.

Performance ideas used here (they are what 'optimised execution performance' means in the resume):
  1. Register ONE user per session/worker, save the login (storage_state) and reuse it -> no UI login in each test.
  2. Block images and fonts -> pages load faster; the tests only need text and buttons.
  3. Run tests in parallel with pytest-xdist (-n auto): every worker gets its own browser + its own user.
"""
import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.register_page import RegisterPage
from utils.config import settings
from utils.data_factory import new_user

BLOCKED_RESOURCES = "**/*.{png,jpg,jpeg,gif,svg,ico,woff,woff2,ttf}"


def _tune(context, page):
    """Timeouts + faster loading. Called for every page we create."""
    page.set_default_timeout(settings.action_timeout_ms)
    page.set_default_navigation_timeout(settings.action_timeout_ms)
    if settings.block_images:
        context.route(BLOCKED_RESOURCES, lambda route: route.abort())


@pytest.fixture
def page(page):
    """Override pytest-playwright's `page` fixture: take the original one, then tune it."""
    _tune(page.context, page)
    return page


@pytest.fixture(scope="session")
def registered_user(browser, tmp_path_factory):
    """Create a real account once per session (per xdist worker) and save its login state."""
    user = new_user(settings.password)
    context = browser.new_context()
    page = context.new_page()
    _tune(context, page)
    RegisterPage(page).open().register(user)
    expect(page.locator("#content h1")).to_have_text("Your Account Has Been Created!")
    state_file = tmp_path_factory.mktemp("auth") / "state.json"
    context.storage_state(path=state_file)       # cookies incl. the logged-in session id
    context.close()
    user["storage_state"] = str(state_file)
    return user


@pytest.fixture
def logged_in_page(new_context, registered_user):
    """A page that is ALREADY logged in (cookies loaded from the saved state) with an empty cart."""
    context = new_context(storage_state=registered_user["storage_state"])
    page = context.new_page()
    _tune(context, page)
    CartPage(page).open().empty_cart()           # a logged-in cart lives on the server, so clean it
    return page
