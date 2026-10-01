import re

from scraper.Amazon.scraper import scrape_amazon
from scraper.Amazon.parser import parse_product as parse_amazon_product

from scraper.Daraz.scraper import scrape_daraz
from scraper.Daraz.parser import parse_product as parse_daraz_product

from scraper.Priceoye.scraper import scrape_priceoye
from scraper.Priceoye.parser import parse_product as parse_priceoye_product

from database.product_repository import insert_products

# AI Recommendation
from ai.search_recommender import recommend_search_results


def search_product_controller(query):

    # =========================================================
    # AMAZON
    # =========================================================

    amazon_html = scrape_amazon(query)

    amazon_products = []

    for html in amazon_html:
        product = parse_amazon_product(html)

        if product:
            amazon_products.append(product)

    # =========================================================
    # DARAZ
    # =========================================================

    daraz_html = scrape_daraz(query)

    daraz_products = []

    for html in daraz_html:
        product = parse_daraz_product(html)

        if product:
            daraz_products.append(product)

    # =========================================================
    # PRICEOYE
    # =========================================================

    priceoye_html = scrape_priceoye(query)

    priceoye_products = []

    for html in priceoye_html:
        product = parse_priceoye_product(html)

        if product:
            priceoye_products.append(product)

    # =========================================================
    # COMBINE ALL STORE PRODUCTS
    # =========================================================

    products = (
        amazon_products
        + daraz_products
        + priceoye_products
    )

    # =========================================================
    # NORMALIZE / VALIDATE PRODUCTS
    # =========================================================

    clean_products = []

    for product in products:

        # -----------------------------------------------------
        # Make sure product is valid
        # -----------------------------------------------------

        if not product:
            continue

        # Skip product if any field is None
        if any(
            value is None
            for value in product.values()
        ):
            continue

        # -----------------------------------------------------
        # IMAGE VALIDATION
        # -----------------------------------------------------

        image_url = str(
            product.get(
                "image_url",
                ""
            )
        )

        if image_url.startswith(
            "data:image"
        ):
            continue

        # -----------------------------------------------------
        # PRICE NORMALIZATION
        # -----------------------------------------------------

        price_text = str(
            product["price"]
        )

        if product["store"] == "Daraz":

            # Example:
            # PKR 18,999
            #
            # becomes:
            # 18999

            price_number = re.sub(
                r"[^0-9]",
                "",
                price_text
            )

        else:

            # Amazon and PriceOye
            #
            # Keep decimal values.

            price_number = re.sub(
                r"[^0-9.]",
                "",
                price_text
            )

        if not price_number:
            continue

        try:
            product["price"] = float(
                price_number
            )
        except ValueError:
            continue

        # -----------------------------------------------------
        # REVIEW COUNT NORMALIZATION
        # -----------------------------------------------------

        reviews_text = str(
            product["reviews_count"]
        )

        reviews_number = re.sub(
            r"[^0-9]",
            "",
            reviews_text
        )

        if not reviews_number:
            continue

        try:
            product["reviews_count"] = int(
                reviews_number
            )
        except ValueError:
            continue

        # -----------------------------------------------------
        # RATING NORMALIZATION
        # -----------------------------------------------------

        try:
            product["rating"] = float(
                product["rating"]
            )
        except (
            ValueError,
            TypeError
        ):
            continue

        # -----------------------------------------------------
        # BASIC VALIDATION
        # -----------------------------------------------------

        if product["price"] <= 0:
            continue

        if (
            product["rating"] < 0
            or product["rating"] > 5
        ):
            continue

        if product["reviews_count"] < 0:
            continue

        # -----------------------------------------------------
        # ADD CLEAN PRODUCT
        # -----------------------------------------------------

        clean_products.append(
            product
        )

    # =========================================================
    # SAVE CLEAN PRODUCTS TO POSTGRESQL
    # =========================================================

    if clean_products:

        insert_products(
            clean_products
        )

    # =========================================================
    # AI RECOMMENDATION
    # =========================================================

    ai_result = {
        "product_type": None,
        "candidates_found": 0,
        "recommendations": [],
    }

    if clean_products:

        try:

            ai_result = (
                recommend_search_results(
                clean_products,
                query=query,
                top_n=10,
    )
)

        except Exception as error:

            # Do NOT break normal search if the AI module fails.
            print(
                "\nAI recommendation error:"
            )

            print(error)

    # =========================================================
    # DEBUG INFORMATION
    # =========================================================

    print(
        "\n================================"
    )

    print(
        "AI SEARCH RECOMMENDATION"
    )

    print(
        "================================"
    )

    print(
        f"Query: {query}"
    )

    print(
        f"Clean products: "
        f"{len(clean_products)}"
    )

    print(
        f"Detected product type: "
        f"{ai_result['product_type']}"
    )

    print(
        f"AI candidates: "
        f"{ai_result['candidates_found']}"
    )

    print(
        f"Recommendations returned: "
        f"{len(ai_result['recommendations'])}"
    )

    # =========================================================
    # API RESPONSE
    # =========================================================

    return {
        "query": query,

        # All normal search results
        "products_found": len(
            clean_products
        ),

        "products": clean_products,

        # AI information
        "ai": {
            "product_type": (
                ai_result[
                    "product_type"
                ]
            ),

            "candidates_found": (
                ai_result[
                    "candidates_found"
                ]
            ),

            "recommendations": (
                ai_result[
                    "recommendations"
                ]
            ),
        },
    }