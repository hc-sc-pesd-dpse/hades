import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from frontend.app_settings import BASE_URL


@pytest.fixture
def base_url():
    return f"http://localhost:8050{BASE_URL}"

@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    #options.set_capability("goog:loggingPrefs", {"browser": "ALL"})

    browser = webdriver.Edge(options=options)
    yield browser

    browser.close()

