from selenium import webdriver
from selenium.webdriver.common.by import By
from urllib.parse import quote_plus
import time


def scrape_amazon(query):

    search_query = quote_plus(query)

    url = f"https://www.amazon.sg/s?k={search_query}&crid=1XK5MV5CX2KRZ&sprefix=leno%2Caps%2C822&ref=nb_sb_ss_ts-doa-p_1_4"

    options = webdriver.ChromeOptions()

    # Use a normal browser user-agent
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/153.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)

    try:

        driver.get(url)

        # time.sleep(3)

        elements = driver.find_elements(
            By.CLASS_NAME,
            "puis-card-container"
        )

        print(f"Found {len(elements)} products")

        products_html = []

        for element in elements:

            html = element.get_attribute("outerHTML")

            products_html.append(html)

        return products_html

    finally:

        driver.quit()