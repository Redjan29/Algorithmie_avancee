"""
Vérifie que la base MySQL est correctement configurée.

Usage :
    python scripts/verify_db.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database.db import count_tweets, fetch_annotated_tweets, test_connection


def verify():
    print("Vérification de la connexion MySQL...")
    test_connection()
    print("Connexion OK.")

    total = count_tweets()
    if total == 0:
        print("ERREUR : la table tweets est vide. Lancez : python scripts/init_db.py")
        sys.exit(1)

    tweets = fetch_annotated_tweets()
    positives = sum(1 for t in tweets if t["positive"] == 1)
    negatives = sum(1 for t in tweets if t["negative"] == 1)

    print(f"Tweets en base : {total}")
    print(f"  - positifs : {positives}")
    print(f"  - négatifs : {negatives}")
    print(f"  - neutres  : {total - positives - negatives}")
    print("Base de données prête pour le membre 2 (ML).")


if __name__ == "__main__":
    verify()
