# IFRI_MentorLink — Version simplifiée (Rattrapage Projet Intégrateur)

Application web mono-page permettant de rechercher un mentor compatible,
**sans authentification**, selon la correspondance des compétences et des
disponibilités horaires (tolérance ± 1h).

## 1. Technologies utilisées

| Couche      | Technologie                                      |
|-------------|---------------------------------------------------|
| Frontend    | HTML / CSS / JavaScript (natif, sans framework)   |
| Backend     | Python — Flask                                     |
| Base de données | SQLite (test local) → PostgreSQL/MySQL (production, via `DATABASE_URL`) |

Le sujet impose PostgreSQL ou MySQL. Pour que le projet soit **testable
immédiatement sans installer de serveur de base de données**, le backend
utilise SQLite par défaut. Le fichier `schema.sql` fourni est écrit pour
PostgreSQL et peut être exécuté tel quel sur une base PostgreSQL ; il suffit
alors de définir `DATABASE_URL` (voir section 3) pour que Flask bascule
automatiquement sur SQLAlchemy + PostgreSQL/MySQL.

## 2. Installation et lancement (mode rapide, SQLite)

```bash
cd ifri_mentorlink
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Ouvrir ensuite : http://127.0.0.1:5000

Au premier lancement, la base `mentorlink.db` est créée automatiquement et
pré-remplie avec 5 mentors de démonstration (le sujet en exige au moins 3).

## 3. Basculer vers PostgreSQL ou MySQL

1. Créer la base et exécuter `schema.sql` (adapter `SERIAL` en
   `AUTO_INCREMENT` pour MySQL si nécessaire).
2. Installer les dépendances supplémentaires :
   ```bash
   pip install flask_sqlalchemy psycopg2-binary   # PostgreSQL
   # ou
   pip install flask_sqlalchemy PyMySQL           # MySQL
   ```
3. Définir la variable d'environnement avant de lancer l'application :
   ```bash
   export DATABASE_URL="postgresql://user:motdepasse@localhost:5432/mentorlink"
   python app.py
   ```

## 4. Structure du projet

```
ifri_mentorlink/
├── app.py                 # Backend Flask + algorithme de matching
├── schema.sql              # Schéma et données de démonstration (PostgreSQL)
├── requirements.txt
├── templates/
│   └── index.html          # Page unique (formulaire + résultats)
└── static/
    ├── css/style.css
    └── js/script.js        # Appel AJAX vers /api/rechercher
```

## 5. Algorithme de matching

Pour chaque mentor de la base :

1. **Compétences** : on calcule l'intersection entre les matières
   recherchées et les matières proposées par le mentor. Un mentor est
   écarté s'il n'y a **aucune matière en commun**.
2. **Horaire** : on compare l'heure souhaitée à chaque créneau du mentor,
   avec une tolérance de **± 1 heure**. Si un jour est précisé, seuls les
   créneaux de ce jour sont considérés.
3. **Score de compatibilité** (sur 100) :
   ```
   score = 70% × (nb matières communes / nb matières demandées)
         + 30% × (1 si compatibilité horaire, 0 sinon)
   ```
   Un bonus de +5 est ajouté si la filière du mentoré correspond exactement
   à celle du mentor (sans jamais dépasser 100%).
4. Les résultats sont triés par score décroissant et affichés avec : nom,
   matières en commun, disponibilités, format de mentorat et score.

## 6. Endpoints API

| Méthode | Route              | Description                                   |
|---------|---------------------|------------------------------------------------|
| GET     | `/`                 | Page de recherche                              |
| POST    | `/api/rechercher`   | `{matieres, jour, heure, filiere}` → mentors compatibles |
| GET     | `/api/mentors`      | Liste brute des mentors (débogage)             |

## 7. Auteur

Projet réalisé dans le cadre du rattrapage du Projet Intégrateur —
IFRI, Université d'Abomey-Calavi, 2025-2026.
