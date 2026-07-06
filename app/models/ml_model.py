from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from app.config import Config


class SentimentAnalyzer:
    """Wrapper autour du modèle de régression logistique pour l'analyse de sentiments."""

    def __init__(self, model_path: str | None = None):
        self.model_path = model_path or Config.MODEL_PATH
        self._pipeline = None

    def _load(self):
        if self._pipeline is None:
            path = Path(self.model_path)
            if not path.exists():
                raise FileNotFoundError(f"Modèle introuvable : {path}")
            self._pipeline = joblib.load(path)
        return self._pipeline

    def build_pipeline(self):
        """Construit le pipeline TF-IDF + régression logistique."""
        return Pipeline([
            ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
            ("clf", LogisticRegression(max_iter=1000)),
        ])

    def train(self, texts: list[str], labels: list[int]):
        """Entraîne le modèle sur les textes et labels fournis."""
        if len(texts) < 2:
            raise ValueError("Au moins 2 tweets annotés sont nécessaires pour l'entraînement.")

        pipeline = self.build_pipeline()
        X_train, X_val, y_train, y_val = train_test_split(
            texts, labels, test_size=0.2, random_state=42, stratify=labels
        )
        pipeline.fit(X_train, y_train)

        self._pipeline = pipeline
        Path(self.model_path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipeline, self.model_path)

        val_score = pipeline.score(X_val, y_val)
        return {"validation_accuracy": val_score, "train_size": len(X_train), "val_size": len(X_val)}

    def predict_scores(self, tweets: list[str]) -> dict[str, float]:
        """
        Retourne un score de sentiment par tweet, entre -1 et 1.
        Utilise la probabilité de la classe positive comme base.
        """
        pipeline = self._load()
        probabilities = pipeline.predict_proba(tweets)

        classes = list(pipeline.classes_)
        if 1 not in classes:
            raise ValueError("Le modèle doit être entraîné avec des labels 0/1.")

        pos_index = classes.index(1)
        scores = {}
        for tweet, proba in zip(tweets, probabilities):
            score = round(2 * proba[pos_index] - 1, 4)
            scores[tweet] = score
        return scores
