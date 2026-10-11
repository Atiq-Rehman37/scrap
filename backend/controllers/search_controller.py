
import re
import logging

# =========================================================
# SCRAPERS AND PARSERS
# =========================================================

from scraper.Amazon.scraper import scrape_amazon
from scraper.Amazon.parser import parse_product as parse_amazon_product

from scraper.Daraz.scraper import scrape_daraz
from scraper.Daraz.parser import parse_product as parse_daraz_product

from scraper.Priceoye.scraper import scrape_priceoye
from scraper.Priceoye.parser import parse_product as parse_priceoye_product

from scraper.Laam.scraper import scrape_laam
from scraper.Laam.parser import parse_laam_product

# =========================================================
# DATABASE AND AI
# =========================================================

from database.product_repository import insert_products
from ai.search_recommender import recommend_search_results
from matching.product_matcher import match_product


logger = logging.getLogger(__name__)


# =========================================================
# COLLECT STORE PRODUCTS
# =========================================================

def collect_store_products(store, query, scraper, parser):

    products = []

    try:
        html_cards = scraper(query)

        for html in html_cards:

            try:
                product = parser(html)

                if isinstance(product, dict):
                    products.append(product)

            except Exception:
                logger.exception(
                    "%s product parsing failed",
                    store
                )

    except Exception:
        logger.exception(
            "%s scraper failed",
            store
        )

    return products


# =========================================================
# NORMALIZE PRODUCTS
# =========================================================

def normalize_product(product):

    if not isinstance(product, dict):
        return None

    product = product.copy()

    required_fields = [
        "store",
        "title",
        "price",
        "rating",
        "reviews_count",
        "image_url",
        "product_url",
    ]

    for field in required_fields:
        if product.get(field) is None:
            return None

    if not str(product["title"]).strip():
        return None

    if not str(product["product_url"]).strip():
        return None

    image_url = str(product["image_url"]).strip()

    if (
        not image_url
        or image_url.startswith("data:image")
    ):
        return None

    # Price normalization
    price_text = str(product["price"])

    if str(product["store"]).lower() == "daraz":
        price_number = re.sub(
            r"[^0-9]",
            "",
            price_text
        )
    else:
        price_number = re.sub(
            r"[^0-9.]",
            "",
            price_text
        )

    if not price_number:
        return None

    try:
        product["price"] = float(price_number)
        product["rating"] = float(product["rating"])

        reviews_text = str(product["reviews_count"])

        reviews_number = re.sub(
            r"[^0-9]",
            "",
            reviews_text
        )

        if not reviews_number:
            return None

        product["reviews_count"] = int(
            reviews_number
        )

    except (ValueError, TypeError):
        return None

    if product["price"] <= 0:
        return None

    if not 0 <= product["rating"] <= 5:
        return None

    if product["reviews_count"] < 0:
        return None

    # Preserve missing availability as unknown
    product["availability"] = product.get(
        "availability"
    )

    product.setdefault("brand", None)

    product["image_url"] = image_url

    return product


# =========================================================
# FILTER IRRELEVANT LAAM PRODUCTS
# =========================================================

def filter_laam_products(products, query):

    filtered = []

    for product in products:

        title = product.get("title")

        if not title:
            continue

        try:
            match = match_product(
                query,
                title
            )

            # Exclude products identified as accessories
            # or different models.
            if match["match_type"] in {
                "accessory",
                "different_model"
            }:
                continue

            # Require at least some query relevance.
            if match["match_score"] <= 0:
                continue

            filtered.append(product)

        except Exception:
            logger.exception(
                "LAAM product matching failed"
            )

    return filtered


# =========================================================
# MAIN SEARCH CONTROLLER
# =========================================================

def search_product_controller(query):

    query = str(query or "").strip()

    if not query:
        return {
            "query": query,
            "products_found": 0,
            "products": [],
            "ai": {
                "product_type": None,
                "candidates_found": 0,
                "recommendations": [],
            },
        }

    # -----------------------------------------------------
    # AMAZON
    # -----------------------------------------------------

    amazon_products = collect_store_products(
        "Amazon",
        query,
        scrape_amazon,
        parse_amazon_product
    )

    # -----------------------------------------------------
    # DARAZ
    # -----------------------------------------------------

    daraz_products = collect_store_products(
        "Daraz",
        query,
        scrape_daraz,
        parse_daraz_product
    )

    # -----------------------------------------------------
    # PRICEOYE
    # -----------------------------------------------------

    priceoye_products = collect_store_products(
        "PriceOye",
        query,
        scrape_priceoye,
        parse_priceoye_product
    )

    # -----------------------------------------------------
    # LAAM
    # -----------------------------------------------------

    laam_products = collect_store_products(
        "LAAM",
        query,
        scrape_laam,
        parse_laam_product
    )

    laam_products = filter_laam_products(
        laam_products,
        query
    )

    # -----------------------------------------------------
    # COMBINE PRODUCTS
    # -----------------------------------------------------

    all_products = (
        amazon_products
        + daraz_products
        + priceoye_products
        + laam_products
    )

    # -----------------------------------------------------
    # NORMALIZE AND REMOVE DUPLICATES
    # -----------------------------------------------------

    clean_products = []
    seen_products = set()

    for product in all_products:

        clean_product = normalize_product(
            product
        )

        if clean_product is None:
            continue

        unique_key = (
            str(clean_product["store"]).lower(),
            str(clean_product["product_url"]).strip()
        )

        if unique_key in seen_products:
            continue

        seen_products.add(unique_key)
        clean_products.append(clean_product)

    # -----------------------------------------------------
    # SAVE TO POSTGRESQL
    # -----------------------------------------------------

    if clean_products:

        try:
            insert_products(clean_products)

        except Exception:
            logger.exception(
                "PostgreSQL insertion failed"
            )

    # -----------------------------------------------------
    # AI RECOMMENDATIONS
    # -----------------------------------------------------

    ai_result = {
        "product_type": None,
        "candidates_found": 0,
        "recommendations": [],
    }

    if clean_products:

        try:
            result = recommend_search_results(
                clean_products,
                query=query,
                top_n=10
            )

            if isinstance(result, dict):
                ai_result.update(result)

        except Exception:
            logger.exception(
                "AI recommendation failed"
            )

    # -----------------------------------------------------
    # API RESPONSE
    # -----------------------------------------------------

    return {
        "query": query,
        "products_found": len(clean_products),
        "products": clean_products,
        "ai": {
            "product_type": ai_result.get(
                "product_type"
            ),
            "candidates_found": ai_result.get(
                "candidates_found", 0
            ),
            "recommendations": ai_result.get(
                "recommendations", []
            ),
        },
    }
