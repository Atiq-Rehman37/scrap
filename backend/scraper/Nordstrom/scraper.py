
import time
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


CARD_SELECTOR = ".IZSr3.oDseh.pKJIK.Rar3z"
BASE_URL = "https://www.nordstrom.com"


def scrape_nordstrom(query):
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1366,900")

    driver = webdriver.Chrome(options=options)

    try:
        url = f"{BASE_URL}/sr?keyword={quote_plus(query.strip())}"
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

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        return [
            html
            for element in elements
            if (html := element.get_attribute("outerHTML"))
        ]

    finally:
        driver.quit()
