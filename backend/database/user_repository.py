
from database.connection import get_connection


def create_user(full_name, email, password_hash):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                INSERT INTO users (full_name, email, password_hash)
                VALUES (%s, %s, %s)
                RETURNING id, full_name, email, created_at
            """

            cursor.execute(
                query,
                (full_name, email, password_hash)
            )

            row = cursor.fetchone()

        connection.commit()

        return {
            "id": row[0],
            "full_name": row[1],
            "email": row[2],
            "created_at": row[3]
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_user_by_email(email):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                SELECT id, full_name, email, password_hash
                FROM users
                WHERE email = %s
            """

            cursor.execute(query, (email,))
            row = cursor.fetchone()

        if row is None:
            return None

        return {
            "id": row[0],
            "full_name": row[1],
            "email": row[2],
            "password_hash": row[3]
        }

    finally:
        connection.close()


def get_user_by_id(user_id):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                SELECT id, full_name, email, created_at
                FROM users
                WHERE id = %s
            """

            cursor.execute(query, (user_id,))
            row = cursor.fetchone()

        if row is None:
            return None

        return {
            "id": row[0],
            "full_name": row[1],
            "email": row[2],
            "created_at": row[3]
        }

    finally:
        connection.close()


def update_user(user_id, full_name, email):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                UPDATE users
                SET full_name = %s, email = %s
                WHERE id = %s
                RETURNING id, full_name, email, created_at
            """

            cursor.execute(
                query,
                (full_name, email, user_id)
            )

            row = cursor.fetchone()

        connection.commit()

        if row is None:
            return None

        return {
            "id": row[0],
            "full_name": row[1],
            "email": row[2],
            "created_at": row[3]
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
