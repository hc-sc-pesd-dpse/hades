from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC

import frontend.tests.components as cp
from frontend.tests.pages.base_page import BasePage
from frontend.tests.utils import Exceptions as ex


class HomePage(BasePage):


    def navbar(self):
        
        return self.page_load_wait.until(
            EC.presence_of_element_located((By.CLASS_NAME, "navbar"))
        )


    def casrn_input(self):

        return self.page_load_wait.until(
            EC.presence_of_element_located((By.ID, "casrn-input"))
        )


    def enter_casrn(self, value: str):
        field = self.casrn_input()
        field.clear() 
        field.send_keys(value)


    def clear_casrn(self):
        field = self.casrn_input()
        field.clear()
        field.send_keys(Keys.ENTER)
        field.send_keys(Keys.BACKSPACE)
        field.send_keys(Keys.TAB)


    # Inventory accordion
    def inventory_accordion(self):

        accordion = cp.Accordion(self.page_load_wait.until(
                    EC.presence_of_element_located((By.ID, "inventory-accordion"))
                ), self.driver)

        return accordion


    # Names accordion
    def names_accordion(self):

        accordion = cp.Accordion(self.page_load_wait.until(
                    EC.presence_of_element_located((By.ID, "names-accordion"))
                ), self.driver)
        return accordion


    # Structure accordion
    def structure_accordion(self):

        return cp.Accordion(self.page_load_wait.until(
                    EC.presence_of_element_located((By.ID, "structure-accordion"))
                ), self.driver)

    # CMP Accordion
    def cmp_accordion(self):

        return cp.Accordion(self.page_load_wait.until(
                    EC.presence_of_element_located((By.ID, "cmp-status-accordion"))
                ), self.driver)


    def substance_image_menu(self) -> WebElement:
        return self.page_load_wait.until(
            EC.presence_of_element_located((By.ID, "substance-info-div"))
        )

    def substance_image_menu_items(self) -> list[str]:
        # open image menu 
        image_menu = self.substance_image_menu()

        menu_button = image_menu.find_element(By.ID, "substance-image-menu")        
        menu_button.click()

        menu_list = image_menu.find_elements(By.CLASS_NAME, "dash-options-list-option-text")

        return [option.text.strip() for option in menu_list if option.text.strip()]


    def select_substance_image_source(self, src):
        image_menu = self.substance_image_menu() 
        image_menu_items = self.substance_image_menu_items()

        index = image_menu_items.index(src) # raise error if the option does not exist
        selected_item = image_menu.find_element(By.CSS_SELECTOR, f"[data-option-index='{index}']")

        selected_item.click()

        dropdown_value = image_menu.find_element(By.CLASS_NAME, "dash-dropdown-value-item")

        if dropdown_value.get_attribute("textContent").strip() != src:
            raise ex.DidNotPerformError(
                "select substance image menu option", 
                selected_item, 
                selected_item.get_attribute("aria-selected"))

    
    def substance_image(self) -> WebElement:
        image = self.page_load_wait.until(
            EC.presence_of_element_located((By.ID, "substance-image"))
        )

        return image


    def ner_barchart(self) -> cp.Barchart:
        barchart = cp.Barchart(self.substance_info_wait.until(
            EC.visibility_of_element_located((By.ID, "ner-barchart"))
        ), self.driver)

        return barchart


    def year_barchart(self) -> cp.Barchart:
        barchart = cp.Barchart(self.substance_info_wait.until(
            EC.visibility_of_element_located((By.ID, "year-barchart"))
        ), self.driver)
        return barchart 

    