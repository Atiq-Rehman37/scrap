
import time
from urllib.parse import quote

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://www.joom.com/en"
CARD_SELECTOR = 'a[class*="productInner___"]'


def scrape_joom(query="chargers"):
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1400,900")

    driver = webdriver.Chrome(options=options)

    try:
        url = f"{BASE_URL}/search/q.{quote(query.strip())}"
        print("[JOOM] Opening:", url)

        driver.get(url)

        try:
            WebDriverWait(driver, 30).until(
                lambda d: d.find_elements(
                    By.CSS_SELECTOR,
                    CARD_SELECTOR
                )
            )
        except TimeoutException:
            print("[JOOM] No product cards found")
            return []

        for _ in range(5):
            driver.execute_script(
                "window.scrollBy(0, 800);"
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

        print("[JOOM] HTML cards:", len(html_cards))

        return html_cards

    finally:
        driver.quit()


if __name__ == "__main__":
    cards = scrape_joom("chargers")
    print("[JOOM] Collected:", len(cards))
