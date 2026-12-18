import pandas as pd
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement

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


    def get_row_cells(self, row: WebElement) -> list[WebElement]:
        return row.find_elements(By.CLASS_NAME, "ag-cell")
        

    def get_cell_markdown_content(self, cell: WebElement) -> WebElement|None:
        """Retrieve cell's markdown content if exists"""
        try:
            return cell.find_element(By.CLASS_NAME, "agGrid-Markdown")
        except NoSuchElementException:
            return None


    def get_cell_text_content(self, cell: WebElement) -> str:
        """Get cell's content if the cell only consists of basic text"""

        return cell.get_attribute("textContent")


    def get_presenting_data_text(self) -> pd.DataFrame:
        """Get a dataframe of the cell content in string"""

        rows = self.get_rows()

        data = []
        for row in rows:
            row_content = []
            for col in self.get_row_cells(row):
                textContent = self.get_cell_text_content(col)
                markdown = self.get_cell_markdown_content(col)

                text = ""
                if textContent:
                    text.join(textContent)

                if markdown:
                    # Assuming markdown are used for displaying links only
                    markdown_a = markdown.find_element(By.TAG_NAME, "a")
                    markdown_text = markdown_a.get_attribute("textContent")

                    text.join(markdown_text)

                row_content.append(text)

            data.append(row_content)

        df = pd.DataFrame(data, columns=self.get_header_column_names())
        return df
