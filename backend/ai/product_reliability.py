
import re
from statistics import median


# 1. Review Evidence Check
def check_review_evidence(reviews_count):
    """Check how much review evidence a product has."""

    if reviews_count is None:
        return "Unknown"

    try:
        reviews_count = int(reviews_count)
    except (ValueError, TypeError):
        return "Unknown"

    if reviews_count < 0:
        return "Unknown"
    elif reviews_count < 10:
        return "Limited"
    elif reviews_count < 50:
        return "Moderate"
    else:
        return "Strong"


# 2. Price Anomaly Check
def check_price_anomaly(product_price, comparable_prices):
    """
    Detect unusually low prices compared with
    listings of the same product model.
    """

    try:
        product_price = float(product_price)
    except (ValueError, TypeError):
        return "Unknown"

    if not (0 < product_price < float("inf")):
        return "Unknown"

    valid_prices = []

    for price in comparable_prices or []:
        try:
            price = float(price)
            if 0 < price < float("inf"):
                valid_prices.append(price)
        except (ValueError, TypeError):
            continue

    if len(valid_prices) < 3:
        return "Insufficient Data"

    median_price = median(valid_prices)
    price_ratio = product_price / median_price

    if price_ratio < 0.5:
        return "Unusually Low"

    return "Normal"


# 3. Listing Consistency Check
def check_listing_consistency(title, product_url):
    """
    Check for conflicting Samsung Galaxy Watch
    model numbers in title and URL.
    """

    if not title or not product_url:
        return "Unknown"

    title = str(title).lower()
    product_url = str(product_url).lower()

    pattern = r"galaxy[-\s]*watch[-\s]*(\d+)"

    title_match = re.search(pattern, title)
    url_match = re.search(pattern, product_url)

    if not title_match or not url_match:
        return "Unknown"

    if title_match.group(1) != url_match.group(1):
        return "Needs Verification"

    return "Consistent"


# 4. Combined Product Reliability Assessment
def assess_product_reliability(product, comparable_prices=None):
    """
    Combine review evidence, price anomaly,
    and listing consistency checks.
    """

    review_evidence = check_review_evidence(
        product.get("reviews_count")
    )

    price_anomaly = check_price_anomaly(
        product.get("price"),
        comparable_prices
    )

    listing_consistency = check_listing_consistency(
        product.get("title"),
        product.get("product_url")
    )

    needs_verification = (
        review_evidence == "Limited"
        or price_anomaly == "Unusually Low"
        or listing_consistency == "Needs Verification"
    )

    reliability_status = (
        "Needs Verification"
        if needs_verification
        else "No Issues Flagged"
    )

    return {
        "review_evidence": review_evidence,
        "price_anomaly": price_anomaly,
        "listing_consistency": listing_consistency,
        "reliability_status": reliability_status
    }


# 5. Testing
if __name__ == "__main__":

    print("=== Review Evidence Test ===")
    print(check_review_evidence(4))
    print(check_review_evidence(25))
    print(check_review_evidence(4200))

    print("\n=== Price Anomaly Test ===")
    prices = [7999, 44399, 67899]

    print(check_price_anomaly(7999, prices))
    print(check_price_anomaly(44399, prices))

    print("\n=== Listing Consistency Test ===")

    print(check_listing_consistency(
        "Samsung Galaxy Watch 7 Classic",
        "https://example.com/samsung-galaxy-watch-6-classic"
    ))

    print(check_listing_consistency(
        "Samsung Galaxy Watch 6 Classic",
        "https://example.com/samsung-galaxy-watch-6-classic"
    ))

    print("\n=== Combined Reliability Test ===")

    product = {
        "title": "Samsung Galaxy Watch 7 Classic",
        "price": 7999,
        "reviews_count": 4,
        "product_url": (
            "https://example.com/"
            "samsung-galaxy-watch-6-classic"
        )
    }

    result = assess_product_reliability(
        product,
        comparable_prices=[7999, 44399, 67899]
    )

    for key, value in result.items():
        print(f"{key}: {value}")
