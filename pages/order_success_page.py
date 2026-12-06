from pages.base_page import BasePage


class OrderSuccessPage(BasePage):
    route = "checkout/success"
    SUCCESS_HEADING = "Your order has been placed!"
