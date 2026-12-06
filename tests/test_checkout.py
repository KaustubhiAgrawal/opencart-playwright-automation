import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.order_success_page import OrderSuccessPage
from pages.search_results_page import SearchResultsPage
from utils.config import settings
from utils.data_factory import new_user
from utils.data_loader import load_json

ADDRESS = load_json("checkout_data.json")["address"]


def add_from_search(page, product):
    SearchResultsPage(page).open(search=product).add_to_cart(product)


@pytest.mark.e2e
def test_guest_can_complete_checkout(page):
    guest = new_user(settings.password)
    add_from_search(page, "iPhone")
    CartPage(page).open().proceed_to_checkout()

    CheckoutPage(page).checkout_as_guest(ADDRESS, email=guest["email"], telephone=guest["telephone"])

    expect(page.locator("#content h1")).to_have_text(OrderSuccessPage.SUCCESS_HEADING)


@pytest.mark.e2e
def test_registered_user_can_complete_checkout(logged_in_page):
    add_from_search(logged_in_page, "MacBook")
    CartPage(logged_in_page).open().proceed_to_checkout()

    CheckoutPage(logged_in_page).checkout_as_registered(ADDRESS)

    expect(logged_in_page.locator("#content h1")).to_have_text(OrderSuccessPage.SUCCESS_HEADING)
