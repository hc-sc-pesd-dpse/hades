from selenium.webdriver.remote.webelement import WebElement

from frontend.tests.components.base_component import BaseComponent


class Barchart(BaseComponent):


    def get_x_axis_data(self): 
        """Get the x axis data"""
        return self.driver.execute_script("""
            return document.getElementById(arguments[0])
            .querySelector('.js-plotly-plot')
            .data[0]['x']
            """, self.element.get_attribute("id"))


    def get_y_axis_data(self):
        """Get the y axis data"""

        return self.driver.execute_script("""
            return document.getElementById(arguments[0])
            .querySelector('.js-plotly-plot')
            .data[0]['y']['_inputArray']
            """, self.element.get_attribute("id"))


    def get_data(self):
        """Get inherited data of the barchart in dash"""

        return self.driver.execute_script("""
            return document.getElementById(arguments[0])
            .querySelector('.js-plotly-plot')
            .data
            """, self.element.get_attribute("id")
        )