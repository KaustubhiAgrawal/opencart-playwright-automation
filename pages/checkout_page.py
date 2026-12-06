import re

from playwright.sync_api import expect

from pages.base_page import BasePage
from utils.config import settings


class CheckoutPage(BasePage):
    """OpenCart's checkout is an accordion: each step loads by AJAX after you press its button.

    So the rule here is: before touching a step, WAIT until its button is visible.
    """

    route = "checkout/checkout"

    def _wait_click(self, selector):
        button = self.page.locator(selector)
        expect(button).to_be_visible(timeout=settings.step_timeout_ms)
        button.click()

    def _fill_address(self, address, email=None, telephone=None):
        p = self.page
        p.locator("#input-payment-firstname").fill(address["first_name"])
        p.locator("#input-payment-lastname").fill(address["last_name"])
        if email:
            p.locator("#input-payment-email").fill(email)
        if telephone:
            p.locator("#input-payment-telephone").fill(telephone)
        p.locator("#input-payment-address-1").fill(address["address_1"])
        p.locator("#input-payment-city").fill(address["city"])
        p.locator("#input-payment-postcode").fill(address["postcode"])
        p.locator("#input-payment-country").select_option(label=address["country"])
        # the zone list is reloaded after the country changes; select_option waits for the option to exist
        p.locator("#input-payment-zone").select_option(label=address["zone"])

    def _finish_order(self):
        """Delivery method -> payment method (accept terms) -> confirm order."""
        self._wait_click("#button-shipping-method")
        agree = self.page.locator("input[name='agree']")
        agree.wait_for(state="visible", timeout=settings.step_timeout_ms)
        agree.check()
        self.page.locator("#button-payment-method").click()
        self._wait_click("#button-confirm")
        self.page.wait_for_url(re.compile("route=checkout/success"), timeout=settings.step_timeout_ms)

    def checkout_as_guest(self, address, email, telephone):
        self.log.info("Guest checkout as %s", email)
        guest = self.page.locator("input[name='account'][value='guest']")
        expect(guest).to_be_visible(timeout=settings.step_timeout_ms)
        guest.check()
        self._wait_click("#button-account")
        expect(self.page.locator("#input-payment-firstname")).to_be_visible(timeout=settings.step_timeout_ms)
        self._fill_address(address, email=email, telephone=telephone)
        self.page.locator("#button-guest").click()
        self._finish_order()

    def checkout_as_registered(self, address):
        self.log.info("Registered-user checkout")
        # wait for the billing step (either the form itself, or the 'existing/new address' radios)
        self.page.locator("#input-payment-firstname, input[name='payment_address']").first.wait_for(
            state="attached", timeout=settings.step_timeout_ms)
        use_new = self.page.locator("input[name='payment_address'][value='new']")
        if use_new.count():                       # user already has an address saved: choose 'new'
            use_new.check()
        expect(self.page.locator("#input-payment-firstname")).to_be_visible(timeout=settings.step_timeout_ms)
        self._fill_address(address)
        self.page.locator("#button-payment-address").click()
        self._wait_click("#button-shipping-address")   # delivery details: keep the default (existing address)
        self._finish_order()
