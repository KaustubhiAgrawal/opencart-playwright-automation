import pytest
from playwright.sync_api import expect
from pytest import approx

from pages.cart_page import CartPage
from pages.product_page import ProductPage
from pages.search_results_page import SearchResultsPage


def add_from_search(page, product):
    results = SearchResultsPage(page).open(search=product)
    results.add_to_cart(product)


@pytest.mark.smoke
@pytest.mark.parametrize(
    "products",
    [["iPhone"], ["iPhone", "MacBook"], ["iPhone", "MacBook", "iMac"]],
    ids=["one_item", "two_items", "three_items"],
)
def test_added_products_appear_in_cart(page, products):
    for product in products:
        add_from_search(page, product)

    expect(page.locator("#cart-total")).to_contain_text(f"{len(products)} item(s)")
    cart = CartPage(page).open()
    assert sorted(cart.item_names()) == sorted(products)


@pytest.mark.regression
def test_updating_quantity_recalculates_the_line_total(page):
    add_from_search(page, "iPhone")
    cart = CartPage(page).open()
    unit = cart.unit_price(0)

    cart.update_quantity(0, 3)

    assert cart.quantity(0) == 3
    assert cart.line_total(0) == approx(unit * 3, abs=0.05)


@pytest.mark.regression
def test_removing_the_only_item_empties_the_cart(page):
    add_from_search(page, "iPhone")
    cart = CartPage(page).open()

    cart.remove_item(0)

    expect(cart.empty_message).to_be_visible()


@pytest.mark.regression
def test_quantity_chosen_on_product_page_is_added(page):
    results = SearchResultsPage(page).open(search="MacBook")
    results.open_product("MacBook")
    ProductPage(page).add_to_cart(quantity=2)

    expect(page.locator("#cart-total")).to_contain_text("2 item(s)")


@pytest.mark.regression
def test_logged_in_cart_starts_empty_thanks_to_cleanup(logged_in_page):
    cart = CartPage(logged_in_page).open()
    expect(cart.empty_message).to_be_visible()
