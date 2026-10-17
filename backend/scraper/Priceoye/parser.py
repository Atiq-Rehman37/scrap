
from urllib.parse import urljoin

from bs4 import BeautifulSoup


BASE_URL = "https://priceoye.pk"


def parse_product(html):
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.select_one(".p-title")

    title = (
        title_element.get_text(" ", strip=True)
        if title_element
        else None
    )

    product_box = soup.select_one(".productBox")

    brand = (
        product_box.get("data-brand")
        if product_box
        else None
    )

    price_element = soup.select_one(".price-box")

    price = (
        price_element.get_text(" ", strip=True)
        if price_element
        else None
    )

    rating_element = soup.select_one(
        ".user-rating-content .h6"
    )

    rating = (
        rating_element.get_text(" ", strip=True)
        if rating_element
        else None
    )

    reviews_element = soup.select_one(
        ".user-rating-content .rating-h7"
    )

    reviews_count = (
        reviews_element.get_text(" ", strip=True)
        if reviews_element
        else None
    )

    product_link = soup.select_one("a.product-card")

    product_url = (
        urljoin(BASE_URL, product_link.get("href"))
        if product_link and product_link.get("href")
        else None
    )

    image_element = soup.select_one(
        ".image-box amp-img.product-thumbnail"
    )

    image_url = (
        urljoin(BASE_URL, image_element.get("src"))
        if image_element and image_element.get("src")
        else None
    )

    return {
        "store": "PriceOye",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews_count,
        "product_url": product_url,
        "image_url": image_url,
        "availability": "available"
    }
