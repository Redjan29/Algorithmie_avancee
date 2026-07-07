"""
Génère le rapport PDF d'évaluation à partir des métriques et matrices.

Appelé automatiquement par scripts/retrain.py, mais utilisable seul :
    python scripts/generer_rapport.py
"""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer


def _analyser_biais(m_pos, m_neg):
    lignes = []
    if m_pos["f1"] < 0.5:
        lignes.append(
            "Le modèle peine à repérer les tweets positifs (F1 faible). "
            "Probablement parce qu'on a peu d'exemples annotés et beaucoup de tweets neutres."
        )
    if m_neg["f1"] < 0.5:
        lignes.append(
            "La détection du négatif est aussi limitée : les formulations sont variées "
            "et le corpus d'entraînement reste petit."
        )
    if m_pos["f1"] >= 0.5 and m_neg["f1"] >= 0.5:
        lignes.append("Les scores sont corrects pour un premier modèle sur un petit jeu de données.")

    if m_pos["precision"] > m_neg["precision"] + 0.15:
        lignes.append("Légère tendance à sur-prédire le positif plutôt que le négatif.")
    elif m_neg["precision"] > m_pos["precision"] + 0.15:
        lignes.append("Le modèle est un peu plus fiable sur le négatif que sur le positif.")

    return lignes or ["Pas de biais flagrant détecté, mais le jeu de test est très réduit (5 tweets)."]


def generer_rapport_pdf(
    metriques_pos: dict,
    metriques_neg: dict,
    stats_api: dict,
    nb_tweets: int,
    dossier_reports: Path,
):
    dossier_reports.mkdir(parents=True, exist_ok=True)
    chemin_pdf = dossier_reports / "rapport_evaluation.pdf"

    img_pos = dossier_reports / "confusion_matrix_positive.png"
    img_neg = dossier_reports / "confusion_matrix_negative.png"

    styles = getSampleStyleSheet()
    titre = ParagraphStyle("Titre", parent=styles["Heading1"], fontSize=16, spaceAfter=12)
    section = ParagraphStyle("Section", parent=styles["Heading2"], fontSize=13, spaceBefore=10, spaceAfter=6)
    corps = styles["BodyText"]

    story = []

    story.append(Paragraph("Rapport d'évaluation — Analyse de sentiments", titre))
    story.append(Paragraph(f"SocialMetrics AI — {date.today().strftime('%d/%m/%Y')}", corps))
    story.append(Spacer(1, 0.4 * cm))

    story.append(Paragraph("1. Contexte", section))
    story.append(Paragraph(
        f"Ce rapport présente les performances du modèle entraîné sur <b>{nb_tweets}</b> tweets "
        f"annotés en base MySQL. On utilise une régression logistique avec vectorisation TF-IDF (bi-grammes).",
        corps,
    ))

    story.append(Paragraph("2. Méthodologie", section))
    story.append(Paragraph(
        "Deux modèles binaires sont évalués : un pour la colonne <i>positive</i>, un pour <i>negative</i>. "
        "Le modèle de l'API est entraîné sur positive vs reste. Split 80/20 stratifié, "
        "avec <i>class_weight='balanced'</i> pour compenser le déséquilibre des classes.",
        corps,
    ))

    story.append(Paragraph("3. Métriques de performance", section))
    for nom, m in [("Classe positive", metriques_pos), ("Classe negative", metriques_neg)]:
        story.append(Paragraph(f"<b>{nom}</b>", corps))
        story.append(Paragraph(
            f"Précision : {m['precision']:.2%} — Rappel : {m['rappel']:.2%} — F1 : {m['f1']:.2%}",
            corps,
        ))
        story.append(Spacer(1, 0.2 * cm))

    story.append(Paragraph(
        f"<b>Modèle API</b> — accuracy validation : {stats_api.get('accuracy_validation', 'N/A')} "
        f"({stats_api.get('nb_train', '?')} train / {stats_api.get('nb_val', '?')} val)",
        corps,
    ))

    story.append(Paragraph("4. Matrices de confusion", section))
    story.append(Paragraph(
        "Matrice positive : le modèle prédit-il correctement les tweets marqués positive=1 ? "
        "Matrice negative : idem pour negative=1.",
        corps,
    ))

    if img_pos.exists():
        story.append(Spacer(1, 0.3 * cm))
        story.append(Image(str(img_pos), width=10 * cm, height=8 * cm))
        story.append(Paragraph("<i>Figure 1 — Prédictions positives</i>", corps))

    if img_neg.exists():
        story.append(Spacer(1, 0.3 * cm))
        story.append(Image(str(img_neg), width=10 * cm, height=8 * cm))
        story.append(Paragraph("<i>Figure 2 — Prédictions négatives</i>", corps))

    story.append(Paragraph("5. Analyse des performances", section))
    story.append(Paragraph("<b>Forces</b>", corps))
    story.append(Paragraph(
        "• Pipeline simple et rapide à réentraîner<br/>"
        "• TF-IDF capture bien les mots forts (adore, déteste, excellent, arnaque...)<br/>"
        "• Score continu (-1 à +1) plus nuancé qu'un simple oui/non",
        corps,
    ))

    story.append(Paragraph("<b>Faiblesses et biais</b>", corps))
    for ligne in _analyser_biais(metriques_pos, metriques_neg):
        story.append(Paragraph(f"• {ligne}", corps))

    story.append(Paragraph("<b>Erreurs fréquentes</b>", corps))
    story.append(Paragraph(
        "Les tweets neutres ('rien à signaler', 'correct sans plus') sont parfois mal classés. "
        "L'ironie et le sarcasme ne sont pas gérés.",
        corps,
    ))

    story.append(Paragraph("6. Pistes d'amélioration", section))
    recos = [
        "Enrichir la table tweets (objectif : 500+ exemples annotés).",
        "Ajouter du nettoyage (minuscules, emojis, hashtags) avant vectorisation.",
        "Tester d'autres modèles (Naive Bayes, SVM) pour comparer.",
        "Introduire une 3e classe neutre plutôt que positive/negative binaires.",
        "Validation croisée k-fold pour des métriques plus stables.",
    ]
    for reco in recos:
        story.append(Paragraph(f"• {reco}", corps))

    doc = SimpleDocTemplate(str(chemin_pdf), pagesize=A4, rightMargin=2 * cm, leftMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm)
    doc.build(story)
    return chemin_pdf


if __name__ == "__main__":
    import re

    dossier = Path(__file__).resolve().parent.parent / "reports"
    summary = dossier / "metrics_summary.txt"
    if not summary.exists():
        print("Lance d'abord scripts/retrain.py")
        sys.exit(1)

    contenu = summary.read_text(encoding="utf-8")

    def _extraire(bloc):
        m = re.search(rf"=== {bloc} ===\n(.*?)(?:\n===|\Z)", contenu, re.S)
        vals = {"precision": 0, "rappel": 0, "f1": 0}
        if m:
            for ligne in m.group(1).strip().splitlines():
                if "precision" in ligne:
                    vals["precision"] = float(ligne.split(":")[1])
                elif "rappel" in ligne or "recall" in ligne:
                    vals["rappel"] = float(ligne.split(":")[1])
                elif "f1" in ligne:
                    vals["f1"] = float(ligne.split(":")[1])
        return vals

    generer_rapport_pdf(
        _extraire("Classe positive"),
        _extraire("Classe negative"),
        {"accuracy_validation": 0, "nb_train": 0, "nb_val": 0},
        nb_tweets=25,
        dossier_reports=dossier,
    )
    print(f"PDF généré : {dossier / 'rapport_evaluation.pdf'}")
