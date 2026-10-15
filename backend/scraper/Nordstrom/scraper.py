
import time
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


CARD_SELECTOR = ".IZSr3.oDseh.pKJIK.Rar3z"


def scrape_nordstrom(query):

    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1366,900")

    driver = webdriver.Chrome(options=options)

    try:
        url = (
            "https://www.nordstrom.com/sr"
            "?keyword=" + quote_plus(query)
        )

        print("[NORDSTROM] Opening:", url)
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
            print("[NORDSTROM] No product cards found")
            print("[NORDSTROM] Page title:", driver.title)
            input("Press Enter to close Chrome...")
            return []

        # Scroll to load more products
        for _ in range(4):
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

        from pathlib import Path

        Path("nordstrom_sample.html").write_text(  html_cards[0], encoding="utf-8" )

        print(
            "[NORDSTROM] Product cards found:",
            len(html_cards)
        )

        return html_cards

    finally:
        driver.quit()


if __name__ == "__main__":

    cards = scrape_nordstrom("women shoes")

    print("[NORDSTROM] Total HTML cards:", len(cards))
