import logging
import re
from urllib.parse import urlencode

from playwright.sync_api import Page

from utils.config import settings


class BasePage:
    """Everything every page shares: opening by route, header search, header cart, errors.

    Child pages declare `route` and keep THEIR locators as class constants,
    so a UI change is fixed in exactly one place.
    """

    route = ""
    KEY_LOCATORS: dict = {}   # used by tools/check_locators.py to verify selectors on the live site

    # header elements exist on every OpenCart page
    SEARCH_INPUT = "input[name='search']"
    SEARCH_BUTTON = "#search button"
    CART_TOTAL = "#cart-total"

    def __init__(self, page: Page):
        self.page = page
        self.log = logging.getLogger(type(self).__name__)

    @staticmethod
    def url_for(route, **params):
        query = urlencode(params)
        return f"{settings.base_url}/index.php?route={route}" + (f"&{query}" if query else "")

    def open(self, **params):
        url = self.url_for(self.route, **params)
        self.log.info("Open %s", url)
        self.page.goto(url, wait_until="domcontentloaded")
        return self

    @property
    def heading(self):
        return self.page.locator("#content h1")

    @property
    def cart_summary(self):
        """Header text like '2 item(s) - $245.00'."""
        return self.page.locator(self.CART_TOTAL)

    def search(self, term):
        """Use the header search box (works from any page)."""
        self.log.info("Search for %r", term)
        self.page.locator(self.SEARCH_INPUT).fill(term)
        self.page.locator(self.SEARCH_BUTTON).click()
        self.page.wait_for_url(re.compile("route=product/search"))

    def error_texts(self):
        """All validation / warning messages currently on the page."""
        return self.page.locator(".text-danger, .alert-danger").all_inner_texts()
