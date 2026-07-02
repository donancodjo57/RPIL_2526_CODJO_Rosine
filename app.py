"""
IFRI_MentorLink - Version simplifiee (Rattrapage Projet Integrateur)
=====================================================================
Backend Flask : recherche de mentors compatibles sans authentification.

Lancement rapide (base SQLite locale, zero configuration) :
    pip install -r requirements.txt
    python app.py
Puis ouvrir : http://127.0.0.1:5000

Pour utiliser PostgreSQL (technologie imposee par le sujet) :
    1. Creer la base avec schema.sql (adapter le dialecte si besoin)
    2. Definir la variable d'environnement DATABASE_URL, par exemple :
       export DATABASE_URL="postgresql://user:motdepasse@localhost:5432/mentorlink"
    3. Relancer : python app.py
"""

import os
import json
import sqlite3
import unicodedata
from datetime import datetime
from flask import Flask, render_template, request, jsonify

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQLITE_PATH = os.path.join(BASE_DIR, "mentorlink.db")

# Si DATABASE_URL est definie (postgresql://... ou mysql://...), on l'utilise
# via SQLAlchemy. Sinon, on retombe sur SQLite pour un test immediat sans
# installation de serveur de base de donnees.
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
USE_SQLALCHEMY = bool(DATABASE_URL)

app = Flask(__name__)

if USE_SQLALCHEMY:
    from flask_sqlalchemy import SQLAlchemy

    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db = SQLAlchemy(app)

    class Mentor(db.Model):
        __tablename__ = "mentors"
        id = db.Column(db.Integer, primary_key=True)
        nom = db.Column(db.String(120), nullable=False)
        matieres = db.Column(db.Text, nullable=False)          # JSON list
        disponibilites = db.Column(db.Text, nullable=False)     # JSON list
        filiere = db.Column(db.String(120), nullable=False)
        format_mentorat = db.Column(db.String(30), nullable=False)

    with app.app_context():
        db.create_all()


# ---------------------------------------------------------------------------
# Acces aux donnees (couche unique, quelle que soit la base utilisee)
# ---------------------------------------------------------------------------
def get_sqlite_connection():
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_sqlite():
    conn = get_sqlite_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS mentors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            matieres TEXT NOT NULL,
            disponibilites TEXT NOT NULL,
            filiere TEXT NOT NULL,
            format_mentorat TEXT NOT NULL
        )
        """
    )
    conn.commit()

    count = conn.execute("SELECT COUNT(*) AS n FROM mentors").fetchone()["n"]
    if count == 0:
        seed_mentors(conn)
    conn.close()


def seed_mentors(conn):
    """Pre-remplit la base avec des mentors de demonstration (>= 3 exiges)."""
    mentors = [
        {
            "nom": "Aicha DOSSOU",
            "matieres": ["Algorithmique", "Python", "Bases de donnees"],
            "disponibilites": [
                {"jour": "Lundi", "debut": "14:00", "fin": "16:00"},
                {"jour": "Mercredi", "debut": "10:00", "fin": "12:00"},
            ],
            "filiere": "Genie Logiciel",
            "format_mentorat": "En ligne",
        },
        {
            "nom": "Kevin AGOSSOU",
            "matieres": ["Reseaux", "Systeme d'exploitation", "Securite"],
            "disponibilites": [
                {"jour": "Mardi", "debut": "09:00", "fin": "11:00"},
                {"jour": "Jeudi", "debut": "15:00", "fin": "17:00"},
            ],
            "filiere": "Systeme et Reseaux & IoT",
            "format_mentorat": "Presentiel",
        },
        {
            "nom": "Belinda HOUNSOU",
            "matieres": ["Intelligence Artificielle", "Python", "Statistiques"],
            "disponibilites": [
                {"jour": "Lundi", "debut": "16:00", "fin": "18:00"},
                {"jour": "Vendredi", "debut": "09:00", "fin": "11:00"},
            ],
            "filiere": "Intelligence Artificielle",
            "format_mentorat": "Les deux",
        },
        {
            "nom": "Fabrice ZINSOU",
            "matieres": ["Bases de donnees", "SQL", "Modelisation"],
            "disponibilites": [
                {"jour": "Mercredi", "debut": "13:00", "fin": "15:00"},
                {"jour": "Samedi", "debut": "10:00", "fin": "12:00"},
            ],
            "filiere": "Systeme d'Information",
            "format_mentorat": "En ligne",
        },
        {
            "nom": "Nadège AHOUANSOU",
            "matieres": ["Algorithmique", "Structures de donnees", "Java"],
            "disponibilites": [
                {"jour": "Jeudi", "debut": "08:00", "fin": "10:00"},
                {"jour": "Vendredi", "debut": "14:00", "fin": "16:00"},
            ],
            "filiere": "Genie Logiciel",
            "format_mentorat": "Presentiel",
        },
    ]
    for m in mentors:
        conn.execute(
            "INSERT INTO mentors (nom, matieres, disponibilites, filiere, format_mentorat) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                m["nom"],
                json.dumps(m["matieres"], ensure_ascii=False),
                json.dumps(m["disponibilites"], ensure_ascii=False),
                m["filiere"],
                m["format_mentorat"],
            ),
        )
    conn.commit()


def fetch_all_mentors():
    """Retourne la liste de tous les mentors, quelle que soit la base."""
    if USE_SQLALCHEMY:
        rows = Mentor.query.all()
        return [
            {
                "id": r.id,
                "nom": r.nom,
                "matieres": json.loads(r.matieres),
                "disponibilites": json.loads(r.disponibilites),
                "filiere": r.filiere,
                "format_mentorat": r.format_mentorat,
            }
            for r in rows
        ]
    else:
        conn = get_sqlite_connection()
        rows = conn.execute("SELECT * FROM mentors").fetchall()
        conn.close()
        return [
            {
                "id": r["id"],
                "nom": r["nom"],
                "matieres": json.loads(r["matieres"]),
                "disponibilites": json.loads(r["disponibilites"]),
                "filiere": r["filiere"],
                "format_mentorat": r["format_mentorat"],
            }
            for r in rows
        ]


# ---------------------------------------------------------------------------
# Algorithme de matching
# ---------------------------------------------------------------------------
def normaliser(texte):
    """Met en minuscule, retire les espaces superflus et les accents,
    afin que 'Système' == 'Systeme' == '  système  '."""
    texte = texte.strip().lower()
    texte = unicodedata.normalize("NFKD", texte)
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return texte


def heure_en_minutes(heure_str):
    """Convertit 'HH:MM' en nombre de minutes depuis minuit.
    Retourne None si le format ou les valeurs sont invalides."""
    try:
        h, m = heure_str.split(":")
        h, m = int(h), int(m)
        if not (0 <= h <= 23 and 0 <= m <= 59):
            return None
        return h * 60 + m
    except (ValueError, AttributeError):
        return None


def horaire_compatible(dispos_mentor, jour_demande, heure_demandee, tolerance_min=60):
    """
    Verifie si la disponibilite du mentore (jour + heure) tombe dans un
    creneau du mentor, avec une tolerance de +/- 1h (60 minutes).
    Si aucun jour n'est precise par le mentore, on compare uniquement l'heure
    sur tous les creneaux du mentor.
    """
    if not heure_demandee:
        return True, None  # pas de contrainte horaire -> compatible par defaut

    heure_dem_min = heure_en_minutes(heure_demandee)
    if heure_dem_min is None:
        # Heure fournie mais illisible (ex: "25:99") -> on ignore la contrainte
        # horaire plutot que de renvoyer un resultat trompeur.
        return True, None

    for creneau in dispos_mentor:
        if jour_demande and normaliser(creneau["jour"]) != normaliser(jour_demande):
            continue

        debut_min = heure_en_minutes(creneau["debut"])
        fin_min = heure_en_minutes(creneau["fin"])
        if debut_min is None or fin_min is None:
            continue

        if (debut_min - tolerance_min) <= heure_dem_min <= (fin_min + tolerance_min):
            return True, creneau

    return False, None


def calculer_score(matieres_communes, nb_matieres_demandees, horaire_ok):
    """
    Score de compatibilite simple, en pourcentage :
      - 70% du score depend du taux de matieres en commun
      - 30% du score depend de la compatibilite horaire
    """
    poids_matiere = 0.7
    poids_horaire = 0.3

    ratio_matieres = (len(matieres_communes) / nb_matieres_demandees) if nb_matieres_demandees else 0
    score = (poids_matiere * ratio_matieres) + (poids_horaire * (1 if horaire_ok else 0))
    return round(score * 100)


def rechercher_mentors(matieres_recherchees, jour, heure, filiere_recherchee):
    matieres_demandees = [normaliser(m) for m in matieres_recherchees if m.strip()]
    resultats = []

    for mentor in fetch_all_mentors():
        matieres_mentor_norm = [normaliser(m) for m in mentor["matieres"]]

        matieres_communes = [
            mentor["matieres"][i]
            for i, m_norm in enumerate(matieres_mentor_norm)
            if m_norm in matieres_demandees
        ]

        # Regle obligatoire : au moins une matiere en commun
        if not matieres_communes:
            continue

        horaire_ok, creneau_trouve = horaire_compatible(
            mentor["disponibilites"], jour, heure, tolerance_min=60
        )
        if not horaire_ok:
            continue

        # Filiere optionnelle : si fournie, on privilegie mais ne bloque pas
        score = calculer_score(matieres_communes, len(matieres_demandees), horaire_ok)
        if filiere_recherchee and normaliser(filiere_recherchee) == normaliser(mentor["filiere"]):
            score = min(100, score + 5)  # petit bonus filiere identique

        resultats.append(
            {
                "nom": mentor["nom"],
                "matieres_communes": matieres_communes,
                "disponibilites": mentor["disponibilites"],
                "creneau_compatible": creneau_trouve,
                "filiere": mentor["filiere"],
                "format_mentorat": mentor["format_mentorat"],
                "score": score,
            }
        )

    resultats.sort(key=lambda r: r["score"], reverse=True)
    return resultats


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/rechercher", methods=["POST"])
def api_rechercher():
    data = request.get_json(silent=True) or {}

    matieres_brutes = data.get("matieres", "")
    matieres = [m for m in (matieres_brutes or "").split(",")]

    jour = (data.get("jour") or "").strip()
    heure = (data.get("heure") or "").strip()
    filiere = (data.get("filiere") or "").strip()

    if not any(m.strip() for m in matieres):
        return jsonify({"erreur": "Veuillez indiquer au moins une matiere ou competence."}), 400

    resultats = rechercher_mentors(matieres, jour, heure, filiere)

    return jsonify(
        {
            "nombre_resultats": len(resultats),
            "resultats": resultats,
        }
    )


@app.route("/api/mentors", methods=["GET"])
def api_mentors():
    """Endpoint utilitaire pour verifier le contenu de la base."""
    return jsonify(fetch_all_mentors())


# ---------------------------------------------------------------------------
# Point d'entree
# ---------------------------------------------------------------------------
if not USE_SQLALCHEMY:
    init_sqlite()

if __name__ == "__main__":
    app.run(debug=True)
