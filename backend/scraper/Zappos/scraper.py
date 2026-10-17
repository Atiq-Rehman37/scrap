
import time
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://www.zappos.com"
CARD_SELECTOR = "article[data-style-id]"


def scrape_zappos(query="men shoes"):
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1400,900")

    driver = webdriver.Chrome(options=options)

    try:
        url = f"{BASE_URL}/search?term={quote_plus(query.strip())}"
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

        for _ in range(5):
            driver.execute_script(
                "window.scrollBy(0, 900);"
            )
            time.sleep(2)

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        html_cards = [
            element.get_attribute("outerHTML")
            for element in elements
        ]

        return [
            html for html in html_cards if html
        ]

    finally:
        driver.quit()
