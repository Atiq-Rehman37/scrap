
import time
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://www.banggood.com"
CARD_SELECTOR = "div.p-wrap"


def scrape_banggood(query):
    options = webdriver.ChromeOptions()
    options.page_load_strategy = "eager"
    options.add_argument("--window-size=1400,900")

    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(35)

    try:
        url = f"{BASE_URL}/search/{quote_plus(query.strip())}.html"

        try:
            driver.get(url)
        except TimeoutException:
            pass

        try:
            WebDriverWait(driver, 30).until(
                lambda d: d.find_elements(
                    By.CSS_SELECTOR,
                    CARD_SELECTOR
                )
            )
        except TimeoutException:
            return []

        for _ in range(4):
            driver.execute_script(
                "window.scrollBy(0, 800);"
            )
            time.sleep(2)

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        products_html = []

        for element in elements:
            html = element.get_attribute("outerHTML")

            if html:
                products_html.append(html)

        return products_html

    finally:
        driver.quit()
