from bs4 import BeautifulSoup
from urllib.parse import urljoin


BASE_URL = "https://www.daraz.pk"


def parse_product(html):
    soup = BeautifulSoup(html, "html.parser")

    # Store
    store = "Daraz"

    # Title
    title = None

    title_element = soup.select_one(".RfADt a")

    if title_element:
        title = title_element.get_text(" ", strip=True)

    # Brand
    brand = " ".join(title.split()[:2]) if title else None

    # Price
    price = None

    price_element = soup.select_one(".ooOxS")

    if price_element:
        price = price_element.get_text(" ", strip=True)

    # Rating
    rating = None

    rating_container = soup.select_one(".mdmmT._32vUv")

    if rating_container:
     filled_stars = rating_container.select("i.Dy1nx")
     rating = len(filled_stars)

    # Reviews Count
    reviews_count = None

    reviews_element = soup.select_one(".qzqFw")

    if reviews_element:
        reviews_text = reviews_element.get_text(
            " ",
            strip=True
        )

        reviews_count = (
            reviews_text
            .replace("(", "")
            .replace(")", "")
        )

    # Product URL
    product_url = None

    if title_element and title_element.get("href"):
        product_url = urljoin(
            BASE_URL,
            title_element["href"]
        )

    # Image URL
    image_url = None

    image_element = soup.select_one(
        ".picture-wrapper img"
    )

    if image_element:
        image_url = image_element.get("src")

    # Availability
    availability = None

    if availability is None:
        availability = "Available"

    return {
        "store": store,
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews_count,
        "product_url": product_url,
        "image_url": image_url,
        "availability": availability
    }