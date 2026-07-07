from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from app.config import Config


class AnalyseurSentiments:
    """Modèle TF-IDF + régression logistique pour scorer les tweets."""

    def __init__(self, chemin_modele=None):
        self.chemin_modele = chemin_modele or Config.MODEL_PATH
        self._pipeline = None

    def creer_pipeline(self):
        # class_weight balanced parce que y'a plus de tweets neutres que positifs
        return Pipeline([
            ("vecteur", TfidfVectorizer(max_features=3000, ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)),
        ])

    def entrainer(self, textes, labels):
        if len(textes) < 4:
            raise ValueError("Pas assez de tweets pour entraîner (minimum 4).")

        pipeline = self.creer_pipeline()
        X_train, X_val, y_train, y_val = train_test_split(
            textes,
            labels,
            test_size=0.2,
            random_state=42,
            stratify=labels if len(set(labels)) > 1 else None,
        )
        pipeline.fit(X_train, y_train)

        self._pipeline = pipeline
        chemin = Path(self.chemin_modele)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipeline, chemin)

        score_val = pipeline.score(X_val, y_val)
        return {
            "accuracy_validation": round(score_val, 4),
            "nb_train": len(X_train),
            "nb_val": len(X_val),
        }

    def _charger(self):
        if self._pipeline is None:
            chemin = Path(self.chemin_modele)
            if not chemin.exists():
                raise FileNotFoundError(
                    f"Aucun modèle trouvé ({chemin}). Lance d'abord scripts/retrain.py"
                )
            self._pipeline = joblib.load(chemin)
        return self._pipeline

    def predire_scores(self, tweets):
        """
        Retourne un dict {tweet: score} avec score entre -1 et +1.
        On se base sur la proba de la classe positive (label 1).
        """
        pipeline = self._charger()
        probas = pipeline.predict_proba(tweets)
        classes = list(pipeline.classes_)

        if 1 not in classes:
            raise ValueError("Le modèle doit avoir été entraîné avec des labels 0/1.")

        idx_pos = classes.index(1)
        resultats = {}
        for tweet, proba in zip(tweets, probas):
            # proba 0 -> score -1, proba 1 -> score +1
            score = round(2 * proba[idx_pos] - 1, 4)
            resultats[tweet] = score
        return resultats

    # garde le nom anglais pour l'endpoint Flask
    predict_scores = predire_scores


# alias pour pas casser l'import côté API (membre 3)
SentimentAnalyzer = AnalyseurSentiments
