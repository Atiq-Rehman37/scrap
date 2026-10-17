
import time
from urllib.parse import quote

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://www.aliexpress.com"

CARD_SELECTOR = (
    'a.search-card-item[href*="/item/"], '
    'a[class*="cards--card--"][href*="/item/"]'
)


def scrape_aliexpress(query):
    search_query = quote(query.strip().replace(" ", "-"))
    url = f"{BASE_URL}/w/wholesale-{search_query}.html"

    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1366,900")

    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)

        try:
            WebDriverWait(driver, 30).until(
                lambda d: len(
                    d.find_elements(
                        By.CSS_SELECTOR,
                        CARD_SELECTOR
                    )
                ) > 0
            )
        except TimeoutException:
            return []

        for _ in range(4):
            driver.execute_script(
                "window.scrollBy(0, 800);"
            )
            time.sleep(2)

        time.sleep(3)

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        return [
            element.get_attribute("outerHTML")
            for element in elements
        ]

    finally:
        driver.quit()
