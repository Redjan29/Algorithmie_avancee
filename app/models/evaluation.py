"""Utilitaires pour l'évaluation du modèle (métriques + figures)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

from app.models.ml_model import AnalyseurSentiments


def decouper_donnees(textes, labels, test_size=0.2):
    return train_test_split(
        textes,
        labels,
        test_size=test_size,
        random_state=42,
        stratify=labels if len(set(labels)) > 1 else None,
    )


def entrainer_et_evaluer(textes, labels, nom_classe="positive"):
    """Entraîne un modèle binaire pour une colonne (positive ou negative)."""
    X_train, X_test, y_train, y_test = decouper_donnees(textes, labels)

    analyseur = AnalyseurSentiments()
    pipeline = analyseur.creer_pipeline()
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    metriques = {
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "rappel": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, y_pred, zero_division=0), 4),
        "nb_test": len(y_test),
        "nb_positifs_test": int(sum(y_test)),
    }

    return pipeline, metriques, y_test, y_pred


def sauver_matrice(y_vrai, y_pred, titre, chemin_sortie: Path):
    matrice = confusion_matrix(y_vrai, y_pred, labels=[0, 1])
    affichage = ConfusionMatrixDisplay(confusion_matrix=matrice, display_labels=["Non", "Oui"])
    fig, ax = plt.subplots(figsize=(5, 4))
    affichage.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(titre)
    fig.tight_layout()
    fig.savefig(chemin_sortie, dpi=120)
    plt.close(fig)
    return matrice.tolist()
