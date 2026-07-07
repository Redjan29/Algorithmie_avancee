from flask import Flask

from app.config import Config
from app.routes.sentiment import sentiment_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    app.register_blueprint(sentiment_bp)

    @app.route("/", methods=["GET"])
    def accueil():
        return {
            "service": "SocialMetrics AI",
            "endpoints": {
                "GET /health": "Vérifier que l'API tourne",
                "POST /analyze": "Analyser une liste de tweets (JSON : {\"tweets\": [...]})",
            },
        }, 200

    @app.route("/health", methods=["GET"])
    def health():
        return {"status": "ok"}, 200

    return app
