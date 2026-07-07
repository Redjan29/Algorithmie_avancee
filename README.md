# SocialMetrics AI — API d'Analyse de Sentiments

API Flask pour analyser le sentiment de tweets, avec modèle de régression logistique et réentraînement automatisé.

## Structure du projet

```
.
├── app/
│   ├── __init__.py          # Factory Flask
│   ├── config.py            # Configuration (variables d'environnement)
│   ├── routes/
│   │   └── sentiment.py     # Endpoint POST /analyze
│   ├── models/
│   │   └── ml_model.py      # Pipeline TF-IDF + LogisticRegression
│   └── database/
│       └── db.py            # Connexion MySQL
├── scripts/
│   ├── init_db.py           # Création BDD + table tweets
│   └── retrain.py           # Réentraînement + matrices de confusion
├── cron/
│   ├── retrain_cron.sh      # Cron Linux/macOS
│   └── retrain_cron.ps1     # Tâche planifiée Windows
├── models/                  # Modèles entraînés (.joblib, ignorés par git)
├── reports/                 # Matrices de confusion + métriques
├── run.py                   # Lancement de l'API
├── requirements.txt
└── .env.example
```

## Installation

### Prérequis

- Python 3.10+
- MySQL 8+

### Étapes

```bash
# 1. Cloner le repo
git clone <url-du-repo>
cd <nom-du-repo>

# 2. Environnement virtuel
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

# 3. Dépendances
pip install -r requirements.txt

# 4. Configuration
cp .env.example .env
# Éditer .env avec vos identifiants MySQL

# 5. Initialiser la base de données
python scripts/init_db.py
python scripts/verify_db.py

# 6. Entraîner le modèle
python scripts/retrain.py

# 7. Lancer l'API
python run.py
```

### Vérification complète

```bash
python scripts/test_complet.py
```

L'API est disponible sur `http://localhost:5000`.

## Utilisation de l'API

### Health check

```bash
curl http://localhost:5000/health
```

### Analyse de sentiments

**Endpoint :** `POST /analyze`

**Corps de la requête :**

```json
{
  "tweets": [
    "J'adore ce produit !",
    "Service horrible, je suis déçu."
  ]
}
```

**Exemple curl :**

```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d "{\"tweets\":[\"J'adore ce produit !\",\"Service horrible, je suis déçu.\"]}"
```

**Réponse (200) :**

```json
{
  "results": [
    {
      "tweet": "J'adore ce produit !",
      "score": 0.82
    },
    {
      "tweet": "Service horrible, je suis déçu.",
      "score": -0.65
    }
  ]
}
```

Les scores sont entre **-1** (très négatif) et **+1** (très positif).

### Codes d'erreur

| Code | Cas |
|------|-----|
| 400 | JSON invalide, champ manquant, liste vide, mauvais format |
| 503 | Modèle non entraîné |
| 500 | Erreur interne |

**Exemple d'erreur (503) :**

```json
{
  "error": "Modèle non entraîné. Exécutez scripts/retrain.py après avoir peuplé la base."
}
```

## Réentraînement

### Manuel

```bash
python scripts/retrain.py
```

Génère dans `reports/` :
- `confusion_matrix_positive.png`
- `confusion_matrix_negative.png`
- `metrics_summary.txt`
- `rapport_evaluation.pdf`

Le modèle principal pour l'API est sauvegardé dans `models/sentiment_model.joblib`.

### Automatique (hebdomadaire)

**Linux/macOS** — ajouter au crontab :

```cron
0 3 * * 1 /chemin/vers/projet/cron/retrain_cron.sh
```

**Windows** — créer une tâche planifiée pointant vers `cron/retrain_cron.ps1` (lundi 03h00).

Les logs sont dans `logs/retrain.log`.

## Partie Machine Learning (membre 2)

### Fichiers concernés

| Fichier | Rôle |
|---------|------|
| `app/models/ml_model.py` | Pipeline TF-IDF + LogisticRegression |
| `app/models/evaluation.py` | Métriques et matrices de confusion |
| `scripts/retrain.py` | Réentraînement complet |
| `scripts/generer_rapport.py` | Génération du PDF d'évaluation |
| `cron/` | Scripts pour le réentraînement auto |
| `reports/` | Livrables (PDF, matrices, métriques) |

### Lancer l'évaluation

```bash
# 1. S'assurer que la BDD est peuplée
python scripts/verify_db.py

# 2. Entraîner + générer le rapport
python scripts/retrain.py
```

### Métriques calculées

Pour chaque classe (`positive` et `negative`) :
- **Précision** — parmi les tweets prédits positifs, combien le sont vraiment
- **Rappel** — parmi les vrais positifs, combien sont détectés
- **F1-score** — moyenne harmonique précision/rappel

Le rapport PDF (`reports/rapport_evaluation.pdf`) contient l'analyse complète avec recommandations.


## Base de données MySQL

### Installation MySQL (Windows)

1. Télécharger MySQL Installer : https://dev.mysql.com/downloads/installer/
2. Installer **MySQL Server** (garder le port `3306` par défaut)
3. Définir un mot de passe pour l'utilisateur `root`
4. Lancer le service MySQL (il démarre automatiquement après l'installation)

Alternative plus simple : **XAMPP** — démarrer le module MySQL depuis le panneau de contrôle.

### Configuration du projet

```bash
copy .env.example .env
```

Éditer `.env` et renseigner votre mot de passe MySQL :

```
MYSQL_PORT=3306
MYSQL_PASSWORD=votre_mot_de_passe
```

Si la connexion échoue avec `Can't connect to MySQL server on 'localhost:3306'`,
vérifier le port réel dans le fichier `my.ini` de MySQL ou avec :

```powershell
netstat -ano | findstr 3306
```

Mettre ensuite ce port dans `.env` :

```env
MYSQL_PORT=33061
```

### Initialiser la base

```bash
python scripts/init_db.py
```

Ce script crée la base `socialmetrics`, la table `tweets`, et insère 25 tweets annotés.

### Vérifier que tout fonctionne

```bash
python scripts/verify_db.py
```

Si tout est OK, vous verrez le nombre de tweets en base. Le membre 2 peut ensuite lancer le ML.

### Structure de la table `tweets`

- `id` — identifiant unique (auto-incrément)
- `text` — contenu du tweet
- `positive` — 1 si positif, 0 sinon
- `negative` — 1 si négatif, 0 sinon

Les tweets sont définis dans `data/seed_tweets.py`. Pour en ajouter, modifier ce fichier puis relancer `init_db.py` sur une base vide, ou utiliser `insert_tweet()` depuis `app/database/db.py`.

## Équipe

Projet réalisé en groupe de 3 — voir les issues/branches pour la répartition des tâches.
