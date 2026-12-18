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


    def substance_image_menu(self) -> cp.Dropdown:
        info_div = self.page_load_wait.until(
            EC.presence_of_element_located((By.ID, "substance-info-div"))
        )
        
        return cp.Dropdown(info_div.find_element(By.CLASS_NAME, "dash-dropdown-wrapper"), self.driver)



    def select_substance_image_source(self, src):
        image_menu = self.substance_image_menu()

        selected_item = image_menu.select_option(src)

        if image_menu.get_selected_element_text() != src:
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


    def label_barchart(self) -> cp.Barchart:
        barchart = cp.Barchart(self.ner_label_info_wait.until(
            EC.visibility_of_element_located((By.ID, "span-text-barchart"))
        ), self.driver)

        return barchart


    def span_text_dropdown(self) -> cp.Dropdown:
        info_div = self.page_load_wait.until(
            EC.presence_of_element_located((By.ID, "span-text-dropdown-div"))
        )
        
        return cp.Dropdown(info_div.find_element(By.CLASS_NAME, "dash-dropdown-wrapper"), self.driver)


    def document_table_div(self) -> WebElement:
        """Get document table div which includes the table, status label and download buttons"""
        document_table_div = self.page_load_wait.until(
            EC.presence_of_element_located((By.CLASS_NAME, "document-table-div"))
        )

        return document_table_div


    def document_table(self) -> cp.AgGrid:
        div = self.document_table_div()

        table = cp.AgGrid(div.find_element(By.ID, "document-table"))

        return table