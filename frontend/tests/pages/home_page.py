from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

import frontend.tests.components as cp
from frontend.tests.pages.base_page import BasePage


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
