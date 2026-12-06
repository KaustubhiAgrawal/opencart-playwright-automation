from pages.base_page import BasePage


class AccountPage(BasePage):
    route = "account/account"

    @property
    def account_heading(self):
        # the page has several h2 headings ('My Account', 'My Orders', ...): the first is the one we need
        return self.page.locator("#content h2").first

    def logout(self):
        self.log.info("Logout")
        self.page.locator("#column-right").get_by_role("link", name="Logout").click()
