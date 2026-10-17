
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://priceoye.pk"
CARD_SELECTOR = ".productBox"


def scrape_priceoye(query):
    search_query = quote_plus(query.strip())
    url = f"{BASE_URL}/search?q={search_query}"

    options = webdriver.ChromeOptions()

    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/153.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)

        try:
            WebDriverWait(driver, 15).until(
                lambda d: d.find_elements(
                    By.CSS_SELECTOR,
                    CARD_SELECTOR
                )
            )
        except TimeoutException:
            return []

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        return [
            element.get_attribute("outerHTML")
            for element in elements
            if element.get_attribute("outerHTML")
        ]

    finally:
        driver.quit()
