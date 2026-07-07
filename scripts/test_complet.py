"""
Tests de bout en bout du projet SocialMetrics AI.

Usage :
    python scripts/test_complet.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.database.db import count_tweets, fetch_annotated_tweets, test_connection
from app.models.ml_model import AnalyseurSentiments


def ok(msg):
    print(f"  OK  {msg}")


def ko(msg):
    print(f"  KO  {msg}")
    return False


def test_bdd():
    print("\n[1] Base MySQL")
    test_connection()
    ok("Connexion MySQL")

    total = count_tweets()
    if total == 0:
        return ko("Table tweets vide")
    ok(f"{total} tweets en base")

    tweets = fetch_annotated_tweets()
    colonnes = {"id", "text", "positive", "negative"}
    if not all(colonnes.issubset(t.keys()) for t in tweets):
        return ko("Structure table tweets incorrecte")
    ok("Colonnes id, text, positive, negative presentes")
    return True


def test_modele():
    print("\n[2] Modele ML")
    chemin = Path(__file__).resolve().parent.parent / "models" / "sentiment_model.joblib"
    if not chemin.exists():
        return ko("Modele absent — lance scripts/retrain.py")

    analyseur = AnalyseurSentiments()
    scores = analyseur.predire_scores(["Super produit", "Catastrophe totale"])
    if len(scores) != 2:
        return ko("Nombre de scores incorrect")

    for tweet, score in scores.items():
        if not (-1 <= score <= 1):
            return ko(f"Score hors plage pour {tweet!r} : {score}")
    ok("Scores entre -1 et +1")
    return True


def test_rapports():
    print("\n[3] Livrables evaluation")
    dossier = Path(__file__).resolve().parent.parent / "reports"
    fichiers = [
        "rapport_evaluation.pdf",
        "confusion_matrix_positive.png",
        "confusion_matrix_negative.png",
    ]
    for nom in fichiers:
        if not (dossier / nom).exists():
            return ko(f"Fichier manquant : {nom}")
        ok(nom)
    return True


def test_api():
    print("\n[4] API Flask")
    app = create_app()
    client = app.test_client()

    r = client.get("/health")
    if r.status_code != 200:
        return ko("/health ne repond pas 200")
    ok("GET /health")

    r = client.post("/analyze", data="pas du json", content_type="application/json")
    if r.status_code != 400:
        return ko("JSON invalide non gere")
    ok("Erreur JSON invalide (400)")

    r = client.post("/analyze", json={"tweets": []})
    if r.status_code != 400:
        return ko("Liste vide non geree")
    ok("Erreur liste vide (400)")

    r = client.post("/analyze", json={"tweets": "un seul tweet"})
    if r.status_code != 400:
        return ko("Mauvais format non gere")
    ok("Erreur mauvais format (400)")

    r = client.post("/analyze", json={"tweets": ["J'adore", 42]})
    if r.status_code != 400:
        return ko("Types invalides non geres")
    ok("Erreur types invalides (400)")

    r = client.post("/analyze", json={"tweets": ["Excellent service", "Tres decu"]})
    if r.status_code != 200:
        return ko(f"POST /analyze echoue : {r.status_code}")
    data = r.get_json()
    if not isinstance(data, dict):
        return ko("Reponse pas un objet JSON")
    results = data.get("results")
    if not isinstance(results, list):
        return ko("Champ results absent ou invalide")
    if len(results) != 2:
        return ko("Nombre de scores incorrect dans la reponse")
    for item in results:
        if not isinstance(item, dict):
            return ko("Format de reponse incorrect")
        tweet = item.get("tweet")
        score = item.get("score")
        if not isinstance(tweet, str) or not isinstance(score, (int, float)):
            return ko("Format de reponse incorrect")
        if not (-1 <= score <= 1):
            return ko(f"Score API hors plage : {score}")
    ok("POST /analyze fonctionnel")
    ok(f"Exemple reponse : {json.dumps(data, ensure_ascii=False)}")
    return True


def main():
    print("=== Test complet SocialMetrics AI ===")
    tests = [test_bdd, test_modele, test_rapports, test_api]
    echecs = 0
    for test in tests:
        try:
            if not test():
                echecs += 1
        except Exception as exc:
            print(f"  KO  Exception : {exc}")
            echecs += 1

    print("\n" + "=" * 36)
    if echecs:
        print(f"RESULTAT : {echecs} test(s) en echec")
        sys.exit(1)
    print("RESULTAT : tout fonctionne")
    sys.exit(0)


if __name__ == "__main__":
    main()
