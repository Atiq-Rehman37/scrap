
import time
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://www.flipkart.com"

LAPTOP_SELECTOR = "a.k7wcnx"
CLOTHING_CONTAINER = ".lvJbLV.col-12-12"
CLOTHING_LINK = "a.atJtCj"


def scrape_flipkart(query):
    query = str(query or "").strip()

    if not query:
        return []

    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1366,900")

    driver = webdriver.Chrome(options=options)

    try:
        url = f"{BASE_URL}/search?q={quote_plus(query)}"
        driver.get(url)

        try:
            WebDriverWait(driver, 30).until(
                lambda d: (
                    d.find_elements(
                        By.CSS_SELECTOR,
                        LAPTOP_SELECTOR
                    )
                    or d.find_elements(
                        By.CSS_SELECTOR,
                        CLOTHING_LINK
                    )
                )
            )
        except TimeoutException:
            return []

        for _ in range(4):
            driver.execute_script(
                "window.scrollBy(0, 800);"
            )
            time.sleep(2)

        laptop_cards = driver.find_elements(
            By.CSS_SELECTOR,
            LAPTOP_SELECTOR
        )

        if laptop_cards:
            return [
                html
                for element in laptop_cards
                if (html := element.get_attribute("outerHTML"))
            ]

        containers = driver.find_elements(
            By.CSS_SELECTOR,
            CLOTHING_CONTAINER
        )

        html_containers = []

        for container in containers:
            if not container.find_elements(
                By.CSS_SELECTOR,
                CLOTHING_LINK
            ):
                continue

            html = container.get_attribute("outerHTML")

            if html:
                html_containers.append(html)

        return html_containers

    finally:
        driver.quit()
