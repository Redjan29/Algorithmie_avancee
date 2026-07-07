"""
Réentraîne le modèle à partir des tweets MySQL et produit les livrables d'évaluation.

Usage :
    python scripts/retrain.py

Sorties dans reports/ :
    - confusion_matrix_positive.png
    - confusion_matrix_negative.png
    - metrics_summary.txt
    - rapport_evaluation.pdf
"""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib

from app.database.db import fetch_annotated_tweets
from app.models.evaluation import entrainer_et_evaluer, sauver_matrice
from app.models.ml_model import AnalyseurSentiments
from scripts.generer_rapport import generer_rapport_pdf


def retrain():
    tweets_bdd = fetch_annotated_tweets()
    if not tweets_bdd:
        raise RuntimeError("Aucun tweet en base. Lance scripts/init_db.py avant.")

    textes = [ligne["text"] for ligne in tweets_bdd]
    labels_pos = [ligne["positive"] for ligne in tweets_bdd]
    labels_neg = [ligne["negative"] for ligne in tweets_bdd]

    dossier_reports = Path(__file__).resolve().parent.parent / "reports"
    dossier_modeles = Path(__file__).resolve().parent.parent / "models"
    dossier_reports.mkdir(parents=True, exist_ok=True)
    dossier_modeles.mkdir(parents=True, exist_ok=True)

    # --- modèle pour la classe positive ---
    pipeline_pos, metriques_pos, y_test_pos, y_pred_pos = entrainer_et_evaluer(
        textes, labels_pos, "positive"
    )
    sauver_matrice(
        y_test_pos,
        y_pred_pos,
        "Matrice de confusion — positive",
        dossier_reports / "confusion_matrix_positive.png",
    )
    joblib.dump(pipeline_pos, dossier_modeles / "sentiment_positive.joblib")

    # --- modèle pour la classe negative ---
    pipeline_neg, metriques_neg, y_test_neg, y_pred_neg = entrainer_et_evaluer(
        textes, labels_neg, "negative"
    )
    sauver_matrice(
        y_test_neg,
        y_pred_neg,
        "Matrice de confusion — negative",
        dossier_reports / "confusion_matrix_negative.png",
    )
    joblib.dump(pipeline_neg, dossier_modeles / "sentiment_negative.joblib")

    # --- modèle principal pour l'API (positif vs reste) ---
    labels_api = [1 if p == 1 else 0 for p in labels_pos]
    analyseur = AnalyseurSentiments()
    stats_api = analyseur.entrainer(textes, labels_api)

    # --- résumé texte ---
    chemin_summary = dossier_reports / "metrics_summary.txt"
    with open(chemin_summary, "w", encoding="utf-8") as f:
        f.write(f"Réentraînement — {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"Tweets en base : {len(textes)}\n\n")

        f.write("=== Classe positive ===\n")
        f.write(f"  precision: {metriques_pos['precision']:.4f}\n")
        f.write(f"  rappel: {metriques_pos['rappel']:.4f}\n")
        f.write(f"  f1: {metriques_pos['f1']:.4f}\n\n")

        f.write("=== Classe negative ===\n")
        f.write(f"  precision: {metriques_neg['precision']:.4f}\n")
        f.write(f"  rappel: {metriques_neg['rappel']:.4f}\n")
        f.write(f"  f1: {metriques_neg['f1']:.4f}\n\n")

        f.write("=== Modèle API ===\n")
        f.write(f"  accuracy_validation: {stats_api['accuracy_validation']}\n")
        f.write(f"  nb_train: {stats_api['nb_train']}\n")
        f.write(f"  nb_val: {stats_api['nb_val']}\n")

    # --- rapport PDF ---
    chemin_pdf = generer_rapport_pdf(
        metriques_pos,
        metriques_neg,
        stats_api,
        nb_tweets=len(textes),
        dossier_reports=dossier_reports,
    )

    print("Réentraînement OK.")
    print(f"  Métriques : {chemin_summary}")
    print(f"  Rapport PDF : {chemin_pdf}")


if __name__ == "__main__":
    retrain()
