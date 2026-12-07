import pytest

from frontend.tests.pages.home_page import HomePage


class TestHomePage:

    @pytest.fixture
    def home_page(self, driver, base_url):
        driver.get(base_url)
        return HomePage(driver)


    def verify_valid_casrn(self, home_page, driver): 
        expected_inventories = ["National Pollutant Release Inventory (NPRI)",
                                "Domestic Substances List (DSL)",
                                "Domestic Substances List Categorization Results",
                                "Environmental Emergency Regulations"
                                ]
        expected_names = ["Formaldehyde",
                        "Formaldehyde, solution",
                        "formaldehyde ... %"]
        expected_structures = ["C=O",
                                "InChI=1S/CH2O/c1-2/h1H2",
                                "O=C"]
        expected_cmp_status = ["Priority Substances List Assessment Report Formaldehyde",
                                "Prioritization Mechanism: Priority Substances List 2 (1995)",
                                "Proposed/Final Conclusion: Meets section 64b,c of CEPA",
                                "Status of Publication: Final assessment published"]
        

        home_page.enter_casrn("50-00-0")
        driver.implicitly_wait(1)

        inventory_list = home_page.inventory_accordion().get_list_items_text()
        name_list =      home_page.names_accordion().get_list_items_text()
        structure_list = home_page.structure_accordion().get_list_items_text()
        cmp_list =       home_page.cmp_accordion().get_list_items_text()



        assert inventory_list == expected_inventories
        assert name_list == expected_names
        assert structure_list == expected_structures
        assert cmp_list == expected_cmp_status


    def verify_invalid_casrn(self, home_page):
        home_page.enter_casrn("50-0-0")
        inventory_list = home_page.inventory_accordion().get_list_items_text()
        name_list =      home_page.names_accordion().get_list_items_text()
        structure_list = home_page.structure_accordion().get_list_items_text()
        cmp_list =       home_page.cmp_accordion().get_list_items_text()
        
        
        assert inventory_list == []
        assert name_list == []
        assert structure_list == []
        assert cmp_list == []


    def test_home_page_online(self, driver):
        assert driver.current_url != ""


    def test_get_nav_bar(self, home_page):
        assert home_page.navbar() != None


    def test_substance_info_with_valid_casrn(self, driver, home_page):
        self.verify_valid_casrn(home_page, driver)
        

    def test_substance_info_with_invalid_casrn(self, home_page):
        self.verify_invalid_casrn(home_page)
        

    def test_substance_info_switch_info_between_2_valid_casrn(self, driver, home_page):
        self.verify_valid_casrn(home_page, driver)
        self.verify_invalid_casrn(home_page)




if __name__ == "__main__":
    pytest.main()