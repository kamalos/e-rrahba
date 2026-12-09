# E-RRAHBA backend (FastAPI) : déploiement sur Appwrite Functions

L'API FastAPI (`app/`) tourne comme **Appwrite Function** : `src/main.py` reçoit chaque requête HTTP
d'Appwrite, la transmet à FastAPI (ASGI) et renvoie la réponse.

## Développement local (inchangé)

```bash
uv sync
uv run uvicorn app.main:app --reload     # http://localhost:8000/docs
uv run pytest
```

## Déploiement sur Appwrite

1. **Base de données** : créez une base PostgreSQL gratuite (Neon, Supabase…) et copiez l'URL au format
   `postgresql+psycopg://UTILISATEUR:MOT_DE_PASSE@HOTE/NOMBASE?sslmode=require`.
   (Sans cela, l'historique est stocké dans `/tmp` et se perd à chaque démarrage à froid.)
2. **Pousser le dépôt sur GitHub** (avec `apps/backend/data/model/model_artifact.json`).
3. **Console Appwrite → Functions → Create function → connecter le dépôt GitHub** :
   - Production branch : `main`
   - **Root directory : `apps/backend`** (seuls les fichiers de ce dossier sont envoyés au serveur)
   - Runtime : **Python 3.12** (le code demande Python ≥ 3.11)
   - Entrypoint : `src/main.py`
   - Build command : `pip install -r requirements.txt`
4. **Settings → Execute access** : ajouter le rôle `Any` (sinon le navigateur reçoit une erreur 401).
5. **Settings → Timeout** : 30 secondes (le premier appel charge numpy et le modèle).
6. **Settings → Variables** :

   | Variable | Valeur |
   |---|---|
   | `DATABASE_URL` | l'URL PostgreSQL de l'étape 1 |
   | `ALLOWED_ORIGINS` | `https://VOTRE-UTILISATEUR.github.io` (origine seule, sans chemin ni `/` final) |
   | `APP_ENV` | `production` |

7. **Redéployer**, puis ouvrir l'onglet **Domains** pour récupérer l'URL de la fonction
   (de la forme `https://xxxx.fra.appwrite.run`) et tester `https://xxxx.fra.appwrite.run/api/health`.
8. **Frontend** : dans GitHub → Settings → Secrets and variables → Actions → Variables, définir
   `VITE_API_BASE_URL` = l'URL de la fonction (sans `/` final), puis relancer le workflow « Deploy ».

## Remarques

- Le modèle (`data/model/model_artifact.json`) doit rester dans `apps/backend/` : il est copié avec la fonction.
  Après un nouvel entraînement, remplacez ce fichier et poussez.
- `app/main.py` expose `init_state()` pour initialiser la base et le modèle sans cycle de vie ASGI.
