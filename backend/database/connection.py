import psycopg2


def get_connection():

    connection = psycopg2.connect(
        host="localhost",
        database="pricewise",
        user="postgres",
        password="admin37201",
        port="5432"
    )

    return connection

if __name__ == "__main__":

    connection = get_connection()

    print("PostgreSQL connection successful!")

    connection.close()