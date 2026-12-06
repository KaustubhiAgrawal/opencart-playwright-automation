from pages.base_page import BasePage


class RegisterPage(BasePage):
    route = "account/register"

    FIRST_NAME = "#input-firstname"
    LAST_NAME = "#input-lastname"
    EMAIL = "#input-email"
    TELEPHONE = "#input-telephone"
    PASSWORD = "#input-password"
    CONFIRM = "#input-confirm"
    AGREE = "input[name='agree']"
    CONTINUE = "input[value='Continue']"

    KEY_LOCATORS = {
        "first name": FIRST_NAME, "last name": LAST_NAME, "email": EMAIL,
        "telephone": TELEPHONE, "password": PASSWORD, "confirm password": CONFIRM,
        "privacy checkbox": AGREE, "continue button": CONTINUE,
    }

    def fill_form(self, user, confirm_password=None, agree=True):
        p = self.page
        p.locator(self.FIRST_NAME).fill(user["first_name"])
        p.locator(self.LAST_NAME).fill(user["last_name"])
        p.locator(self.EMAIL).fill(user["email"])
        p.locator(self.TELEPHONE).fill(user["telephone"])
        p.locator(self.PASSWORD).fill(user["password"])
        p.locator(self.CONFIRM).fill(user["password"] if confirm_password is None else confirm_password)
        if agree:
            p.locator(self.AGREE).check()

    def register(self, user, confirm_password=None, agree=True, skip_browser_validation=False):
        self.log.info("Register %s", user["email"])
        self.fill_form(user, confirm_password, agree)
        if skip_browser_validation:
            # let the SERVER validate (that is what we are testing), not the browser tooltip
            self.page.locator("#content form").evaluate("form => form.setAttribute('novalidate', '')")
        self.page.locator(self.CONTINUE).click()