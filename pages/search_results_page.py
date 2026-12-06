import re

from playwright.sync_api import expect

from pages.base_page import BasePage


class SearchResultsPage(BasePage):
    route = "product/search"

    CARD = ".product-thumb"
    NO_RESULTS = "There is no product that matches the search criteria."

    KEY_LOCATORS = {"product cards": CARD, "product names": f"{CARD} h4 a"}

    def product_names(self):
        return self.page.locator(f"{self.CARD} h4 a").all_inner_texts()

    @property
    def no_results_message(self):
        return self.page.get_by_text(self.NO_RESULTS)

    def _card(self, name):
        link = self.page.get_by_role("link", name=name, exact=True)
        return self.page.locator(self.CARD).filter(has=link).first

    def add_to_cart(self, name):
        """Click 'Add to Cart' on the card of exactly this product and wait for the success alert."""
        self.log.info("Add to cart: %s", name)
        self._card(name).locator("button[onclick*='cart.add']").click()
        expect(self.page.locator(".alert-success")).to_contain_text(name)

    def open_product(self, name):
        self._card(name).get_by_role("link", name=name, exact=True).first.click()
        self.page.wait_for_url(re.compile("route=product/product"))
