
import os
import re
from urllib.parse import quote

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://laam.com"
CATEGORY_BASE_URL = f"{BASE_URL}/nodes/"
SEARCH_BASE_URL = f"{BASE_URL}/search?search="


# Known LAAM category slugs
CATEGORY_MAP = {
    "men t shirt": "men-t-shirt-515",
    "mens t shirt": "men-t-shirt-515",
    "men tshirt": "men-t-shirt-515",
    "mens tshirt": "men-t-shirt-515",
    "men t shirts": "men-t-shirt-515",
    "t shirt for men": "men-t-shirt-515",

    "men shalwar kameez": "men-shalwar-kameez-63",
    "mens shalwar kameez": "men-shalwar-kameez-63",
    "shalwar kameez men": "men-shalwar-kameez-63",
    "shalwar qameez mens": "men-shalwar-kameez-63",
    "mens shalwar qameez": "men-shalwar-kameez-63",
    "shalwar qameez for men": "men-shalwar-kameez-63",

    "women kurta set": "women-kurta-set-181",
    "womens kurta set": "women-kurta-set-181",
    "ladies kurta set": "women-kurta-set-181",
    "kurta set for women": "women-kurta-set-181",
}


def normalize_query(query):
    """
    Normalize user search text for category matching.
    """
    query = str(query or "").lower().strip()

    query = re.sub(r"[-_]+", " ", query)
    query = re.sub(r"[^\w\s]", " ", query)
    query = re.sub(r"\s+", " ", query)

    return query.strip()


def build_laam_url(query):
    """
    Use a known category URL when available.
    Otherwise use LAAM's normal search URL.
    """
    normalized_query = normalize_query(query)

    if not normalized_query:
        return None

    # Support direct category slugs such as men-t-shirt-515
    slug = str(query).strip().strip("/")

    if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*-\d+", slug.lower()):
        return f"{CATEGORY_BASE_URL}{quote(slug.lower(), safe='-')}"

    # Look for a mapped category
    category_slug = CATEGORY_MAP.get(normalized_query)

    if category_slug:
        return f"{CATEGORY_BASE_URL}{category_slug}"

    # Fallback for all other user queries
    return f"{SEARCH_BASE_URL}{quote(str(query).strip())}"


def scrape_laam(query):
    """
    Scrape LAAM product cards for a search query.

    Returns a list of HTML strings compatible
    with the existing LAAM parser.
    """
    url = build_laam_url(query)

    if not url:
        print("[LAAM] Empty search query")
        return []

    options = webdriver.ChromeOptions()

    options.add_argument("--window-size=1366,900")
    options.add_argument("--disable-notifications")

    if os.getenv("LAAM_HEADLESS", "1") == "1":
        options.add_argument("--headless=new")

    driver = None
    products_html = []

    try:
        driver = webdriver.Chrome(options=options)

        print(f"[LAAM] Query: {query}")
        print(f"[LAAM] Opening: {url}")

        driver.get(url)

        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".product_card")
            )
        )

        cards = driver.find_elements(
            By.CSS_SELECTOR,
            ".product_card"
        )

        print(f"[LAAM] Found {len(cards)} cards")

        for card in cards:
            try:
                parent = card.find_element(
                    By.XPATH,
                    "./ancestor::a[1]"
                )

                html = parent.get_attribute("outerHTML")

                if html:
                    products_html.append(html)

            except Exception:
                continue

        print(
            f"[LAAM] Collected {len(products_html)} cards"
        )

    except TimeoutException:
        print(
            "[LAAM] Timeout waiting for product cards"
        )

    except Exception as error:
        print(f"[LAAM] Error: {error}")

    finally:
        if driver:
            driver.quit()

    return products_html
