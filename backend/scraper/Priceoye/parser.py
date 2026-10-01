from bs4 import BeautifulSoup


def parse_product(html):

    soup = BeautifulSoup(html, "html.parser")

    # Store
    store = "PriceOye"

    # Title
    title = None

    title_element = soup.select_one(".p-title")

    if title_element:
        title = title_element.get_text(" ", strip=True)

    # Brand
    brand = None

    product_box = soup.select_one(".productBox")

    if product_box:
        brand = product_box.get("data-brand")

    # Price
    price = None

    price_element = soup.select_one(".price-box")

    if price_element:
        price = price_element.get_text(" ", strip=True)

    # Rating
    rating = None

    rating_element = soup.select_one(".user-rating-content .h6")

    if rating_element:
        rating = rating_element.get_text(" ", strip=True)

    # Reviews count
    reviews_count = None

    reviews_element = soup.select_one(".user-rating-content .rating-h7")

    if reviews_element:
        reviews_count = reviews_element.get_text(" ", strip=True)

    # Product URL
    product_url = None

    product_link = soup.select_one("a.product-card")

    if product_link:
        product_url = product_link.get("href")

    # Image URL
    image_url = None

    image_element = soup.select_one(
        ".image-box amp-img.product-thumbnail"
    )

    if image_element:
        image_url = image_element.get("src")

    # Availability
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