# Exporting the trained model from the notebook

The backend never retrains. It loads one JSON file, `data/model/model_artifact.json`, and
reproduces the notebook's inference exactly:

```
raw inputs -> encode -> polynomial columns (PolynomialFeatures.powers_) -> (x - mean) / std -> append bias 1 -> X · theta
```

## Steps

1. Open `notebooks/export_model_cell.py` and paste it in a NEW cell at the end of the notebook.
2. `RACE_PAR_CODE` and `REGION_PAR_CODE` are already filled with the team convention described in `docs/data-provenance.md`
   (the dataset has no legend). Edit them if you find the real legend. Categories absent from the CSV are not supported.
3. Run the cell. It rebuilds the predictions of the test set from the JSON and stops if they differ
   from the notebook (`assert ecart < 1e-6`), saves `model_artifact.json`, and prints a JSON request body
   plus the notebook's expected price for the same sheep.
4. Put the file in `data/model/`, then validate and compare:

```bash
uv run --directory apps/backend python -m app.ml.check_artifact ../../data/model/model_artifact.json
```

Restart the backend, check `GET /api/health` (`model_loaded: true`), send the printed request body to
`POST /api/predictions`: the price must equal the notebook's (rounded to 2 decimals).

## File format

| Key | Meaning |
|---|---|
| `raw_features` | API names in the notebook's column order (the order of `X`) |
| `categorical_encoders` | `breed`, `gender`, `region`: `{"type":"ordinal","mapping":{name: code}}` (codes of the notebook). `one_hot` is also supported |
| `polynomial.powers` | `poly.powers_`: one row per polynomial column, one exponent per input feature |
| `scaling` | `scaler_p.mean_` and `scaler_p.scale_` (fitted on the TRAIN polynomial columns) |
| `theta` | trained parameters, **bias last** (as `add_bias`) |
| `metadata` | free information (metrics, seed, training ranges), not used to predict |

The backend rejects inconsistent files (wrong lengths, unknown features, categories of the form
without a code, std = 0) and reports why in `/api/health`.

## Cautions

- The model is only valid inside the training ranges. The website reads `train_ranges` from `GET /api/health`
  and limits the weight, age, days and the four market indices to them. The backend itself only rejects
  negative or non-finite values.
- The four market inputs are dataset indices (`demand_index`, `rainfall_index`, `livestock_supply`,
  `purchasing_power`), on the scales of `sheep_morocco.csv`, not percentages or millimetres.
