from pages.base_page import BasePage


class HomePage(BasePage):
    route = "common/home"
    KEY_LOCATORS = {
        "search input": BasePage.SEARCH_INPUT,
        "search button": BasePage.SEARCH_BUTTON,
        "header cart total": BasePage.CART_TOTAL,
    }
