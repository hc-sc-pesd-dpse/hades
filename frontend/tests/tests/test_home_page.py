import time

import pytest

import frontend.tests.utils.ES_queries as db
from common import config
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
        time.sleep(1)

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


    def verify_nonexistent_casrn(self, home_page):
        home_page.enter_casrn("50-00-1")
        inventory_list = home_page.inventory_accordion().get_list_items_text()
        name_list =      home_page.names_accordion().get_list_items_text()
        structure_list = home_page.structure_accordion().get_list_items_text()
        cmp_list =       home_page.cmp_accordion().get_list_items_text()
        
        
        assert inventory_list == []
        assert name_list == []
        assert structure_list == []
        assert cmp_list == []


    def verify_empty_casrn(self, home_page, driver):
        home_page.enter_casrn(" ")
        time.sleep(1)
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


    def test_all_accordions_exist(self, home_page):
        assert home_page.inventory_accordion() is not None
        assert home_page.names_accordion() is not None
        assert home_page.structure_accordion() is not None
        assert home_page.cmp_accordion() is not None


    def test_substance_info_with_valid_casrn(self, driver, home_page):
        self.verify_valid_casrn(home_page, driver)
        

    def test_substance_info_with_invalid_casrn(self, home_page):
        self.verify_invalid_casrn(home_page)


    def test_substance_info_with_nonexistent_casrn(self, home_page):
        self.verify_nonexistent_casrn(home_page)


    def test_substance_info_with_empty_casrn(self, driver, home_page):
        self.verify_empty_casrn(home_page, driver)
        

    def test_substance_info_switch_info_between_2_valid_casrn(self, driver, home_page):
        self.verify_valid_casrn(home_page, driver)
        self.verify_invalid_casrn(home_page)
        self.verify_valid_casrn(home_page, driver)


    def test_substance_info_switch_info_between_2_valid_casrn_2(self, driver, home_page):
        self.verify_valid_casrn(home_page, driver)
        self.verify_empty_casrn(home_page, driver)
        self.verify_valid_casrn(home_page, driver)


    @pytest.mark.parametrize("casrn", [
        "     ",
        "\t",
        "\n"
    ])
    def test_whitespace_casrn(self, home_page, casrn):
        home_page.enter_casrn(casrn)

        assert home_page.inventory_accordion().get_list_items_text() == []
        assert home_page.names_accordion().get_list_items_text() == []
        assert home_page.structure_accordion().get_list_items_text() == []
        assert home_page.cmp_accordion().get_list_items_text() == []


    def test_names_accordion_expand_collapse(self, home_page):
        accordion = home_page.names_accordion() # Preset names accordion opens when loaded
        assert accordion.is_expanded()

        accordion.expand_accordion()
        assert accordion.is_expanded()

        accordion.collapse_accordion()
        assert not accordion.is_expanded()


    def test_substance_info_cmp_not_exists_status(self, driver, home_page):

        home_page.enter_casrn("9007-49-2")
        driver.implicitly_wait(2)

        cmp_accordion = home_page.cmp_accordion()
        cmp_status = cmp_accordion.get_inner_span_text()

        assert "No records of CMP status" in cmp_status


    def test_substance_image_menu_options_with_valid_casrn(self, driver, home_page):
        expected_options = ["GC", "CompTox", "PubChem"]

        home_page.enter_casrn("50-00-0")
        image = home_page.substance_image()
        time.sleep(1)

        menu = home_page.substance_image_menu()
        options = menu.get_menu_items()

        assert image.is_displayed
        assert options == expected_options


    def test_substance_image_menu_options_with_invalid_casrn(self, driver, home_page):
        expected_options = [] # Clear options

        home_page.enter_casrn("50-0-0")
        time.sleep(1)

        menu = home_page.substance_image_menu()
        options = menu.get_menu_items()

        assert options == expected_options


    def test_substance_image_menu_options_with_empty_casrn(self, driver, home_page):
        expected_options = [] # Clear options

        home_page.enter_casrn("")
        #time.sleep(1)

        menu = home_page.substance_image_menu()
        options = menu.get_menu_items()

        assert options == expected_options


    def test_empty_substance_image_menu_options_with_valid_casrn(self, driver, home_page):
        expected_options = ["CompTox"]

        home_page.enter_casrn("123-45-5")
        time.sleep(1)

        menu = home_page.substance_image_menu()
        options = menu.get_menu_items()

        assert options == expected_options


    def test_substance_image_menu_options_with_valid_casrn_2(self, driver, home_page):
        expected_options = ["GC", "PubChem"] 

        home_page.enter_casrn("85169-15-9")
        time.sleep(1)

        menu = home_page.substance_image_menu()
        options = menu.get_menu_items()

        assert options == expected_options


    def verify_substance_image(self, driver, home_page, casrn, src="GC"):

        if src == "GC": # Preset GC 
            src = "DSL" # API's DSL inventory = GC

        image = home_page.substance_image()
        
        # Verify the image source
        image_src = image.get_attribute("src")
        expected_src = f"{config.CMP_INVENTORY_URL}inventory/{src}/casrn/{casrn}/image"

        assert image_src == expected_src 

        # Verify the image successfully loaded 
        loaded = driver.execute_script("return arguments[0].naturalWidth > 0;", image)
        assert loaded == True   


    def test_substance_image_with_valid_casrn_at_start(self, driver, home_page):
        casrn = "50-00-0"

        home_page.enter_casrn(casrn)
        time.sleep(1)

          
        self.verify_substance_image(driver, home_page, casrn, "GC")


    def test_substance_image_with_valid_casrn_and_switch_image(self, driver, home_page):
        casrn = "50-00-0"

        home_page.enter_casrn(casrn)
        time.sleep(1)

        self.verify_substance_image(driver, home_page, casrn, "GC")

        home_page.select_substance_image_source("CompTox")
        time.sleep(0.5)
        self.verify_substance_image(driver, home_page, casrn, "CompTox")

        home_page.select_substance_image_source("PubChem")
        time.sleep(0.5)
        self.verify_substance_image(driver, home_page, casrn, "PubChem")

        home_page.select_substance_image_source("GC")
        time.sleep(0.5)
        self.verify_substance_image(driver, home_page, casrn, "GC")


    def test_substance_image_with_valid_casrn_at_start_2(self, driver, home_page):
        casrn = "123-45-5"

        home_page.enter_casrn(casrn)
        time.sleep(1)

        self.verify_substance_image(driver, home_page, casrn, "CompTox")


    def test_substance_image_after_switching_substances(self, driver, home_page):
        casrn = "50-00-0"
        
        home_page.enter_casrn(casrn)
        time.sleep(1)

        self.verify_substance_image(driver, home_page, casrn, "GC")

        casrn = "123-45-5"
        
        home_page.enter_casrn(casrn)
        time.sleep(1)

        self.verify_substance_image(driver, home_page, casrn, "CompTox")


    @pytest.mark.parametrize("casrn", [
        "50-00-0",
        "9007-49-2"
    ])
    def test_substance_year_barchart_load(self, home_page, casrn):

        home_page.enter_casrn(casrn)
        time.sleep(1)

        year_barchart = home_page.year_barchart()
        years = year_barchart.get_x_axis_data()
        counts = year_barchart.get_y_axis_data()

        year_counts = db.get_related_documents_year_count(casrn)
        expected_years = list(year_counts.keys())
        expected_counts = list(year_counts.values())


        assert years == expected_years
        assert counts == expected_counts


    def test_year_barchart_updates_when_substance_changes(self, home_page):
        home_page.enter_casrn("50-00-0")

        year_barchart = home_page.year_barchart()
        years_a = year_barchart.get_x_axis_data()


        home_page.enter_casrn("9007-49-2")
        time.sleep(2) # Wait for update

        year_barchart = home_page.year_barchart()
        years_b = year_barchart.get_x_axis_data()
        assert years_b == list(
            db.get_related_documents_year_count("9007-49-2").keys()
        )


    @pytest.mark.parametrize("casrn", [
            "50-00-0",
            "9007-49-2"
        ])
    def test_substance_ner_barchart_load(self, home_page, casrn):
        home_page.enter_casrn(casrn)
        time.sleep(1)

        ner_barchart = home_page.ner_barchart()
        ner_labels = ner_barchart.get_x_axis_data()
        counts = ner_barchart.get_y_axis_data()

        ner_counts = db.get_related_documents_ner_count(casrn)
        expected_labels = list(ner_counts.keys())
        expected_counts = list(ner_counts.values())

        assert ner_labels == expected_labels
        assert counts == expected_counts


    @pytest.mark.parametrize("casrn", [
        "123-45-5"
    ])
    def test_barcharts_no_article_substance(self, home_page, casrn):
        home_page.enter_casrn(casrn)
        time.sleep(1)

        year_barchart = home_page.year_barchart()
        ner_barchart = home_page.ner_barchart()
        year_data = year_barchart.get_data()
        ner_data = ner_barchart.get_data()

        assert year_data == []
        assert ner_data == []


    @pytest.mark.parametrize("casrn", [
        "50-00-0",
    ])
    def test_span_text_dropdown_with_valid_casrn(self, home_page, casrn):
        home_page.enter_casrn(casrn)
        time.sleep(4)

        dropdown = home_page.span_text_dropdown()
        items = dropdown.get_menu_items()

        expected_types = db.get_presentable_unique_span_types_of_related_articles(casrn)

        assert items == expected_types


    @pytest.mark.parametrize("casrn", [
        "50-00-0"
    ])
    def test_span_text_barchart_with_valid_casrn(self, home_page, casrn):
        home_page.enter_casrn(casrn)
        time.sleep(4)

        dropdown = home_page.span_text_dropdown()
        items = dropdown.get_menu_items()

        for item in items:
            dropdown.select_option(item)
            time.sleep(0.5)

            graph = home_page.label_barchart()
            label_x_data = graph.get_x_axis_data()
            label_y_data = graph.get_y_axis_data()

            ner_label = item.replace(" ", "_").upper()
            expected_stats = db.get_casrn_related_articles_span_stats(casrn, ner_label)
            
            expected_x = [item[0] for item in expected_stats]
            expected_y = [item[1] for item in expected_stats]

            assert expected_x == label_x_data
            assert expected_y == label_y_data


    @pytest.mark.parametrize("casrn", [
        "50-00-0"
    ])
    def test_article_table_with_valid_casrn(self, home_page, casrn):
        # TODO: Check article table displays the data correctly.
        
        table = home_page.document_table()
        data = table.get_presenting_data_text()

        


if __name__ == "__main__":
    pytest.main()