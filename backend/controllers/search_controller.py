
import logging
import re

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

from database.product_repository import insert_products
from ai.search_recommender import recommend_search_results
from matching.product_matcher import match_product


logger = logging.getLogger(__name__)


STORE_CONFIGS = [
    ("Amazon", scrape_amazon, parse_amazon_product, False),
    ("Daraz", scrape_daraz, parse_daraz_product, False),
    ("PriceOye", scrape_priceoye, parse_priceoye_product, False),
    ("LAAM", scrape_laam, parse_laam_product, False),
    ("Zappos", scrape_zappos, parse_zappos_products, True),
    ("Banggood", scrape_banggood, parse_banggood, True),
]


def collect_store_products(store, query, scraper, parser, batch_parser=False):
    try:
        html_cards = scraper(query)

        if not html_cards:
            return []

        if batch_parser:
            products = parser(html_cards)

            if not isinstance(products, list):
                return []

            return [
                product
                for product in products
                if isinstance(product, dict)
            ]

        products = []

        for html in html_cards:
            try:
                product = parser(html)

                if isinstance(product, dict):
                    products.append(product)

                elif isinstance(product, list):
                    products.extend(
                        item for item in product
                        if isinstance(item, dict)
                    )

            except Exception:
                logger.exception(
                    "%s product parsing failed",
                    store
                )

        return products

    except Exception:
        logger.exception(
            "%s scraping pipeline failed",
            store
        )
        return []


def parse_price(value):
    if value is None:
        return None

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()

    match = re.search(
        r"[\d,]+(?:\.\d+)?",
        text
    )

    if not match:
        return None

    try:
        return float(
            match.group().replace(",", "")
        )
    except ValueError:
        return None


def parse_rating(value):
    if value is None or str(value).strip() == "":
        return None

    match = re.search(
        r"\d+(?:\.\d+)?",
        str(value)
    )

    if not match:
        return None

    try:
        rating = float(match.group())

        return rating if 0 <= rating <= 5 else None

    except ValueError:
        return None


def parse_reviews(value):
    if value is None or str(value).strip() == "":
        return None

    text = str(value).replace(",", "").strip()

    match = re.search(
        r"\d+",
        text
    )

    if not match:
        return None

    return int(match.group())


def normalize_product(product):
    if not isinstance(product, dict):
        return None

    product = product.copy()

    required_fields = [
        "store",
        "title",
        "price",
        "product_url",
        "image_url"
    ]

    for field in required_fields:
        if not product.get(field):
            return None

    image_url = str(product["image_url"]).strip()

    if (
        not image_url
        or image_url.startswith("data:image")
    ):
        return None

    price = parse_price(product["price"])

    if price is None or price <= 0:
        return None

    product["store"] = str(product["store"]).strip()
    product["title"] = str(product["title"]).strip()
    product["product_url"] = str(product["product_url"]).strip()
    product["image_url"] = image_url

    product["price"] = price
    product["rating"] = parse_rating(product.get("rating"))
    product["reviews_count"] = parse_reviews(
        product.get("reviews_count")
    )

    product["brand"] = product.get("brand")
    product["availability"] = "available"

    return product


def filter_laam_products(products, query):
    filtered = []

    for product in products:
        title = product.get("title")

        if not title:
            continue

        try:
            match = match_product(query, title)

            if match["match_type"] in {
                "accessory",
                "different_model"
            }:
                continue

            if match["match_score"] <= 0:
                continue

            filtered.append(product)

        except Exception:
            logger.exception(
                "LAAM product matching failed"
            )

    return filtered


def search_product_controller(query):
    query = str(query or "").strip()

    ai_result = {
        "product_type": None,
        "candidates_found": 0,
        "recommendations": []
    }

    if not query:
        return {
            "query": query,
            "products_found": 0,
            "products": [],
            "ai": ai_result
        }

    all_products = []

    for store, scraper, parser, batch_parser in STORE_CONFIGS:
        products = collect_store_products(
            store,
            query,
            scraper,
            parser,
            batch_parser
        )

        if store == "LAAM":
            products = filter_laam_products(
                products,
                query
            )

        all_products.extend(products)

    clean_products = []
    seen_products = set()

    for product in all_products:
        clean_product = normalize_product(product)

        if clean_product is None:
            continue

        unique_key = (
            clean_product["store"].lower(),
            clean_product["product_url"]
        )

        if unique_key in seen_products:
            continue

        seen_products.add(unique_key)
        clean_products.append(clean_product)

    if clean_products:
        try:
            insert_products(clean_products)

        except Exception:
            logger.exception(
                "PostgreSQL insertion failed"
            )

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

    return {
        "query": query,
        "products_found": len(clean_products),
        "products": clean_products,
        "ai": {
            "product_type": ai_result.get("product_type"),
            "candidates_found": ai_result.get(
                "candidates_found", 0
            ),
            "recommendations": ai_result.get(
                "recommendations", []
            )
        }
    }
