# ======================================================================
# 13. (Optionnel) Export des résultats réels pour la vidéo Manim
# À coller APRÈS les sections 7 à 10. Les nombres de la vidéo viennent de ce fichier,
# pas d'une saisie manuelle.
# ======================================================================
import json
import numpy as np

def _clean(o):
    if isinstance(o, dict):  return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_clean(v) for v in o]
    if isinstance(o, (np.floating, float)): return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, np.ndarray): return _clean(o.tolist())
    return o

video = {
    "n_total": int(len(df)), "n_train": int(len(X_train)), "n_test": int(len(X_test)),
    "features": list(noms), "seed": SEED,
    "degre_optimal": int(degre_optimal), "degre_bic": int(degre_bic),
    "learning_rates": LR, "iterations": ITERS,
    "cv_table": cv_table.reset_index().to_dict("records"),          # MSE train/val, BIC par degré
    "performance": perf.reset_index().to_dict("records"),           # train / test / référence
    "theta_final": theta.ravel(),                                    # biais en dernier
    "cost_history_final": historique[::10],                          # 1 point sur 10
    "cost_history_degree1": hist_1[::10],
    "poly_columns_by_degree": {d: int(cv_table.loc[d, "paramètres (k)"]) for d in degres},
    "regularisation": {
        "degre": DEGRE_REG, "grilles": GRILLES, "cv_mse": cv_reg,
        "meilleur_lambda": meilleur_lam,
        "tableau": tableau.reset_index().to_dict("records"),
    },
    "exemple_test": {                                                # un vrai mouton du jeu de test
        "x_brut": X_test[0], "prix_reel": float(y_test[0, 0]), "prix_predit": float(pred_test[0, 0]),
    },
}
with open("video_results.json", "w", encoding="utf-8") as f:
    json.dump(_clean(video), f, ensure_ascii=False, indent=2)
print("OK -> video_results.json")
try:
    from google.colab import files
    files.download("video_results.json")
except ImportError:
    pass
