from selenium.webdriver.common.by import By 
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.keys import Keys


from frontend.tests.components.base_component import BaseComponent



class AgGrid(BaseComponent):

    def get_root(self) -> WebElement:
        return self.element.find_element(By.CLASS_NAME, "ag-root")


    def get_header(self) -> WebElement:
        return self.get_root().find_element(By.CLASS_NAME, "ag-header-container")


    def get_header_column_name_row(self) -> WebElement:
        return self.get_header().find_element(By.CLASS_NAME, "ag-header-row ag-header-row-column")
        
    

    def get_header_column_field_row(self) -> WebElement:
        return self.get_header().find_element(By.CLASS_NAME, "ag-header-row ag-header-row-filter")


    def get_header_column_names(self) -> list[str]:
        row = self.get_header_column_name_row()

        labels = row.find_elements(By.CLASS_NAME, "ag-header-cell-text")

        column_names = []
        for label in labels:
            column_names.append(label.get_attribute("textContent"))

        return column_names


    def filter_by_column(self, column_index, filter_value):
        row = self.get_header_column_field_row()

        fields = row.find_elements(By.CLASS_NAME, "ag-input-field-input")

        text_field = fields[column_index]

        text_field.send_keys(filter_value)
        text_field.send_keys(Keys.ENTER)


    def get_body(self) -> WebElement:
        return self.get_root().find_element(By.CLASS_NAME, "ag-body")


    def get_rows(self) -> list[WebElement]:
        center_container = self.get_body().find_element(By.CLASS_NAME, "ag-viewport")

        even_rows = center_container.find_elements(By.CLASS_NAME, "ag-row-even")
        odd_rows = center_container.find_elements(By.CLASS_NAME, "ag-row-odd")

        rows = []

        while even_rows or odd_rows:
            if even_rows:
                rows.append(even_rows.pop())

            if odd_rows:
                rows.append(odd_rows.pop())

        return rows