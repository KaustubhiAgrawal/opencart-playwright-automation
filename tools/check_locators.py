"""Quick health check: do the locators in our page objects still exist on the live site?

Run from the project root:   python -m tools.check_locators
Use it FIRST when a test fails: it tells you which selector no longer matches.
"""
import sys

from playwright.sync_api import sync_playwright

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from pages.search_results_page import SearchResultsPage

TARGETS = [
    (HomePage, {}),
    (LoginPage, {}),
    (RegisterPage, {}),
    (CartPage, {}),
    (SearchResultsPage, {"search": "iphone"}),
]


def main():
    missing = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for page_class, params in TARGETS:
            po = page_class(page).open(**params)
            for name, selector in po.KEY_LOCATORS.items():
                count = page.locator(selector).count()
                status = "OK     " if count else "MISSING"
                missing += 0 if count else 1
                print(f"{status} {page_class.__name__:18} {name:20} {selector}  ({count} found)")
        browser.close()
    print("\nAll key locators found." if not missing else f"\n{missing} locator(s) missing: update them in pages/.")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
