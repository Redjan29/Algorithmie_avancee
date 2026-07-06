"""
Initialise la base MySQL et crée la table tweets.

Usage :
    python scripts/init_db.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import mysql.connector
from mysql.connector import Error

from app.config import Config

CREATE_DATABASE_SQL = f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DATABASE}`"
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS tweets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    text TEXT NOT NULL,
    positive TINYINT(1) NOT NULL DEFAULT 0,
    negative TINYINT(1) NOT NULL DEFAULT 0
)
"""

SAMPLE_DATA = [
    ("J'adore ce produit, il est incroyable !", 1, 0),
    ("Service client décevant, très mauvaise expérience.", 0, 1),
    ("Une journée normale, rien de spécial.", 0, 0),
    ("Excellent travail, bravo à toute l'équipe !", 1, 0),
    ("Je déteste attendre aussi longtemps.", 0, 1),
]


def init_database(seed: bool = True):
    connection = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
    )
    cursor = connection.cursor()

    try:
        cursor.execute(CREATE_DATABASE_SQL)
        cursor.execute(f"USE `{Config.MYSQL_DATABASE}`")
        cursor.execute(CREATE_TABLE_SQL)

        if seed:
            cursor.execute("SELECT COUNT(*) FROM tweets")
            count = cursor.fetchone()[0]
            if count == 0:
                cursor.executemany(
                    "INSERT INTO tweets (text, positive, negative) VALUES (%s, %s, %s)",
                    SAMPLE_DATA,
                )
                print(f"{len(SAMPLE_DATA)} tweets d'exemple insérés.")

        connection.commit()
        print(f"Base '{Config.MYSQL_DATABASE}' et table 'tweets' prêtes.")
    except Error as exc:
        connection.rollback()
        raise RuntimeError(f"Erreur lors de l'initialisation : {exc}") from exc
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    init_database()
