
import os
import time
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://www.zappos.com"
CARD_SELECTOR = "article[data-style-id]"


def scrape_zappos(query="men shoes"):
    query = str(query or "").strip()

    if not query:
        return []

    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1400,900")
    options.add_argument("--disable-notifications")

    if os.getenv("ZAPPOS_HEADLESS", "0") == "1":
        options.add_argument("--headless=new")

    driver = None
    html_cards = []

    try:
        driver = webdriver.Chrome(options=options)

        url = (
            f"{BASE_URL}/search?"
            f"term={quote_plus(query)}"
        )

        print(f"[ZAPPOS] URL: {url}")

        driver.get(url)

        WebDriverWait(driver, 30).until(
            lambda d: len(
                d.find_elements(
                    By.CSS_SELECTOR,
                    CARD_SELECTOR
                )
            ) > 0
        )

        previous_count = 0

        for _ in range(5):
            driver.execute_script(
                "window.scrollTo(0, document.body.scrollHeight);"
            )

            time.sleep(1.5)

            current_count = len(
                driver.find_elements(
                    By.CSS_SELECTOR,
                    CARD_SELECTOR
                )
            )

            if current_count == previous_count:
                break

            previous_count = current_count

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        for element in elements:
            html = element.get_attribute("outerHTML")

            if html:
                html_cards.append(html)

        print(
            f"[ZAPPOS] HTML cards collected: "
            f"{len(html_cards)}"
        )

    except TimeoutException:
        print(
            "[ZAPPOS] Timed out waiting for product cards"
        )

    except Exception as error:
        print(f"[ZAPPOS] Scraping error: {error}")

    finally:
        if driver:
            driver.quit()

    return html_cards
