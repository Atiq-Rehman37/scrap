
from bs4 import BeautifulSoup

HTML_FILE = "data/joom_search.html"

with open(HTML_FILE, "r", encoding="utf-8") as file:
    soup = BeautifulSoup(file.read(), "html.parser")

links = soup.select('a[href*="/products/"]')

print("[JOOM] Product links found:", len(links))

for index, link in enumerate(links[:5], start=1):
    print(f"\n{'=' * 60}")
    print(f"PRODUCT {index}")
    print("=" * 60)

    print("URL:", link.get("href"))
    print("CLASS:", link.get("class"))
    print("TEXT:", link.get_text(" ", strip=True)[:250])

    images = link.select("img")
    print("IMAGES:", len(images))

    for image in images[:2]:
        print("IMAGE SRC:", image.get("src"))
        print("IMAGE ALT:", image.get("alt"))

    print("HTML:", str(link)[:1500])

if links:
    with open(
        "data/joom_first_card.html",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(str(links[0]))

    print("\n[JOOM] Saved: data/joom_first_card.html")
