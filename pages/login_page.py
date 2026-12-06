from pages.base_page import BasePage


class LoginPage(BasePage):
    route = "account/login"

    EMAIL = "#input-email"
    PASSWORD = "#input-password"
    LOGIN_BUTTON = "input[value='Login']"

    KEY_LOCATORS = {"email": EMAIL, "password": PASSWORD, "login button": LOGIN_BUTTON}

    def login(self, email, password):
        self.log.info("Login as %r", email)
        self.page.locator(self.EMAIL).fill(email)
        self.page.locator(self.PASSWORD).fill(password)
        self.page.locator(self.LOGIN_BUTTON).click()
