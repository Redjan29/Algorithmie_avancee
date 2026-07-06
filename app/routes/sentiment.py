from flask import Blueprint, jsonify, request

from app.models.ml_model import SentimentAnalyzer

sentiment_bp = Blueprint("sentiment", __name__)
analyzer = SentimentAnalyzer()


@sentiment_bp.route("/analyze", methods=["POST"])
def analyze_sentiments():
    """
    Analyse le sentiment d'une liste de tweets.

    Body JSON attendu : { "tweets": ["tweet1", "tweet2", ...] }
    Réponse : { "tweet1": score, "tweet2": score, ... }
    Scores entre -1 (très négatif) et 1 (très positif).
    """
    if not request.is_json:
        return jsonify({"error": "Le corps de la requête doit être au format JSON."}), 400

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "JSON invalide."}), 400

    tweets = data.get("tweets")
    if tweets is None:
        return jsonify({"error": "Le champ 'tweets' est requis."}), 400

    if not isinstance(tweets, list):
        return jsonify({"error": "Le champ 'tweets' doit être un tableau de chaînes."}), 400

    if len(tweets) == 0:
        return jsonify({"error": "La liste de tweets ne peut pas être vide."}), 400

    if not all(isinstance(tweet, str) for tweet in tweets):
        return jsonify({"error": "Chaque tweet doit être une chaîne de caractères."}), 400

    try:
        scores = analyzer.predict_scores(tweets)
    except FileNotFoundError:
        return jsonify({
            "error": "Modèle non entraîné. Exécutez scripts/retrain.py après avoir peuplé la base."
        }), 503
    except Exception as exc:
        return jsonify({"error": f"Erreur lors de l'analyse : {exc}"}), 500

    return jsonify(scores), 200
