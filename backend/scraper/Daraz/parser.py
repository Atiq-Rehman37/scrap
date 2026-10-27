
import re
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup


BASE_URL = "https://www.daraz.pk"


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_text(element):
    if element is None:
        return None

    text = element.get_text(" ", strip=True)

    return re.sub(r"\s+", " ", text).strip() or None


def clean_url(url):
    if not url:
        return None

    full_url = urljoin(BASE_URL, url)
    parts = urlsplit(full_url)

    if parts.scheme not in ("http", "https"):
        return None

    return urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        "",
        ""
    ))


# ==========================================
# TITLE
# ==========================================

def extract_title(soup):
    return get_text(
        soup.select_one(".RfADt a")
    )


# ==========================================
# BRAND
# ==========================================

def extract_brand(title):
    if not title:
        return None

    # Fallback based on title.
    # Not necessarily the verified brand.
    return " ".join(title.split()[:2])


# ==========================================
# PRICE
# ==========================================

def extract_price(soup):
    element = soup.select_one(".ooOxS")

    text = get_text(element)

    if not text:
        return None

    match = re.search(
        r"(?:Rs\.?|PKR)\s*"
        r"([\d,]+(?:\.\d{1,2})?)",
        text,
        re.IGNORECASE
    )

    if not match:
        return None

    try:
        price = float(
            match.group(1).replace(",", "")
        )

        return price if price > 0 else None

    except ValueError:
        return None


# ==========================================
# RATING - STAR COUNTING
# ==========================================

def extract_rating(soup):
    rating_container = soup.select_one(
        ".mdmmT._32vUv"
    )

    if not rating_container:
        return None

    filled_stars = rating_container.select(
        "i.Dy1nx"
    )

    if not filled_stars:
        return None

    rating = len(filled_stars)

    if 1 <= rating <= 5:
        return rating

    return None


# ==========================================
# REVIEWS
# ==========================================

def extract_reviews(soup):
    element = soup.select_one(".qzqFw")

    text = get_text(element)

    if not text:
        return None

    match = re.fullmatch(
        r"\(?\s*"
        r"(\d[\d,]*(?:\.\d+)?)"
        r"\s*([KkMm]?)"
        r"\s*\)?",
        text
    )

    if not match:
        return None

    return text


# ==========================================
# PRODUCT URL
# ==========================================

def extract_product_url(soup):
    element = soup.select_one(".RfADt a")

    if not element:
        return None

    return clean_url(
        element.get("href")
    )


# ==========================================
# PRODUCT IMAGE
# ==========================================

def extract_image(soup):
    image_element = soup.select_one(
        ".picture-wrapper img"
    )

    if not image_element:
        return None

    image_url = (
        image_element.get("src")
        or image_element.get("data-src")
    )

    if not image_url:
        return None

    return urljoin(
        BASE_URL,
        image_url
    )


# ==========================================
# MAIN PARSER
# ==========================================

def parse_product(html):
    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    title = extract_title(soup)

    return {
        "store": "Daraz",
        "title": title,
        "brand": extract_brand(title),
        "price": extract_price(soup),
        "rating": extract_rating(soup),
        "reviews_count": extract_reviews(soup),
        "product_url": extract_product_url(soup),
        "image_url": extract_image(soup),
        "availability": "available"
    }
