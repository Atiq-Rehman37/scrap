
import os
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
    query = str(query or "").strip()

    if not query:
        return []

    search_query = quote(
        query.replace(" ", "-"),
        safe=""
    )

    url = (
        f"{BASE_URL}/w/"
        f"wholesale-{search_query}.html"
    )

    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1366,900")

    driver = webdriver.Chrome(options=options)

    try:
        print(f"[ALIEXPRESS] Opening: {url}")

        driver.get(url)

        try:
            WebDriverWait(driver, 30).until(
                lambda d: d.find_elements(
                    By.CSS_SELECTOR,
                    CARD_SELECTOR
                )
            )

        except TimeoutException:
            print("[ALIEXPRESS] No product cards found")
            return []

        # Scroll to load more products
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

        html_cards = []

        for element in elements:
            html = element.get_attribute("outerHTML")

            if html:
                html_cards.append(html)

        print(
            f"[ALIEXPRESS] HTML cards collected: "
            f"{len(html_cards)}"
        )

        # Save first card for debugging
        if html_cards:
            debug_dir = os.path.join(
                os.path.dirname(__file__),
                "debug"
            )

            os.makedirs(
                debug_dir,
                exist_ok=True
            )

            debug_file = os.path.join(
                debug_dir,
                "aliexpress_debug.html"
            )

            with open(
                debug_file,
                "w",
                encoding="utf-8"
            ) as file:
                file.write(html_cards[0])

            print(
                "[ALIEXPRESS] First product HTML "
                f"saved to: {debug_file}"
            )

        return html_cards

    finally:
        driver.quit()
