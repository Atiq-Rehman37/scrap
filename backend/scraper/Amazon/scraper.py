
from selenium import webdriver
from selenium.webdriver.common.by import By
from urllib.parse import quote_plus


def scrape_amazon(query):
    search_query = quote_plus(query)
    url = f"https://www.amazon.sg/s?k={search_query}"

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
            By.CLASS_NAME,
            "puis-card-container"
        )

        products_html = [
            element.get_attribute("outerHTML")
            for element in elements
        ]

        return products_html

    finally:
        driver.quit()
