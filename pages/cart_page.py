import re

from playwright.sync_api import expect

from pages.base_page import BasePage


def to_amount(text):
    """'$1,202.00' -> 1202.0"""
    return float(re.sub(r"[^0-9.]", "", text))


class CartPage(BasePage):
    route = "checkout/cart"

    ROWS = "#content form table tbody tr"
    EMPTY_MESSAGE = "Your shopping cart is empty!"

    KEY_LOCATORS = {"content area": "#content"}

    def rows(self):
        return self.page.locator(self.ROWS)

    def item_count(self):
        return self.rows().count()

    def item_names(self):
        return self.page.locator(f"{self.ROWS} td.text-left > a").all_inner_texts()

    def unit_price(self, index=0):
        return to_amount(self.rows().nth(index).locator("td.text-right").nth(0).inner_text())

    def line_total(self, index=0):
        return to_amount(self.rows().nth(index).locator("td.text-right").nth(1).inner_text())

    def quantity(self, index=0):
        return int(self.rows().nth(index).locator("input[name^='quantity']").input_value())

    def update_quantity(self, index, quantity):
        """Change the quantity and wait until the line total really changes (the page reloads)."""
        row = self.rows().nth(index)
        old_total = row.locator("td.text-right").nth(1).inner_text()
        row.locator("input[name^='quantity']").fill(str(quantity))
        row.locator("button.btn-primary").click()
        expect(self.rows().nth(index).locator("td.text-right").nth(1)).not_to_have_text(old_total)

    def remove_item(self, index=0):
        before = self.item_count()
        self.rows().nth(index).locator("button.btn-danger").click()
        expect(self.rows()).to_have_count(before - 1)

    def empty_cart(self):
        """Used before logged-in tests: a logged-in cart is stored on the server and survives sessions."""
        while self.item_count():
            self.remove_item(0)

    @property
    def empty_message(self):
        return self.page.locator("#content").get_by_text(self.EMPTY_MESSAGE)

    def proceed_to_checkout(self):
        self.page.locator("#content .buttons a.btn-primary").click()
        self.page.wait_for_url(re.compile("route=checkout/checkout"))
