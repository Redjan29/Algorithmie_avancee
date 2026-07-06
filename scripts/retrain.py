"""
Réentraîne le modèle de sentiment à partir des tweets annotés en base.

Usage :
    python scripts/retrain.py

Génère également les matrices de confusion dans reports/.
"""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

from app.database.db import fetch_annotated_tweets
from app.models.ml_model import SentimentAnalyzer


def _plot_confusion_matrix(y_true, y_pred, title: str, output_path: Path):
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["0", "1"])
    fig, ax = plt.subplots(figsize=(5, 4))
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def _train_for_label(texts: list[str], labels: list[int], label_name: str, reports_dir: Path):
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )

    analyzer = SentimentAnalyzer(model_path=str(reports_dir.parent / "models" / f"sentiment_{label_name}.joblib"))
    pipeline = analyzer.build_pipeline()
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    metrics = {
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1": f1_score(y_test, y_pred, zero_division=0),
    }

    _plot_confusion_matrix(
        y_test,
        y_pred,
        title=f"Matrice de confusion — {label_name}",
        output_path=reports_dir / f"confusion_matrix_{label_name}.png",
    )

    joblib_path = reports_dir.parent / "models" / f"sentiment_{label_name}.joblib"
    joblib_path.parent.mkdir(parents=True, exist_ok=True)

    import joblib
    joblib.dump(pipeline, joblib_path)

    return metrics


def retrain():
    rows = fetch_annotated_tweets()
    if not rows:
        raise RuntimeError("Aucun tweet annoté en base. Lancez scripts/init_db.py d'abord.")

    texts = [row["text"] for row in rows]
    positive_labels = [row["positive"] for row in rows]
    negative_labels = [row["negative"] for row in rows]

    reports_dir = Path(__file__).resolve().parent.parent / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    pos_metrics = _train_for_label(texts, positive_labels, "positive", reports_dir)
    neg_metrics = _train_for_label(texts, negative_labels, "negative", reports_dir)

    # Modèle principal utilisé par l'API : basé sur positive vs reste
    combined_labels = [1 if p == 1 else 0 for p in positive_labels]
    main_analyzer = SentimentAnalyzer()
    main_stats = main_analyzer.train(texts, combined_labels)

    summary_path = reports_dir / "metrics_summary.txt"
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"Réentraînement — {datetime.now().isoformat()}\n\n")
        f.write("=== Classe positive ===\n")
        for key, val in pos_metrics.items():
            f.write(f"  {key}: {val:.4f}\n")
        f.write("\n=== Classe négative ===\n")
        for key, val in neg_metrics.items():
            f.write(f"  {key}: {val:.4f}\n")
        f.write("\n=== Modèle API (positif) ===\n")
        for key, val in main_stats.items():
            f.write(f"  {key}: {val}\n")

    print("Réentraînement terminé.")
    print(f"Métriques sauvegardées dans {summary_path}")


if __name__ == "__main__":
    retrain()
