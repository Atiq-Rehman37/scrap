from database.connection import get_connection


def insert_products(products):

    connection = get_connection()
    cursor = connection.cursor()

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
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    for product in products:

        cursor.execute(
            query,
            (
                product["store"],
                product["title"],
                product["brand"],
                product["price"],
                product["rating"],
                product["reviews_count"],
                product["product_url"],
                product["image_url"],
                product["availability"]
            )
        )

    connection.commit()

    cursor.close()
    connection.close()


def get_all_products():

    connection = get_connection()
    cursor = connection.cursor()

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

    cursor.close()
    connection.close()

    products = []

    for row in rows:

        product = {
            "id": row[0],
            "store": row[1],
            "title": row[2],
            "brand": row[3],
            "price": float(row[4]),
            "rating": float(row[5]),
            "reviews_count": row[6],
            "product_url": row[7],
            "image_url": row[8],
            "availability": row[9],
            "created_at": row[10]
        }

        products.append(product)

    return products