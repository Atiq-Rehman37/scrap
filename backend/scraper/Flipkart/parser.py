
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from urllib.parse import (
    urljoin,
    urlsplit,
    urlunsplit,
    parse_qs,
    urlencode
)

from bs4 import BeautifulSoup


BASE_URL = "https://www.flipkart.com"

# Fixed development rate; update when required.
INR_TO_PKR = Decimal("3.10")


def get_text(element):
    return (
        element.get_text(" ", strip=True)
        if element else None
    )


def convert_price_to_pkr(price_text):
    if not price_text:
        return None

    match = re.search(
        r"₹\s*([\d,]+(?:\.\d+)?)",
        str(price_text)
    )

    if not match:
        return None

    try:
        amount = Decimal(
            match.group(1).replace(",", "")
        )

        if amount <= 0:
            return None

        return int(
            (amount * INR_TO_PKR).quantize(
                Decimal("1"),
                rounding=ROUND_HALF_UP
            )
        )

    except InvalidOperation:
        return None


def clean_url(href):
    if not href:
        return None

    parts = urlsplit(urljoin(BASE_URL, href))

    if parts.scheme not in ("http", "https"):
        return None

    if not parts.netloc:
        return None

    params = parse_qs(parts.query)
    pid = params.get("pid", [])

    query = (
        urlencode({"pid": pid[0]})
        if pid else ""
    )

    return urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        query,
        ""
    ))


def get_image(card, selectors):
    for selector in selectors:
        image = card.select_one(selector)

        if not image:
            continue

        src = (
            image.get("src")
            or image.get("data-src")
            or image.get("data-original")
        )

        if src:
            return urljoin(BASE_URL, src)

    return None


def get_rating(card):
    element = card.select_one(".MKiFS6")

    if not element:
        return None

    match = re.search(
        r"\d+(?:\.\d+)?",
        get_text(element) or ""
    )

    if not match:
        return None

    rating = float(match.group())

    return rating if 0 <= rating <= 5 else None


def get_reviews_count(card):
    element = card.select_one(".PvbNMB")

    if not element:
        return None

    text = get_text(element) or ""

    match = re.search(
        r"([\d,]+)\s+Reviews?",
        text,
        re.IGNORECASE
    )

    if not match:
        return None

    return int(
        match.group(1).replace(",", "")
    )


def parse_laptop(card):
    title = get_text(
        card.select_one(".RG5Slk, h2")
    )

    brand = (
        title.split()[0]
        if title else None
    )

    price = convert_price_to_pkr(
        get_text(card.select_one(".hZ3P6w"))
    )

    image_url = get_image(
        card,
        [
            "img.UCc1lI",
            "img[src*='flixcart.com']",
            "img[data-src*='flixcart.com']"
        ]
    )

    return {
        "store": "Flipkart",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": get_rating(card),
        "reviews_count": get_reviews_count(card),
        "product_url": clean_url(card.get("href")),
        "image_url": image_url,
        "availability": "available"
    }


def parse_clothing(card):
    brand = get_text(
        card.select_one(".Fo1I0b")
    )

    title_element = card.select_one("a.atJtCj")

    title = None

    if title_element:
        title = (
            title_element.get("title")
            or get_text(title_element)
        )

    if title and brand:
        if not title.lower().startswith(brand.lower()):
            title = f"{brand} {title}"

    price = convert_price_to_pkr(
        get_text(card.select_one(".hZ3P6w"))
    )

    image_url = get_image(
        card,
        [
            "a.CIaYa1 img.MZeksS",
            "a.CIaYa1 img"
        ]
    )

    href = (
        title_element.get("href")
        if title_element else None
    )

    return {
        "store": "Flipkart",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": None,
        "reviews_count": None,
        "product_url": clean_url(href),
        "image_url": image_url,
        "availability": "available"
    }


def parse_flipkart_products(html_cards):
    products = []
    seen_urls = set()

    for html in html_cards:
        try:
            soup = BeautifulSoup(
                html,
                "html.parser"
            )

            root = soup.find()

            if root is None:
                continue

            candidates = []

            # Laptop HTML can itself be the anchor.
            if (
                root.name == "a"
                and "k7wcnx" in root.get("class", [])
            ):
                candidates.append(
                    parse_laptop(root)
                )

            else:
                laptop_cards = soup.select(
                    "a.k7wcnx"
                )

                if laptop_cards:
                    candidates.extend(
                        parse_laptop(card)
                        for card in laptop_cards
                    )

                else:
                    clothing_cards = soup.select(
                        ".bLCLBY.nr15la"
                    )

                    if (
                        "bLCLBY" in root.get("class", [])
                        and "nr15la" in root.get("class", [])
                    ):
                        clothing_cards.insert(0, root)

                    candidates.extend(
                        parse_clothing(card)
                        for card in clothing_cards
                    )

            for product in candidates:
                if not all([
                    product.get("title"),
                    product.get("brand"),
                    product.get("price") is not None,
                    product.get("product_url"),
                    product.get("image_url")
                ]):
                    continue

                url = product["product_url"]

                if url in seen_urls:
                    continue

                seen_urls.add(url)
                products.append(product)

        except Exception:
            continue

    return products
