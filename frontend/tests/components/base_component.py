from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common import webdriver


class BaseComponent:

    def __init__(self, element: WebElement, driver):
        self.element = element
        self.driver = driver
        
    