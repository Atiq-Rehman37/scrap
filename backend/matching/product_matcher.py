
"""Context-aware product relevance matching for PriceWise.

Keeps:
    match_product(query, product_title)
    -> {"match_type": ..., "match_score": ...}

Requires matching.query_analyzer.
"""

import re
from difflib import SequenceMatcher

from matching.query_analyzer import (
    analyze_query,
    normalize_text,
    extract_model_tokens,
)


DEVICE_TERMS = (
    r"\bsmart\s*watch(?:es)?\b",
    r"\bfitness\s*tracker\b",
    r"\bactivity\s*tracker\b",
    r"\bsmart\s*band\b",
    r"\bgalaxy\s*(?:watch|fit)\s*\d*\b",
    r"\bapple\s*watch\b",
    r"\bredmi\s*watch\b",
    r"\bpixel\s*watch\b",
    r"\bhuawei\s*watch\b",
    r"\bgarmin\b.*\b(?:vivoactive|venu|forerunner|fenix)\b",
    r"\b(?:vivoactive|scanwatch|amazfit|fitbit\s*(?:versa|sense))\b",
    r"\bcubitt\s+terra\b",
    r"\bcmf\s+watch\b",
)

NON_SMART_WATCH = (
    r"\bsmartwool\b",
    r"\bsocks?\b",
    r"\b(?:analog|quartz|mechanical|automatic)\s+(?:wrist\s*)?watch\b",
)

ACCESSORY_ITEM = (
    r"\b(?:screen\s*)?protector\b",
    r"\btempered\s*glass\b",
    r"\b(?:replacement|spare)\s+(?:watch\s*)?(?:strap|band|case|cover|charger)\b",
    r"\b(?:watch\s*)?(?:strap|straps|watchband|watchbands)\s+(?:for|compatible\s+with)\b",
    r"\b(?:case|cover|bumper|shell)\s+for\s+(?:apple|galaxy|smart|pixel|redmi|watch)\b",
    r"\b(?:charging\s+dock|watch\s+charger)\b",
    r"\b(?:apple|galaxy|smart|pixel)\s+watch\s+(?:strap|band|watchband|case|cover|protector)\s*$",
    r"\b(?:watch\s*)?(?:strap|watchband|screen\s*protector)\s*$",
    r"\b(?:silicone|leather|protective|clear|phone)\s+case\s*$",

    # Additional charger and battery detection
    r"\b(?:wireless\s+)?charger\s+pad\b",
    r"\b(?:charging|charger)\s+(?:wireless\s+)?(?:pad|cable|station)\b",
    r"\b(?:watch|smartwatch)\s+(?:battery|batteries)\b",
    r"\b(?:replacement|spare|new)\s+battery\s+for\b",
    r"\bbattery\s+for\s+.*\bwatch\b",

    # Accessories advertised as compatible with watches
    r"\b(?:charging|charger)\s+.*\b(?:pad|cable|dock)\b",
    r"\b(?:watch\s*)?(?:strap|watchband|band|case|cover)\s+for\s+.*\bwatch\b",
)


BRAND_ALIASES = {
    "samsung": ("samsung",),
    "apple": ("apple",),
    "xiaomi": ("xiaomi", "redmi"),
    "huawei": ("huawei",),
    "google": ("google", "pixel"),
    "garmin": ("garmin",),
    "fitbit": ("fitbit",),
    "amazfit": ("amazfit",),
    "cmf": ("cmf",),
    "oneplus": ("oneplus", "one plus"),
    "realme": ("realme",),
    "oppo": ("oppo",),
    "vivo": ("vivo",),
    "honor": ("honor",),
    "motorola": ("motorola", "moto"),
    "lenovo": ("lenovo",),
    "hp": ("hp", "hewlett packard"),
    "dell": ("dell",),
    "asus": ("asus",),
    "acer": ("acer",),
}


def _text(value):
    text = normalize_text(str(value or "")).lower()

    text = re.sub(
        r"\bsmart\s+watch(?:es)?\b",
        "smartwatch",
        text,
    )

    return re.sub(r"\s+", " ", text).strip()


def _has(text, patterns):
    return any(
        re.search(pattern, text, flags=re.I)
        for pattern in patterns
    )


def _contains_phrase(text, phrase):
    return bool(
        re.search(
            r"(?<!\w)" + re.escape(phrase) + r"(?!\w)",
            text,
        )
    )


def _detect_brand(text):
    for brand, aliases in BRAND_ALIASES.items():
        if any(
            _contains_phrase(text, alias)
            for alias in aliases
        ):
            return brand

    return None


def _is_watch_query(text):
    return _has(text, DEVICE_TERMS) or text in {
        "smartwatch",
        "smart watch",
        "smartwatches",
        "samsung watch",
        "galaxy watch",
        "watch",
    }


def is_accessory(title):
    text = _text(title)

    if _has(text, ACCESSORY_ITEM):
        return True

    return bool(
        re.search(
            r"\b(?:strap|watchband|band|case|cover)\s+for\s+.*\bwatch\b",
            text,
        )
    )


def _result(match_type, score):
    return {
        "match_type": match_type,
        "match_score": round(
            max(0.0, min(1.0, score)),
            4,
        ),
    }


def _is_compatibility_mention(text, brand):
    """Check whether the requested brand is mentioned as compatible."""

    aliases = BRAND_ALIASES.get(brand, (brand,))

    for alias in aliases:
        pattern = (
            r"\b(?:compatible\s+with|works\s+with|"
            r"for|supports?)\s+"
            r"(?:\w+\s+){0,3}"
            + re.escape(alias)
            + r"\b"
        )

        if re.search(pattern, text):
            return True

    return False


def match_product(query, product_title):
    """Classify product relevance and return a 0..1 matching score."""

    q = _text(query)
    t = _text(product_title)

    if not q or not t:
        return _result("irrelevant", 0.0)

    q_tokens = set(q.split())
    t_tokens = set(t.split())

    overlap = len(q_tokens & t_tokens) / len(q_tokens)

    similarity = SequenceMatcher(
        None,
        q,
        t,
    ).ratio()

    score = min(
        1.0,
        0.75 * overlap
        + 0.25 * similarity
        + (0.15 if q in t else 0),
    )

    # 1. Reject accessories when searching for the main product.
    if is_accessory(product_title) and not is_accessory(query):
        return _result(
            "accessory",
            min(score, 0.30),
        )

    # 2. Smartwatch category relevance.
    if _is_watch_query(q):

        if _has(t, NON_SMART_WATCH):
            return _result(
                "irrelevant",
                min(score, 0.20),
            )

        if not _has(t, DEVICE_TERMS):
            return _result(
                "irrelevant",
                min(score, 0.20),
            )

        score = max(score, 0.75)

    # 3. Shoe category relevance.
    elif re.search(
        r"\b(?:shoes?|sneakers?|trainers?)\b",
        q,
    ):

        if not re.search(
            r"\b(?:shoes?|sneakers?|trainers?|footwear)\b",
            t,
        ):
            return _result(
                "irrelevant",
                min(score, 0.20),
            )

    # 4. Brand-aware matching.
    query_brand = _detect_brand(q)
    title_brand = _detect_brand(t)

    # A compatibility mention is not proof of product brand.
    if query_brand and _is_compatibility_mention(t, query_brand):

        # Only reject when the brand is not identified as
        # the product brand at the beginning of the title.
        aliases = BRAND_ALIASES.get(
            query_brand,
            (query_brand,),
        )

        starts_with_brand = any(
            _contains_phrase(
                t.split(" compatible ")[0].split(" for ")[0],
                alias,
            )
            for alias in aliases
        )

        if not starts_with_brand:
            return _result(
                "irrelevant",
                min(score, 0.20),
            )

    if query_brand:

        if title_brand and query_brand != title_brand:
            return _result(
                "irrelevant",
                min(score, 0.20),
            )

        if not title_brand:
            return _result(
                "irrelevant",
                min(score, 0.20),
            )

    # 5. Model-specific matching.
    info = analyze_query(query)

    q_models = set(
        info.get("model_tokens") or []
    )

    t_models = set(
        extract_model_tokens(product_title)
    )

    if q_models:

        if q_models.issubset(t_models):
            return _result(
                "exact_model",
                score,
            )

        return _result(
            "different_model",
            min(score, 0.50),
        )

    # 6. General relevance.
    if overlap == 0 and score < 0.35:
        return _result(
            "irrelevant",
            score,
        )

    return _result(
        "general",
        score,
    )


if __name__ == "__main__":

    tests = {
        "smartwatch": [
            ("LOKMAT Smart Watch GPS Fitness Tracker", "general"),
            ("Gray Smartwool Run Targeted Cushion Socks", "irrelevant"),
            ("Apple Watch Strap", "accessory"),
            ("Analog Quartz Wrist Watch", "irrelevant"),
            ("CMF Watch 3 Pro Smartwatch", "general"),
            ("Samsung Galaxy Watch8 Smartwatch", "general"),
            ("Garmin vivoactive 6 GPS Smartwatch", "general"),
            ("Xiaomi Redmi Watch 5", "general"),
            ("ZAGG Smart Watch Screen Protector", "accessory"),
        ],

        "samsung watch": [
            ("Samsung Galaxy Watch8 Smartwatch", "general"),
            ("Samsung Galaxy Watch Ultra", "general"),
            ("Samsung Galaxy Fit3 Smartwatch", "general"),
            ("CMF Watch 3 Pro Smartwatch", "irrelevant"),
            ("Apple Watch Series 9 Smartwatch", "irrelevant"),
            (
                "For Samsung Galaxy Watch Active2 Charging Wireless Charger Pad",
                "accessory",
            ),
            (
                "Smart Watch Compatible with Samsung Android Phone",
                "irrelevant",
            ),
        ],

        "Samsung Galaxy A15": [
            ("Samsung Galaxy A15 5G 128GB", "exact_model"),
            ("Samsung Galaxy A05", "different_model"),
            ("Samsung Galaxy A15 Silicone Case", "accessory"),
        ],

        "running shoes": [
            ("Men Running Shoes Sneakers", "general"),
            ("Smartwatch Fitness Tracker", "irrelevant"),
        ],
    }

    total = 0
    passed = 0

    for query, cases in tests.items():
        print("\nQUERY:", query)

        for title, expected in cases:
            total += 1

            result = match_product(
                query,
                title,
            )

            status = (
                "PASS"
                if result["match_type"] == expected
                else "FAIL"
            )

            if status == "PASS":
                passed += 1

            print(
                f"{status}: {title} => {result}"
            )

    print(
        f"\nTests passed: {passed}/{total}"
    )
