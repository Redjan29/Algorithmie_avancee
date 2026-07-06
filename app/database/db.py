import mysql.connector
from mysql.connector import Error

from app.config import Config


def _connection_params(use_database: bool = True) -> dict:
    params = {
        "host": Config.MYSQL_HOST,
        "port": Config.MYSQL_PORT,
        "user": Config.MYSQL_USER,
        "password": Config.MYSQL_PASSWORD,
        "charset": "utf8mb4",
        "collation": "utf8mb4_unicode_ci",
    }
    if use_database:
        params["database"] = Config.MYSQL_DATABASE
    return params


def get_connection(use_database: bool = True):
    """Ouvre une connexion MySQL à partir de la configuration."""
    try:
        return mysql.connector.connect(**_connection_params(use_database))
    except Error as exc:
        raise ConnectionError(
            f"Impossible de se connecter à MySQL ({Config.MYSQL_HOST}:{Config.MYSQL_PORT}). "
            f"Vérifiez que MySQL est démarré et que le fichier .env est correct. Détail : {exc}"
        ) from exc


def test_connection() -> bool:
    """Vérifie que la connexion MySQL et la base configurée sont accessibles."""
    connection = get_connection()
    try:
        connection.ping(reconnect=True, attempts=1, delay=0)
        return True
    finally:
        connection.close()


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


def count_tweets() -> int:
    """Retourne le nombre de tweets en base."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM tweets")
        return cursor.fetchone()[0]
    finally:
        connection.close()


def insert_tweet(text: str, positive: int, negative: int) -> int:
    """Insère un tweet annoté et retourne son id."""
    if positive not in (0, 1) or negative not in (0, 1):
        raise ValueError("Les colonnes positive et negative doivent valoir 0 ou 1.")

    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO tweets (text, positive, negative) VALUES (%s, %s, %s)",
            (text, positive, negative),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()
