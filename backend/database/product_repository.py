
from database.connection import get_connection


def insert_products(products):
    if not products:
        return

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                INSERT INTO products (
                    store,
                    title,
                    brand,
                    price,
                    rating,
                    reviews_count,
                    product_url,
                    image_url,
                    availability
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s
                )
                ON CONFLICT (store, product_url)
                DO UPDATE SET
                    title = EXCLUDED.title,
                    brand = EXCLUDED.brand,
                    price = EXCLUDED.price,
                    rating = EXCLUDED.rating,
                    reviews_count = EXCLUDED.reviews_count,
                    image_url = EXCLUDED.image_url,
                    availability = EXCLUDED.availability
            """

            values = [
                (
                    product["store"],
                    product["title"],
                    product.get("brand"),
                    product["price"],
                    product.get("rating"),
                    product.get("reviews_count"),
                    product["product_url"],
                    product["image_url"],
                    product.get("availability", "available")
                )
                for product in products
            ]

            cursor.executemany(query, values)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_products():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                SELECT
                    id,
                    store,
                    title,
                    brand,
                    price,
                    rating,
                    reviews_count,
                    product_url,
                    image_url,
                    availability,
                    created_at
                FROM (
                    SELECT
                        id,
                        store,
                        title,
                        brand,
                        price,
                        rating,
                        reviews_count,
                        product_url,
                        image_url,
                        availability,
                        created_at,
                        ROW_NUMBER() OVER (
                            PARTITION BY store
                            ORDER BY id DESC
                        ) AS row_number
                    FROM products
                ) AS ranked_products
                WHERE row_number <= 12
                ORDER BY id DESC
            """

            cursor.execute(query)
            rows = cursor.fetchall()

        products = []

        for row in rows:
            products.append({
                "id": row[0],
                "store": row[1],
                "title": row[2],
                "brand": row[3],
                "price": float(row[4]) if row[4] is not None else None,
                "rating": float(row[5]) if row[5] is not None else None,
                "reviews_count": row[6],
                "product_url": row[7],
                "image_url": row[8],
                "availability": row[9],
                "created_at": row[10]
            })

        return products

    finally:
        connection.close()
