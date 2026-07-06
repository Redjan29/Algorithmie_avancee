import mysql.connector
from mysql.connector import Error

from app.config import Config


def get_connection():
    """Ouvre une connexion MySQL à partir de la configuration."""
    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
    )


def fetch_annotated_tweets():
    """Récupère tous les tweets annotés depuis la table tweets."""
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, text, positive, negative FROM tweets ORDER BY id ASC"
        )
        return cursor.fetchall()
    finally:
        connection.close()
