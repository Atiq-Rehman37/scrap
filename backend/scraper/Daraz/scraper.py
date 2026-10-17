
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.common.by import By


BASE_URL = "https://www.daraz.pk"
CARD_SELECTOR = "div[data-qa-locator='product-item']"


def scrape_daraz(query):
    search_query = quote_plus(query.strip())
    url = f"{BASE_URL}/catalog/?q={search_query}"

    options = webdriver.ChromeOptions()

    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/153.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        products_html = []

        for element in elements:
            driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});",
                element
            )

            html = element.get_attribute("outerHTML")

            if html:
                products_html.append(html)

        return products_html

    finally:
        driver.quit()
