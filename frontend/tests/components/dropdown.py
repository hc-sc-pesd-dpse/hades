from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import frontend.tests.utils.Exceptions as ex
from frontend.tests.components.base_component import BaseComponent


class Dropdown(BaseComponent):

    def __init__(self, element, driver):
        super().__init__(element, driver)
        self.button = element.find_element(By.TAG_NAME, "button")

    def open_dropdown(self) -> bool:
        super().scroll_to_element(self.button)

        if self.button.get_attribute("data-state") == "closed":
            print("button outer html:")
            print(self.button.get_attribute("outerHTML"))

            print(self.driver.execute_script("""
            const r = arguments[0].getBoundingClientRect();
            return {
                top: r.top,
                bottom: r.bottom,
                height: r.height,
                viewportHeight: window.innerHeight
            };
            """, self.button))

            
            self.driver.execute_script(
                "arguments[0].click();",
                self.button
            )
                

        status = self.button.get_attribute("data-state")
        if status != "open":
            raise ex.DidNotPerformError("open dropdown", self.element, status)
 
    def get_menu_items(self) -> list[str]:
        
        self.open_dropdown()

        menu_list = self.element.find_elements(By.CLASS_NAME, "dash-options-list-option-text")
        return [option.text.strip() for option in menu_list if option.text.strip()]


    def select_option(self, option_name) -> WebElement:

        menu_items = self.get_menu_items()

        index = menu_items.index(option_name)

        selected_item = self.element.find_element(By.CSS_SELECTOR, f"[data-option-index='{index}']")
        self.scroll_to_element(selected_item)
        selected_item.click()

        return selected_item

    def get_selected_element(self) -> WebElement:

        return self.element.find_element(By.CLASS_NAME, "dash-dropdown-value-item")

    def get_selected_element_text(self) -> str:

        element = self.get_selected_element()
        return element.get_attribute("textContent").strip()
        

        