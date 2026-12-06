from playwright.sync_api import expect

from pages.base_page import BasePage


class ProductPage(BasePage):
    route = "product/product"

    QUANTITY = "#input-quantity"
    ADD_BUTTON = "#button-cart"

    def add_to_cart(self, quantity=1):
        self.log.info("Add %s item(s) from the product page", quantity)
        self.page.locator(self.QUANTITY).fill(str(quantity))
        self.page.locator(self.ADD_BUTTON).click()
        expect(self.page.locator(".alert-success")).to_be_visible()
