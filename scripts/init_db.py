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
from data.seed_tweets import SEED_TWEETS

CREATE_DATABASE_SQL = (
    f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DATABASE}` "
    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
)
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS tweets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    text TEXT NOT NULL,
    positive TINYINT(1) NOT NULL DEFAULT 0,
    negative TINYINT(1) NOT NULL DEFAULT 0,
    CHECK (positive IN (0, 1)),
    CHECK (negative IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""


def init_database(seed: bool = True):
    connection = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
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
                    SEED_TWEETS,
                )
                print(f"{len(SEED_TWEETS)} tweets d'exemple insérés.")
            else:
                print(f"Table déjà peuplée ({count} tweets), aucune insertion.")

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
