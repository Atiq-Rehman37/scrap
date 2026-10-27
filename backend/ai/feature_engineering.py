import pandas as pd
import re

from ai.preprocessing import load_data, preprocess_data


# =============================================================
# HELPER FUNCTION
# =============================================================

def contains_any(title, keywords):
    """
    Return True if any keyword exists in the title.
    """
    return any(keyword in title for keyword in keywords)


# =============================================================
# PRODUCT TYPE CLASSIFICATION
# =============================================================

def detect_product_type(title):
    """
    Detect product type from marketplace product title.

    Classification order is important because marketplace titles
    often contain names of other compatible products.

    Example:
        "67W Charger for Redmi Note 12"
    should be Charger / Power Bank, not Mobile Phone.

        "TWS Earbuds with Charging Case"
    should be Headphones, not Accessory.
    """

    title = str(title).lower().strip()

    # Identify the item being sold before checking compatible devices.
    # Word boundaries prevent matches inside unrelated words.
    def has(pattern):
        return re.search(pattern, title, flags=re.IGNORECASE) is not None

    # Specific accessory names must take priority over generic device names.
    early_accessories = [
        r"\b(?:ink|toner)\s+cartridge(?:s)?\b",
        r"\b(?:laptop|notebook)\s+(?:shoulder\s+bag|tote|backpack|bag|sleeve|cooling\s+fan)\b",
        r"\b(?:cooling\s+fan|replacement\s+cooling\s+fan|cooler\s+fan)\b",
        r"\b(?:hard\s+shell\s+case|mcover\s+(?:case|hard\s+shell))\b",
        r"\b(?:backpack|tote\s+backpack)\b",
        r"\b(?:usb\s+wifi\s+adapter|network\s+adapter|wifi\s+6\s+pcie\s+card)\b",
        r"\b(?:phone\s+ring\s+holder|phone\s+grip|mobile\s+phone\s+video\s+rig)\b",
        r"\b(?:laptop|notebook)\s+(?:cooling\s+pad|cooler|cooling\s+stand|fan\s+stand)\b",
        r"\b(?:cooling\s+pad|laptop\s+cooler)\b",
        r"\b(?:keyboard|keypad)\s+(?:cover|skin|protector)\b",
        r"\b(?:usb[- ]?c|type[- ]?c|otg|usb)\s+(?:adapter|adaptor|hub|converter|dongle)\b",
        r"\b(?:wifi|wi[- ]?fi|wireless|network|bluetooth)\s+(?:adapter|adaptor|dongle|antenna|card)\b",
        r"\b(?:pcie|pci[- ]?e)\s+(?:wifi|wi[- ]?fi|network)\s+card\b",
        r"\b(?:phone|mobile|smartphone|iphone|magsafe)\s+(?:ring\s+holder|grip|holder|stand|stabilizer|stabiliser|rig)\b",
        r"\b(?:ring\s+holder|finger\s+holder|phone\s+grip|mobile\s+grip)\b",
        r"\b(?:watch|smartwatch|apple\s+watch|galaxy\s+watch)\s+(?:strap|band|screen\s+protector|cover)\b",
        r"\b(?:replacement|protective)\s+(?:strap|band|case|cover)\b",
        r"\b(?:case|cover|protector|strap|band)\s+for\s+(?:apple\s+watch|galaxy\s+watch|smartwatch|iphone|ipad|laptop|tablet)\b",
    ]
    if has(r"^\s*(?:adapter|adaptor|converter|dongle)\s+usb\b") or any(has(pattern) for pattern in early_accessories):
        return "Accessory"

    # Storage components should not be compared with complete laptops.
    storage_patterns = [
        r"\bssd\b", r"\bnvme\b", r"\bsolid[- ]state\s+drive\b",
        r"\bhard\s+disk\b", r"\b(?:external|internal)\s+hard\s+drive\b",
    ]
    if any(has(pattern) for pattern in storage_patterns):
        return "Storage Device"

    # =========================================================
    # 1. HEADPHONES / EARBUDS
    # =========================================================

    headphone_keywords = [
        "headphone",
        "headphones",
        "headset",
        "earbud",
        "earbuds",
        "earphone",
        "earphones",
        "airpods",
        "air pods",
        "galaxy buds",
        "redmi buds",
        "freebuds",
        "wireless buds",
        "tws",
        "handsfree",
        "hands free",
        "handfree",
    ]

    if contains_any(title, headphone_keywords):
        return "Headphones"

    # =========================================================
    # 2. SMARTWATCH
    # =========================================================

    smartwatch_keywords = [
        "smartwatch",
        "smart watch",
        "smart-watch",
        "apple watch",
        "galaxy watch",
        "pixel watch",
        "redmi watch",
        "xiaomi watch",
        "infinix watch",
        "tecno watch",
        "honor watch",
        "huawei watch",
        "fitness watch",
        "watch ultra",
        "watch fit",
        "amazfit",
    ]

    if contains_any(title, smartwatch_keywords):
        return "Smartwatch"

    # =========================================================
    # 3. CHARGER / POWER BANK
    # =========================================================

    charger_keywords = [
        "power bank",
        "powerbank",
        "portable charger",
        "wall charger",
        "wireless charger",
        "fast charger",
        "turbo charger",
        "car charger",
        "travel charger",
        "phone charger",
        "mobile charger",
        "laptop charger",
        "charging adapter",
        "charger adapter",
        "power adapter",
        "charging brick",
        "charger brick",
        "ac adapter",
        "gan adapter",
    ]

    if contains_any(title, charger_keywords):
        return "Charger / Power Bank"

    # =========================================================
    # 4. ACCESSORIES
    # =========================================================

    accessory_keywords = [
        # Phone / tablet protection
        "phone case",
        "mobile case",
        "wallet case",
        "protective case",
        "silicone case",
        "tpu case",
        "clear case",
        "hard case",
        "back case",
        "bumper case",
        "phone cover",
        "mobile cover",
        "back cover",
        "protective cover",
        "tablet case",

        # Laptop protection
        "laptop case",
        "laptop sleeve",
        "notebook sleeve",
        "protective sleeve",
        "laptop bag",
        "notebook bag",
        "laptop backpack",

        # Screen protection
        "screen protector",
        "tempered glass",
        "glass protector",
        "camera protector",
        "lens protector",

        # Watch accessories
        "watch band",
        "watch strap",
        "wrist band",
        "wristband",
        "armband",
        "arm band",
        "ankle band",

        # Security
        "cable lock",
        "security lock",
        "laptop lock",

        # Holders / stands
        "phone holder",
        "mobile holder",
        "tablet holder",
        "phone stand",
        "mobile stand",
        "tablet stand",
        "laptop stand",
        "laptop holder",
        "notebook stand",
        "cpu stand",
        "computer stand",
        "desktop stand",

        # Wallet accessories
        "magsafe wallet",
        "magnetic wallet",
        "card holder",

        # Keyboard protection
        "keyboard protector",
        "keyboard skin",
    ]

    if contains_any(title, accessory_keywords):
        return "Accessory"

    # =========================================================
    # GENERIC CASE / COVER DETECTION
    # =========================================================

    device_words = [
        "iphone",
        "samsung",
        "galaxy",
        "xiaomi",
        "redmi",
        "poco",
        "oppo",
        "vivo",
        "realme",
        "infinix",
        "tecno",
        "oneplus",
        "pixel",
        "ipad",
        "tablet",
        "laptop",
        "macbook",
        "chromebook",
    ]

    if (
        ("case" in title or "cover" in title)
        and contains_any(title, device_words)
    ):
        return "Accessory"

    # =========================================================
    # 5. CABLE ACCESSORIES
    # =========================================================

    cable_keywords = [
        "usb cable",
        "usb-c cable",
        "usb c cable",
        "type c cable",
        "type-c cable",
        "charging cable",
        "charger cable",
        "data cable",
        "lightning cable",
        "hdmi cable",
        "displayport cable",
        "display port cable",
        "aux cable",
        "ethernet cable",
        "network cable",
    ]

    if contains_any(title, cable_keywords):
        return "Accessory"

    # =========================================================
    # 6. MOUSE
    # =========================================================

    mouse_keywords = [
        "mouse",
        "mice",
    ]

    if contains_any(title, mouse_keywords):
        return "Mouse"

    # =========================================================
    # 7. KEYBOARD
    # =========================================================

    keyboard_keywords = [
        "keyboard",
    ]

    if contains_any(title, keyboard_keywords):
        return "Keyboard"

    # =========================================================
    # 8. SPEAKER
    # =========================================================

    speaker_keywords = [
        "bluetooth speaker",
        "wireless speaker",
        "portable speaker",
        "smart speaker",
        "computer speaker",
        "desktop speaker",
        "speaker system",
        "soundbar",
        "sound bar",
    ]

    if contains_any(title, speaker_keywords):
        return "Speaker"

    # =========================================================
    # 9. MONITOR
    # =========================================================

    monitor_keywords = [
        "gaming monitor",
        "computer monitor",
        "desktop monitor",
        "led monitor",
        "lcd monitor",
        "oled monitor",
        "portable monitor",
        "curved monitor",
        "monitor 19",
        "monitor 20",
        "monitor 21",
        "monitor 22",
        "monitor 24",
        "monitor 27",
        "monitor 32",
        "monitor 34",
    ]

    if contains_any(title, monitor_keywords):
        return "Monitor"

    # =========================================================
    # 10. CLOTHING
    # =========================================================

    clothing_keywords = [
        "t-shirt",
        "t shirt",
        "shirt",
        "hoodie",
        "sweatshirt",
        "jacket",
        "jeans",
        "trousers",
        "pants",
        "dress",
        "kurta",
        "shalwar",
        "kameez",
        "sweater",
        "shorts",
        "tracksuit",
        "coat",
    ]

    if contains_any(title, clothing_keywords):
        return "Clothing"

    # =========================================================
    # 11. TABLET
    # =========================================================

    tablet_keywords = [
        "tablet",
        "ipad",
        "galaxy tab",
        "xiaomi pad",
        "redmi pad",
        "oneplus pad",
        "honor pad",
        "matepad",
        "tab s6",
        "tab s7",
        "tab s8",
        "tab s9",
        "tab s10",
        "tab a7",
        "tab a8",
        "tab a9",
    ]

    if contains_any(title, tablet_keywords):
        return "Tablet"

    # =========================================================
    # 12. DESKTOP PC
    # =========================================================

    desktop_keywords = [
        "desktop computer",
        "desktop pc",
        "gaming pc",
        "gaming desktop",
        "desktop gaming",
        "pc computer",
        "mini pc",
        "all-in-one pc",
        "all in one pc",
        "workstation pc",
        "tower pc",
        "computer tower",
        "desktop tower",
        "cyberpowerpc",
        "ibuypower",
        "stgaubron",
    ]

    if contains_any(title, desktop_keywords):
        return "Desktop PC"

    # =========================================================
    # 13. LAPTOP
    # =========================================================

    laptop_keywords = [
        "laptop",
        "notebook",
        "chromebook",
        "macbook",
        "thinkpad",
        "ideapad",
        "legion",
        "lenovo slim",
        "lenovo yoga",
        "loq ",
        "vivobook",
        "zenbook",
        "rog strix",
        "rog zephyrus",
        "tuf gaming",
        "latitude",
        "inspiron",
        "xps ",
        "elitebook",
        "probook",
        "pavilion",
        "spectre",
        "envy ",
        "predator helios",
        "acer aspire",
        "acer swift",
        "acer nitro",
        "msi katana",
        "msi cyborg",
        "surface laptop",
    ]

    if contains_any(title, laptop_keywords):
        return "Laptop"

    # =========================================================
    # 14. MOBILE PHONE - STRONG MODEL NAMES
    # =========================================================

    strong_phone_keywords = [
        # General
        "smartphone",
        "mobile phone",
        "cell phone",

        # Apple
        "iphone 11",
        "iphone 12",
        "iphone 13",
        "iphone 14",
        "iphone 15",
        "iphone 16",
        "iphone 17",
        "iphone 18",

        # Samsung S
        "galaxy s20",
        "galaxy s21",
        "galaxy s22",
        "galaxy s23",
        "galaxy s24",
        "galaxy s25",

        # Samsung A
        "galaxy a0",
        "galaxy a1",
        "galaxy a2",
        "galaxy a3",
        "galaxy a5",
        "galaxy a7",

        # Samsung other
        "galaxy m",
        "galaxy f",
        "galaxy z flip",
        "galaxy z fold",

        # Google Pixel
        "google pixel",
        "pixel 6",
        "pixel 7",
        "pixel 8",
        "pixel 9",
        "pixel 10",

        # Redmi
        "redmi note",
        "redmi 9",
        "redmi 10",
        "redmi 11",
        "redmi 12",
        "redmi 13",
        "redmi 14",

        # Xiaomi
        "xiaomi 11",
        "xiaomi 12",
        "xiaomi 13",
        "xiaomi 14",
        "xiaomi 15",

        # Poco
        "poco x",
        "poco m",
        "poco f",
        "poco c",

        # Nothing
        "nothing phone",

        # Motorola
        "moto g",
        "moto edge",
    ]

    if contains_any(title, strong_phone_keywords):
        return "Mobile Phone"

    # =========================================================
    # PHONE BRAND + PHONE SPECIFICATION
    # =========================================================
    #
    # We DO NOT classify based only on:
    #
    #   Vivo
    #   Tecno
    #   Oppo
    #   Honor
    #
    # because these words may appear in unrelated marketplace
    # listings.
    #
    # Instead, brand + phone-like specifications are required.
    # =========================================================

    phone_brands = [
        "vivo",
        "oppo",
        "realme",
        "infinix",
        "tecno",
        "honor",
        "oneplus",
        "nokia",
    ]

    phone_spec_keywords = [
        "gb ram",
        "ram ",
        " rom",
        "gb rom",
        "32gb",
        "64gb",
        "128gb",
        "256gb",
        "512gb",
        "dual sim",
        "pta approved",
        "android",
        "5g phone",
        "4g phone",
    ]

    has_phone_brand = contains_any(
        title,
        phone_brands
    )

    has_phone_spec = contains_any(
        title,
        phone_spec_keywords
    )

    if has_phone_brand and has_phone_spec:
        return "Mobile Phone"

    # =========================================================
    # 15. OTHER
    # =========================================================

    return "Other"


# =============================================================
# CREATE PRODUCT-TYPE FEATURE
# =============================================================

def create_features(df):
    """
    Add product_type to every product.
    """

    df = df.copy()

    df["product_type"] = (
        df["title_clean"]
        .apply(detect_product_type)
    )

    print(
        "\nProduct type distribution:"
    )

    print(
        df["product_type"]
        .value_counts()
    )

    return df


# =============================================================
# RECOMMENDATION FEATURE ENGINEERING
# =============================================================

def create_recommendation_features(df):
    """
    Create numerical recommendation features for XGBoost.

    Features:
        price_score
        rating_score
        reviews_score
        availability_score
    """

    df = df.copy()

    # =========================================================
    # PRICE FEATURE
    # =========================================================

    # Median price inside each product category.
    #
    # This prevents a cheap phone case from being compared
    # directly against an expensive laptop.

    df["category_median_price"] = (
        df.groupby(
            "product_type"
        )["price"]
        .transform("median")
    )

    # Price relative to category median.

    df["price_ratio"] = (
        df["price"]
        / df["category_median_price"]
    )

    # Lower relative price = higher score.

    df["price_score"] = (
        1
        / (
            1
            + df["price_ratio"]
        )
    )

    df["price_score"] = (
        df["price_score"]
        .fillna(0)
        .clip(0, 1)
    )

    # =========================================================
    # RATING FEATURE
    # =========================================================

    # Convert rating from 0-5 scale into 0-1.

    df["rating_score"] = (
        df["rating"]
        / 5.0
    )

    df["rating_score"] = (
        df["rating_score"]
        .fillna(0)
        .clip(0, 1)
    )

    # =========================================================
    # REVIEW CONFIDENCE FEATURE
    # =========================================================

    # reviews_log was generated during preprocessing using:
    #
    # np.log1p(reviews_count)
    #
    # Log scaling prevents products with extremely large review
    # counts from completely dominating the feature.

    df["category_max_reviews_log"] = (
        df.groupby(
            "product_type"
        )["reviews_log"]
        .transform("max")
    )

    df["reviews_score"] = (
        df["reviews_log"]
        / df["category_max_reviews_log"]
    )

    df["reviews_score"] = (
        df["reviews_score"]
        .fillna(0)
        .clip(0, 1)
    )

    # =========================================================
    # AVAILABILITY FEATURE
    # =========================================================

    df["availability_score"] = (
        df["is_available"]
        .fillna(0)
        .clip(0, 1)
    )

    print(
        "\nRecommendation features created successfully."
    )

    return df


# =============================================================
# STORE / CATEGORY DISTRIBUTION
# =============================================================

def show_distribution_by_store(df):
    """
    Display number of each product type for every store.
    """

    print(
        "\nProduct types by store:"
    )

    distribution = pd.crosstab(
        df["store"],
        df["product_type"]
    )

    print(
        distribution
    )


# =============================================================
# EXPORT OTHER PRODUCTS
# =============================================================

def export_other_products(df):
    """
    Export products that could not be confidently classified.

    Useful for manually inspecting classifier quality.
    """

    other_products = (
        df[
            df["product_type"]
            == "Other"
        ]
        .copy()
    )

    columns = [
        "store",
        "title",
        "brand",
        "price",
        "rating",
        "reviews_count",
    ]

    other_products[
        columns
    ].to_csv(
        "other_products.csv",
        index=False
    )

    print(
        f"\nOther products remaining: "
        f"{len(other_products)}"
    )

    print(
        "Saved as: other_products.csv"
    )


# =============================================================
# SAMPLE CLASSIFICATIONS
# =============================================================

def show_sample_classifications(
    df,
    sample_size=20
):
    """
    Display sample product classifications.
    """

    print(
        "\nSample classifications:"
    )

    columns = [
        "store",
        "title",
        "product_type",
        "price",
        "rating",
    ]

    print(
        df[
            columns
        ]
        .head(sample_size)
        .to_string(index=False)
    )


# =============================================================
# DISPLAY RECOMMENDATION FEATURES
# =============================================================

def show_recommendation_features(
    df,
    sample_size=10
):
    """
    Display sample recommendation features.
    """

    print(
        "\nRecommendation feature sample:"
    )

    feature_columns = [
        "store",
        "product_type",
        "title",
        "price",
        "category_median_price",
        "price_ratio",
        "price_score",
        "rating",
        "rating_score",
        "reviews_count",
        "reviews_score",
        "availability_score",
    ]

    print(
        df[
            feature_columns
        ]
        .head(sample_size)
        .to_string(index=False)
    )


# =============================================================
# FEATURE STATISTICS
# =============================================================

def show_feature_statistics(df):
    """
    Display statistics for model features.
    """

    print(
        "\nRecommendation feature statistics:"
    )

    feature_columns = [
        "price_score",
        "rating_score",
        "reviews_score",
        "availability_score",
    ]

    print(
        df[
            feature_columns
        ]
        .describe()
        .round(4)
    )


# =============================================================
# MAIN
# =============================================================

if __name__ == "__main__":

    # Dataset generated from PriceWise database export.
    file_path = "pricewise_products.csv"

    # ---------------------------------------------------------
    # STEP 1
    # Load dataset
    # ---------------------------------------------------------

    df = load_data(
        file_path
    )

    # ---------------------------------------------------------
    # STEP 2
    # Clean dataset
    # ---------------------------------------------------------

    df = preprocess_data(
        df
    )

    # ---------------------------------------------------------
    # STEP 3
    # Detect product categories
    # ---------------------------------------------------------

    df = create_features(
        df
    )

    # ---------------------------------------------------------
    # STEP 4
    # Create recommendation features
    # ---------------------------------------------------------

    df = create_recommendation_features(
        df
    )

    # ---------------------------------------------------------
    # STEP 5
    # Inspect results
    # ---------------------------------------------------------

    show_distribution_by_store(
        df
    )

    export_other_products(
        df
    )

    show_sample_classifications(
        df
    )

    show_recommendation_features(
        df
    )

    show_feature_statistics(
        df
    )