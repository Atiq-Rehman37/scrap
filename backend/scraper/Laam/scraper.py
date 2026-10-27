
import os
import re
import time
from urllib.parse import quote, urlparse

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://laam.com"
CATEGORY_BASE_URL = f"{BASE_URL}/nodes/"
SEARCH_BASE_URL = f"{BASE_URL}/search?search="

CARD_SELECTOR = ".product_card"

CATEGORY_MAP = {
    # Men's T-shirts
    "men t shirt": "men-t-shirt-515",
    "mens t shirt": "men-t-shirt-515",
    "men tshirt": "men-t-shirt-515",
    "mens tshirt": "men-t-shirt-515",
    "men t shirts": "men-t-shirt-515",
    "t shirt for men": "men-t-shirt-515",

    # Men's Shalwar Kameez
    "men shalwar kameez": "men-shalwar-kameez-63",
    "mens shalwar kameez": "men-shalwar-kameez-63",
    "shalwar kameez men": "men-shalwar-kameez-63",
    "shalwar qameez mens": "men-shalwar-kameez-63",
    "mens shalwar qameez": "men-shalwar-kameez-63",
    "shalwar qameez for men": "men-shalwar-kameez-63",

    # Women's Kurta Sets
    "women kurta set": "women-kurta-set-181",
    "womens kurta set": "women-kurta-set-181",
    "ladies kurta set": "women-kurta-set-181",
    "kurta set for women": "women-kurta-set-181",

    # Men's Formal Shoes
    "men formal shoes": "men-formal-shoes-87",
    "mens formal shoes": "men-formal-shoes-87",
    "formal shoes for men": "men-formal-shoes-87",
    "formal shoes men": "men-formal-shoes-87",
}


def normalize_query(query):
    query = str(query or "").lower().strip()

    query = re.sub(r"[-_]+", " ", query)
    query = re.sub(r"[^\w\s]", " ", query)
    query = re.sub(r"\s+", " ", query)

    return query.strip()


def build_laam_url(query):
    raw_query = str(query or "").strip()

    if not raw_query:
        return None

    # Accept full LAAM category URLs.
    if raw_query.startswith(("http://", "https://")):
        parsed = urlparse(raw_query)

        if (
            parsed.hostname in ("laam.com", "www.laam.com")
            and parsed.path.startswith("/nodes/")
        ):
            return f"{BASE_URL}{parsed.path}"

        return None

    # Accept category slugs directly.
    slug = raw_query.strip("/").lower()

    if re.fullmatch(
        r"[a-z0-9]+(?:-[a-z0-9]+)*-\d+",
        slug
    ):
        return (
            f"{CATEGORY_BASE_URL}"
            f"{quote(slug, safe='-')}"
        )

    normalized_query = normalize_query(raw_query)

    # Use known category if available.
    category_slug = CATEGORY_MAP.get(normalized_query)

    if category_slug:
        return f"{CATEGORY_BASE_URL}{category_slug}"

    # Otherwise use normal search.
    return f"{SEARCH_BASE_URL}{quote(raw_query)}"


def scroll_to_load_products(driver):
    max_scrolls = int(
        os.getenv("LAAM_MAX_SCROLLS", "4")
    )

    pause = float(
        os.getenv("LAAM_SCROLL_PAUSE", "1.5")
    )

    previous_count = 0

    for _ in range(max_scrolls):
        cards = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        current_count = len(cards)

        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight);"
        )

        time.sleep(pause)

        new_count = len(
            driver.find_elements(
                By.CSS_SELECTOR,
                CARD_SELECTOR
            )
        )

        if (
            new_count == current_count
            and current_count == previous_count
        ):
            break

        previous_count = current_count


def scrape_laam(query):
    url = build_laam_url(query)

    if not url:
        return []

    print(f"[LAAM] URL: {url}")

    options = webdriver.ChromeOptions()

    options.add_argument("--window-size=1366,900")
    options.add_argument("--disable-notifications")

    if os.getenv("LAAM_HEADLESS", "1") == "1":
        options.add_argument("--headless=new")

    driver = None
    products_html = []

    try:
        driver = webdriver.Chrome(options=options)

        driver.get(url)

        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, CARD_SELECTOR)
            )
        )

        scroll_to_load_products(driver)

        cards = driver.find_elements(
            By.CSS_SELECTOR,
            CARD_SELECTOR
        )

        print(
            f"[LAAM] Cards found: {len(cards)}"
        )

        for card in cards:
            try:
                # Prefer the surrounding product link.
                parent = driver.execute_script(
                    """
                    return arguments[0].closest('a');
                    """,
                    card
                )

                if parent:
                    html = parent.get_attribute(
                        "outerHTML"
                    )
                else:
                    html = card.get_attribute(
                        "outerHTML"
                    )

                if html:
                    products_html.append(html)

            except Exception as error:
                print(
                    f"[LAAM] Card extraction error: {error}"
                )

    except TimeoutException:
        print(
            "[LAAM] Timed out waiting for product cards"
        )

    except Exception as error:
        print(
            f"[LAAM] Scraping error: {error}"
        )

    finally:
        if driver:
            driver.quit()

    return products_html
