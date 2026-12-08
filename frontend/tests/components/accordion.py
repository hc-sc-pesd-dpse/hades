from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from frontend.tests.components.base_component import BaseComponent


class Accordion(BaseComponent):

    
    def get_body(self) -> WebElement:
        """Get the body of the accordion"""
        return self.element.find_element(By.CLASS_NAME, "accordion-body")


    def expand_accordion(self):
        """Expand the accordion if it's not expanded"""

        if self.is_expanded():
            return

        self.toggle_accordion()
                


    def collapse_accordion(self):
        """Collapse the accordion if it's not collapsed"""

        if not self.is_expanded():
            return 

        self.toggle_accordion()
                


    def toggle_accordion(self):
        
        button = self.element.find_element(By.CSS_SELECTOR, "button")

        button = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(button)
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
            button,
        )
        try:
            button.click()
        except ElementClickInterceptedException:
            # Fallback when a fixed header or overlay intercepts the pointer hit
            self.driver.execute_script("arguments[0].click();", button)
                


    def is_expanded(self):
        """True if the accordion is expanded (opened) and False if the accordion is collapsed (closed)"""

        button = self.element.find_element(By.CSS_SELECTOR, "button")
        
        aria_expanded = button.get_attribute("aria-expanded")
        if aria_expanded is not None:
            return aria_expanded.lower() == "true"
        return False


    def get_list_items(self):
        """Get the list of WebElements in the accordion's body. This function only applicable if a html list exists in the accordion's body"""

        body = self.get_body()

        self.expand_accordion()
        return body.find_elements(By.TAG_NAME, "li")


    def get_list_items_text(self) -> list[str]:
        """Get the texts of the list in the accordion's body. This function only applicable if a html list exists in the accordion's body"""

        items = self.get_list_items()
            
        return [li.get_attribute("textContent").strip() for li in items if li.get_attribute("textContent").strip()]


    def get_inner_span_text(self) -> str:
        """Get span in the accordion's body. This function only applicable if a html list exists in the accordion's body """

        body = self.get_body()
        self.expand_accordion()

        span = body.find_element(By.TAG_NAME, "span")
        return span.get_attribute("textContent").strip()