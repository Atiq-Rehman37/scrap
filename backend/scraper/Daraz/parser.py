
from urllib.parse import urljoin

from bs4 import BeautifulSoup


BASE_URL = "https://www.daraz.pk"


def parse_product(html):
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.select_one(".RfADt a")

    title = (
        title_element.get_text(" ", strip=True)
        if title_element
        else None
    )

    brand = " ".join(title.split()[:2]) if title else None

    price_element = soup.select_one(".ooOxS")

    price = (
        price_element.get_text(" ", strip=True)
        if price_element
        else None
    )

    rating = None
    rating_container = soup.select_one(".mdmmT._32vUv")

    if rating_container:
        filled_stars = rating_container.select("i.Dy1nx")
        rating = len(filled_stars)

    reviews_count = None
    reviews_element = soup.select_one(".qzqFw")

    if reviews_element:
        reviews_count = (
            reviews_element.get_text(" ", strip=True)
            .replace("(", "")
            .replace(")", "")
        )

    product_url = None

    if title_element and title_element.get("href"):
        product_url = urljoin(
            BASE_URL,
            title_element["href"]
        )

    image_element = soup.select_one(
        ".picture-wrapper img"
    )

    image_url = (
        image_element.get("src")
        if image_element
        else None
    )

    return {
        "store": "Daraz",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews_count,
        "product_url": product_url,
        "image_url": image_url,
        "availability": "available"
    }
