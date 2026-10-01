from selenium import webdriver
from selenium.webdriver.common.by import By
from urllib.parse import quote_plus
import time


def scrape_daraz(query):
    search_query = quote_plus(query)

    url = f"https://www.daraz.pk/catalog/?q={search_query}"

    options = webdriver.ChromeOptions()

    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/153.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)

        # time.sleep(3) 

        print(f"Opened Daraz search: {query}")

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            "div[data-qa-locator='product-item']"
        )

        print(f"Found {len(elements)} Daraz products")

        products_html = []

        for index, element in enumerate(elements):

            # Scroll product into view
            driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});",
                element
            )

            # Wait for lazy-loaded image
            # time.sleep(1)

            # Get updated HTML
            html = element.get_attribute("outerHTML")

            products_html.append(html)

            print(f"Processed Daraz product {index + 1}")

        return products_html

    finally:
        driver.quit()