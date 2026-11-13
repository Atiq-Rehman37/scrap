
from database.connection import get_connection


def add_favorite(user_id, product_id):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                INSERT INTO favorites (user_id, product_id)
                VALUES (%s, %s)
                ON CONFLICT (user_id, product_id) DO NOTHING
                RETURNING id
            """

            cursor.execute(query, (user_id, product_id))
            result = cursor.fetchone()

        connection.commit()

        return result is not None

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_user_favorites(user_id):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                SELECT
                    p.id,
                    p.store,
                    p.title,
                    p.brand,
                    p.price,
                    p.rating,
                    p.reviews_count,
                    p.product_url,
                    p.image_url,
                    p.availability,
                    f.created_at
                FROM favorites f
                JOIN products p ON f.product_id = p.id
                WHERE f.user_id = %s
                ORDER BY f.created_at DESC
            """

            cursor.execute(query, (user_id,))
            rows = cursor.fetchall()

        favorites = []

        for row in rows:
            favorites.append({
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

        return favorites

    finally:
        connection.close()


def remove_favorite(user_id, product_id):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                DELETE FROM favorites
                WHERE user_id = %s AND product_id = %s
                RETURNING id
            """

            cursor.execute(query, (user_id, product_id))
            result = cursor.fetchone()

        connection.commit()

        return result is not None

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
