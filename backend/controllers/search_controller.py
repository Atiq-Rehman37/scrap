
import logging
import math
import re
import time

from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit

from scraper.Amazon.scraper import scrape_amazon
from scraper.Amazon.parser import parse_product as parse_amazon_product

from scraper.Daraz.scraper import scrape_daraz
from scraper.Daraz.parser import parse_product as parse_daraz_product

from scraper.Priceoye.scraper import scrape_priceoye
from scraper.Priceoye.parser import parse_product as parse_priceoye_product

from scraper.Laam.scraper import scrape_laam
from scraper.Laam.parser import parse_laam_product

from scraper.Zappos.scraper import scrape_zappos
from scraper.Zappos.parser import parse_zappos_products

from scraper.Banggood.scraper import scrape_banggood
from scraper.Banggood.parser import parse_banggood

from scraper.Nordstrom.scraper import scrape_nordstrom
from scraper.Nordstrom.parser import parse_nordstrom_products

from scraper.Flipkart.scraper import scrape_flipkart
from scraper.Flipkart.parser import parse_flipkart_products

from scraper.Joom.scraper import scrape_joom
from scraper.Joom.parser import parse_joom_products

from scraper.AliExpress.scraper import scrape_aliexpress
from scraper.AliExpress.parser import parse_aliexpress_products

from database.product_repository import insert_products
from ai.search_recommender import recommend_search_results
from matching.product_matcher import match_product


logger = logging.getLogger(__name__)

DEBUG = True

# Run only two Selenium browsers simultaneously.
MAX_WORKERS = 2

# Choose one store, a subset, or all stores.
# TEST_STORE takes precedence when it is not None.
TEST_STORE = None
TEST_STORES = None

# After successful testing: TEST_STORES = None


STORE_CONFIGS = [
    ("Amazon", scrape_amazon, parse_amazon_product, False),
    ("Daraz", scrape_daraz, parse_daraz_product, False),
    ("PriceOye", scrape_priceoye, parse_priceoye_product, False),
    ("LAAM", scrape_laam, parse_laam_product, False),
    ("Zappos", scrape_zappos, parse_zappos_products, True),
    ("Banggood", scrape_banggood, parse_banggood, True),
    ("Nordstrom", scrape_nordstrom, parse_nordstrom_products, True),
    ("Flipkart", scrape_flipkart, parse_flipkart_products, True),
    ("Joom", scrape_joom, parse_joom_products, True),
    ("AliExpress", scrape_aliexpress, parse_aliexpress_products, True),
]


# Stores available for each user-selected product category.
STORE_CATEGORIES = {
    "Amazon": ["electronics", "clothing"],
    "Daraz": ["electronics", "clothing"],
    "PriceOye": ["electronics"],
    "LAAM": ["clothing"],
    "Zappos": ["clothing"],
    "Banggood": ["electronics"],
    "Nordstrom": ["clothing"],
    "Flipkart": ["electronics", "clothing"],
    "Joom": ["electronics", "clothing"],
    "AliExpress": ["electronics", "clothing"],
}

SUPPORTED_CATEGORIES = {"electronics", "clothing"}


def debug_print(*args):
    if DEBUG:
        print("[DEBUG]", *args, flush=True)


def collect_store_products(store, query, scraper, parser, batch_parser=False):
    try:
        debug_print(f"{store}: scraping started")

        html_cards = scraper(query)

        if not html_cards:
            debug_print(f"{store}: 0 HTML cards")
            return []

        debug_print(f"{store}: HTML cards = {len(html_cards)}")

        if batch_parser:
            results = parser(html_cards)

            if not isinstance(results, list):
                debug_print(f"{store}: invalid batch parser result")
                return []

            products = [
                item for item in results
                if isinstance(item, dict)
            ]

        else:
            products = []

            for index, html in enumerate(html_cards):
                try:
                    result = parser(html)

                    if isinstance(result, dict):
                        products.append(result)

                    elif isinstance(result, list):
                        products.extend(
                            item for item in result
                            if isinstance(item, dict)
                        )

                except Exception:
                    logger.exception(
                        "%s: card %s parsing failed",
                        store,
                        index
                    )

        debug_print(
            f"{store}: parsed products = {len(products)}"
        )

        if products:
            debug_print(
                f"{store}: first parsed product =",
                products[0]
            )

        return products

    except Exception:
        logger.exception(
            "%s: scraping pipeline failed",
            store
        )
        return []


def parse_price(value):
    if value is None or isinstance(value, bool):
        return None

    if isinstance(value, (int, float, Decimal)):
        try:
            number = float(value)
            return number if math.isfinite(number) else None
        except (ValueError, OverflowError):
            return None

    match = re.search(
        r"\d[\d,]*(?:\.\d+)?",
        str(value).strip()
    )

    if not match:
        return None

    try:
        number = float(
            match.group().replace(",", "")
        )

        return number if math.isfinite(number) else None

    except ValueError:
        return None


def parse_rating(value):
    if value is None or isinstance(value, bool):
        return None

    match = re.search(
        r"\d+(?:\.\d+)?",
        str(value).strip()
    )

    if not match:
        return None

    try:
        rating = float(match.group())

        return (
            rating
            if math.isfinite(rating) and 0 <= rating <= 5
            else None
        )

    except ValueError:
        return None


def parse_reviews(value):
    if value is None or isinstance(value, bool):
        return None

    text = str(value).strip()

    if text.startswith("(") and text.endswith(")"):
        text = text[1:-1].strip()

    match = re.fullmatch(
        r"(\d[\d,]*(?:\.\d+)?)\s*([KkMm]?)",
        text
    )

    if not match:
        return None

    try:
        number = Decimal(
            match.group(1).replace(",", "")
        )

        suffix = match.group(2).lower()

        if not suffix and number != number.to_integral_value():
            return None

        result = number * {
            "": 1,
            "k": 1000,
            "m": 1000000
        }[suffix]

        return int(result) if result >= 0 else None

    except (InvalidOperation, ValueError, OverflowError):
        return None


def is_valid_url(value):
    if not isinstance(value, str):
        return False

    try:
        parsed = urlsplit(value.strip())

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
        )

    except ValueError:
        return False


def normalize_product(product):
    if not isinstance(product, dict):
        debug_print("Rejected: invalid product object")
        return None

    product = product.copy()

    required_fields = [
        "store",
        "title",
        "brand",
        "price",
        "rating",
        "reviews_count",
        "product_url",
        "image_url",
        "availability"
    ]

    for field in required_fields:
        value = product.get(field)

        if value is None:
            debug_print(
                f"Rejected: missing {field} |",
                product.get("title")
            )
            return None

        if isinstance(value, str) and not value.strip():
            debug_print(
                f"Rejected: empty {field} |",
                product.get("title")
            )
            return None

    price = parse_price(product["price"])
    rating = parse_rating(product["rating"])
    reviews_count = parse_reviews(
        product["reviews_count"]
    )

    if price is None or price <= 0:
        debug_print(
            "Rejected: invalid price |",
            product.get("title")
        )
        return None

    if rating is None:
        debug_print(
            "Rejected: invalid rating |",
            product.get("title")
        )
        return None

    if reviews_count is None:
        debug_print(
            "Rejected: invalid reviews |",
            product.get("title"),
            product.get("reviews_count")
        )
        return None

    product_url = str(
        product["product_url"]
    ).strip()

    image_url = str(
        product["image_url"]
    ).strip()

    if not is_valid_url(product_url):
        debug_print(
            "Rejected: invalid product URL |",
            product.get("title")
        )
        return None

    if not is_valid_url(image_url):
        debug_print(
            "Rejected: invalid image URL |",
            product.get("title")
        )
        return None

    product["store"] = str(product["store"]).strip()
    product["title"] = str(product["title"]).strip()
    product["brand"] = str(product["brand"]).strip()

    product["price"] = price
    product["rating"] = rating
    product["reviews_count"] = reviews_count

    product["product_url"] = product_url
    product["image_url"] = image_url

    # Preserve the original availability label.
    # It is not necessarily verified.
    product["availability"] = str(
        product["availability"]
    ).strip()

    return product


def filter_laam_products(products, query):
    filtered = []

    for product in products:
        title = product.get("title")

        if not title:
            continue

        try:
            match = match_product(query, title)

            if match.get("match_type") in {
                "accessory",
                "different_model"
            }:
                continue

            if match.get("match_score", 0) <= 0:
                continue

            filtered.append(product)

        except Exception:
            logger.exception(
                "LAAM product matching failed"
            )

    return filtered


# Start conservatively; adjust after inspecting false positives/negatives.
MIN_RELEVANCE_SCORE = 0.35


def filter_relevant_products(products, query):
    relevant = []
    rejected = 0

    for product in products:
        title = (
            product.get("title", "")
            if isinstance(product, dict)
            else ""
        )

        try:
            match = match_product(query, title)

        except Exception:
            logger.exception(
                "Product relevance matching failed for: %s",
                title
            )
            rejected += 1
            continue

        match_type = match.get("match_type")
        score = float(
            match.get("match_score") or 0
        )

        if (
            match_type in {
                "accessory",
                "different_model",
                "irrelevant"
            }
            or score < MIN_RELEVANCE_SCORE
        ):
            rejected += 1

            debug_print(
                f"Irrelevant: {match_type} ({score:.2f}) | {title}"
            )

            continue

        # Keep DB/API schema unchanged.
        relevant.append(product)

    debug_print(
        f"RELEVANCE FILTER: kept={len(relevant)}, rejected={rejected}"
    )

    return relevant


def search_product_controller(query, category):
    query = str(query or "").strip()

    ai_result = {
        "product_type": None,
        "candidates_found": 0,
        "recommendations": []
    }

    if not query:
        return {
            "query": query,
            "category": category,
            "products_found": 0,
            "products": [],
            "ai": ai_result
        }

    debug_print("=" * 55)
    debug_print("SEARCH QUERY:", query)
    debug_print("=" * 55)

    # Normalize and validate the category received from the frontend.
    category = str(category or "").strip().lower()

    if category not in SUPPORTED_CATEGORIES:
        return {
            "query": query,
            "category": category,
            "products_found": 0,
            "products": [],
            "error": (
                "Invalid category. Supported categories are: "
                + ", ".join(sorted(SUPPORTED_CATEGORIES))
            ),
            "ai": ai_result
        }

    # TEST_STORE takes priority for manual single-store testing.
    if TEST_STORE is not None:
        selected = [
            config for config in STORE_CONFIGS
            if config[0] == TEST_STORE
        ]

    else:
        selected = [
            config for config in STORE_CONFIGS
            if category in STORE_CATEGORIES.get(config[0], [])
            and (
                TEST_STORES is None
                or config[0] in TEST_STORES
            )
        ]

    debug_print("SELECTED CATEGORY:", category)

    debug_print(
        "SELECTED STORES:",
        ", ".join(item[0] for item in selected) or "none"
    )

    # ---------------------------------------------------------
    # PARALLEL SCRAPING
    # ---------------------------------------------------------

    all_products = []

    scraping_start_time = time.perf_counter()

    # Store results by their original STORE_CONFIGS position.
    # This preserves the original store order.
    store_results = {}

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:

        futures = {
            executor.submit(
                collect_store_products,
                store,
                query,
                scraper,
                parser,
                batch_parser
            ): (index, store)

            for index, (
                store,
                scraper,
                parser,
                batch_parser
            ) in enumerate(selected)
        }

        for future in as_completed(futures):
            index, store = futures[future]

            try:
                products = future.result()

                store_results[index] = products

                debug_print(
                    f"{store}: completed with {len(products)} products"
                )

            except Exception:
                logger.exception(
                    "%s: parallel execution failed",
                    store
                )

                store_results[index] = []

    scraping_time = (
        time.perf_counter() - scraping_start_time
    )

    # Combine results in the original store order.
    for index in range(len(selected)):
        all_products.extend(
            store_results.get(index, [])
        )

    debug_print(
        f"TOTAL SCRAPING TIME: {scraping_time:.2f} seconds"
    )

    debug_print(
        "TOTAL PARSED PRODUCTS:",
        len(all_products)
    )

    # ---------------------------------------------------------
    # PRODUCT RELEVANCE FILTERING
    # ---------------------------------------------------------

    relevant_products = filter_relevant_products(
        all_products,
        query
    )

    # ---------------------------------------------------------
    # NORMALIZATION AND DUPLICATE REMOVAL
    # ---------------------------------------------------------

    clean_products = []

    seen_products = set()

    rejected_count = 0
    duplicate_count = 0

    for product in relevant_products:
        clean_product = normalize_product(product)

        if clean_product is None:
            rejected_count += 1
            continue

        unique_key = (
            clean_product["store"].lower(),
            clean_product["product_url"]
        )

        if unique_key in seen_products:
            duplicate_count += 1
            continue

        seen_products.add(unique_key)

        clean_products.append(clean_product)

    debug_print("-" * 55)

    debug_print(
        "PARSED PRODUCTS:",
        len(all_products)
    )

    debug_print(
        "REJECTED PRODUCTS:",
        rejected_count
    )

    debug_print(
        "DUPLICATE PRODUCTS:",
        duplicate_count
    )

    debug_print(
        "CLEAN PRODUCTS:",
        len(clean_products)
    )

    debug_print("-" * 55)

    # ---------------------------------------------------------
    # DATABASE INSERTION AND AI RECOMMENDATIONS
    # ---------------------------------------------------------

    if clean_products:

        try:
            debug_print(
                "PostgreSQL insertion started"
            )

            insert_products(clean_products)

            debug_print(
                "PostgreSQL insertion completed"
            )

        except Exception:
            logger.exception(
                "PostgreSQL insertion failed"
            )

        try:
            debug_print(
                "AI recommendation started"
            )

            result = recommend_search_results(
                clean_products,
                query=query,
                top_n=10
            )

            if isinstance(result, dict):
                ai_result.update(result)

            debug_print(
                "AI recommendation completed"
            )

        except Exception:
            logger.exception(
                "AI recommendation failed"
            )

    else:
        debug_print(
            "No clean products available for database or AI"
        )

    # ---------------------------------------------------------
    # API RESPONSE
    # ---------------------------------------------------------

    return {
        "query": query,
        "category": category,
        "products_found": len(clean_products),
        "products": clean_products,
        "ai": {
            "product_type": ai_result.get("product_type"),
            "candidates_found": ai_result.get(
                "candidates_found",
                0
            ),
            "recommendations": ai_result.get(
                "recommendations",
                []
            ),
        },
    }
