from selenium.webdriver.remote.webelement import WebElement


class BaseComponent:

    def __init__(self, element: WebElement, driver):
        self.element = element
        self.driver = driver
        
    