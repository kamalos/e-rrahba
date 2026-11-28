# ======================================================================
# 12. Export du modèle pour le backend (FastAPI) — à exécuter dans Google Colab
# À coller dans une NOUVELLE cellule, APRÈS les sections 8 et 9 (ou à la fin du notebook).
# Utilise : noms, X_train, X_test, le, poly, scaler_p, theta, DEGRE, pred_test,
#           y_test, rmse, r2, SEED, LR, ITERS (tous déjà définis plus haut).
# ======================================================================
import json
from datetime import datetime

# --- 1) Colonnes du notebook -> noms utilisés par l'API -----------------------
NOM_VERS_API = {
    "poids_kg":                  "weight_kg",
    "age_mois":                  "age_months",
    "race_code":                 "breed",
    "genre":                     "gender",
    "jours_avant_aid":           "days_before_eid",
    "indice_demande_culturelle": "demand_index",
    "region_code":               "region",
    "indice_pluviometrie":       "rainfall_index",
    "offre_cheptel_estimee":     "livestock_supply",
    "indice_pouvoir_achat":      "purchasing_power",
}

# --- 2) Signification des codes : CONVENTION D'ÉQUIPE (arbitraire) -------------
# Le jeu de données n'a pas de légende. Règle choisie par l'équipe : les codes présents dans le CSV,
# par ordre croissant, reçoivent les noms de la liste du site, dans l'ordre de cette liste.
# Ce n'est PAS une information issue des données : à indiquer dans le rapport.
# Pour changer la convention, modifie simplement ces deux dictionnaires.
# Noms autorisés pour la race   : "Sardi", "Timahdite", "Beni Guil", "D'man", "Boujaad", "Autre"
# Noms autorisés pour la région : "Tanger-Tétouan-Al Hoceïma", "L'Oriental", "Fès-Meknès",
#   "Rabat-Salé-Kénitra", "Béni Mellal-Khénifra", "Casablanca-Settat", "Marrakech-Safi",
#   "Drâa-Tafilalet", "Souss-Massa", "Guelmim-Oued Noun", "Laâyoune-Sakia El Hamra",
#   "Dakhla-Oued Ed-Dahab"
# Les catégories absentes du CSV (ici « Autre » et 5 régions) ne sont pas prises en charge :
# l'API les refuse et le site ne les propose pas.
RACE_PAR_CODE   = {0: "Sardi", 1: "Timahdite", 2: "Beni Guil", 4: "D'man", 6: "Boujaad"}
REGION_PAR_CODE = {3: "Tanger-Tétouan-Al Hoceïma", 4: "L'Oriental", 6: "Fès-Meknès",
                   7: "Rabat-Salé-Kénitra", 8: "Béni Mellal-Khénifra",
                   9: "Casablanca-Settat", 11: "Marrakech-Safi"}

RACES_API = ["Sardi", "Timahdite", "Beni Guil", "D'man", "Boujaad", "Autre"]
REGIONS_API = ["Tanger-Tétouan-Al Hoceïma", "L'Oriental", "Fès-Meknès", "Rabat-Salé-Kénitra",
               "Béni Mellal-Khénifra", "Casablanca-Settat", "Marrakech-Safi", "Drâa-Tafilalet",
               "Souss-Massa", "Guelmim-Oued Noun", "Laâyoune-Sakia El Hamra", "Dakhla-Oued Ed-Dahab"]

def construire_codes(colonne, par_code, noms_api, etiquette):
    presents = set(int(c) for c in df[colonne].unique())
    inconnus = sorted(presents - set(par_code))
    assert not inconnus, f"{etiquette} : ajoute ces codes du CSV dans le dictionnaire : {inconnus}"
    vides = [c for c in sorted(presents) if par_code.get(c) is None]
    assert not vides, f"{etiquette} : écris le nom correspondant aux codes {vides}"
    mauvais = {c: n for c, n in par_code.items() if c in presents and n not in noms_api}
    assert not mauvais, f"{etiquette} : noms non autorisés {mauvais}. Autorisés : {noms_api}"
    noms_utilises = [par_code[c] for c in sorted(presents)]
    assert len(set(noms_utilises)) == len(noms_utilises), \
        f"{etiquette} : deux codes ont le même nom ({noms_utilises}) ; un nom = un seul code"
    return {par_code[c]: c for c in sorted(presents)}                 # nom -> code

CODES_RACE = construire_codes("race_code", RACE_PAR_CODE, RACES_API, "Race")
CODES_REGION = construire_codes("region_code", REGION_PAR_CODE, REGIONS_API, "Région")
print("Races prises en charge   :", CODES_RACE)
print("Régions prises en charge :", CODES_REGION)

# genre : on réutilise le LabelEncoder `le` du notebook (rien à compléter)
code_genre = {c: int(i) for i, c in enumerate(le.classes_)}
CODES_GENRE = {"Mâle": code_genre["male"], "Femelle": code_genre["femelle"]}

# --- 3) Vérifications avant export -------------------------------------------
manquantes = [c for c in noms if c not in NOM_VERS_API]
assert not manquantes, f"Complète NOM_VERS_API pour : {manquantes}"

# --- 4) Construction du fichier ----------------------------------------------
powers = poly.powers_.astype(int).tolist()          # exposants exacts, dans l'ordre des colonnes
assert len(powers) == len(scaler_p.mean_) == len(theta) - 1   # biais = dernier paramètre

artifact = {
    "schema_version": 1,
    "name": f"polynomial-regression-degre-{DEGRE}",
    "trained_at": datetime.now().isoformat(timespec="seconds"),
    "raw_features": [NOM_VERS_API[c] for c in noms],            # même ordre que X
    "categorical_encoders": {
        "breed":  {"type": "ordinal", "mapping": {k: int(v) for k, v in CODES_RACE.items()}},
        "gender": {"type": "ordinal", "mapping": CODES_GENRE},
        "region": {"type": "ordinal", "mapping": {k: int(v) for k, v in CODES_REGION.items()}},
    },
    "polynomial": {"degree": int(DEGRE), "powers": powers},
    "scaling": {"mean": scaler_p.mean_.tolist(), "std": scaler_p.scale_.tolist()},
    "theta": theta.ravel().tolist(),                            # [poids des colonnes..., biais]
    "metadata": {                                                # informatif, non utilisé pour prédire
        "code_mapping_note": "Noms de races/régions attribués par convention d'équipe (ordre croissant des codes "
                             "-> ordre de la liste du site). Aucune légende dans le dataset : non vérifié.",
        "seed": SEED, "learning_rate": LR[DEGRE], "iterations": ITERS[DEGRE],
        "n_train": int(len(X_train)), "n_test": int(len(X_test)),
        "rmse_test_dh": float(rmse(y_test, pred_test)), "r2_test": float(r2(y_test, pred_test)),
        "train_ranges": {NOM_VERS_API[c]: [float(X_train[:, j].min()), float(X_train[:, j].max())]
                         for j, c in enumerate(noms)},
    },
}

# --- 5) Contrôle : recalculer les prédictions du test À PARTIR DU JSON --------
def predire_depuis_json(art, X_brut):
    pw = np.array(art["polynomial"]["powers"], dtype=float)                    # (k, n)
    P = np.prod(np.power(X_brut[:, None, :], pw[None, :, :]), axis=2)          # colonnes polynomiales
    S = (P - np.array(art["scaling"]["mean"])) / np.array(art["scaling"]["std"])
    return np.c_[S, np.ones(len(S))] @ np.array(art["theta"]).reshape(-1, 1)   # biais en dernier

ecart = float(np.max(np.abs(predire_depuis_json(artifact, X_test) - pred_test)))
print("Écart max avec les prédictions du notebook : %.2e DH" % ecart)
assert ecart < 1e-6, "Le JSON ne reproduit pas le notebook : vérifie powers / scaling / theta"

# --- 6) Sauvegarde ------------------------------------------------------------
with open("model_artifact.json", "w", encoding="utf-8") as f:
    json.dump(artifact, f, ensure_ascii=False, indent=2)
print("OK -> model_artifact.json (à placer dans data/model/ du projet)")

# --- 7) Exemple pour tester le backend avec le même mouton -------------------
inv = {"breed": {v: k for k, v in CODES_RACE.items()},
       "region": {v: k for k, v in CODES_REGION.items()},
       "gender": {v: k for k, v in CODES_GENRE.items()}}
payload = {}
for c, v in zip(noms, X_test[0]):
    a = NOM_VERS_API[c]
    if a in inv:                      payload[a] = inv[a][int(round(v))]
    elif a == "days_before_eid":      payload[a] = int(round(v))
    else:                             payload[a] = float(v)
print("\nCorps JSON à envoyer à POST /api/predictions :")
print(json.dumps(payload, ensure_ascii=False, indent=2))
print("Prix attendu (notebook) : %.2f DH" % pred_test[0, 0])

# Colab : téléchargement du fichier
from google.colab import files
files.download("model_artifact.json")
