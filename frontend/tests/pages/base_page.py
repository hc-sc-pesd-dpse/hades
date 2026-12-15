from selenium.webdriver.common.webdriver import LocalWebDriver
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:

    def __init__(self, driver: LocalWebDriver):
        self.driver = driver 
        self.page_load_wait = WebDriverWait(self.driver, 10)
        self.substance_info_wait = WebDriverWait(self.driver, 90)
        self.ner_label_info_wait = WebDriverWait(self.driver, 120)