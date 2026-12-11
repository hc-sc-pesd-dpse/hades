from selenium.webdriver.remote.webelement import WebElement
import time


class BaseComponent:

    def __init__(self, element: WebElement, driver):
        self.element = element
        self.driver = driver
        
    def scroll_to_element(self, *args):
        """
        Scroll the window so that the browser can view the element. 
        It is recommended to call this function before interacting with the element.
        """
        self.driver.execute_script(
                    "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
                    args[0] if args else self.element,
                )