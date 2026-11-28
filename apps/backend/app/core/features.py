"""Single source of truth for the model's input features.

These names/values mirror the frontend form (apps/frontend/src/types/prediction.ts).
If your notebook uses different features, change them HERE, in the schema,
and in the frontend types together.
"""

BREEDS = ("Sardi", "Timahdite", "Beni Guil", "D'man", "Boujaad", "Autre")
GENDERS = ("Mâle", "Femelle")
REGIONS = (
    "Tanger-Tétouan-Al Hoceïma",
    "L'Oriental",
    "Fès-Meknès",
    "Rabat-Salé-Kénitra",
    "Béni Mellal-Khénifra",
    "Casablanca-Settat",
    "Marrakech-Safi",
    "Drâa-Tafilalet",
    "Souss-Massa",
    "Guelmim-Oued Noun",
    "Laâyoune-Sakia El Hamra",
    "Dakhla-Oued Ed-Dahab",
)

NUMERIC_FEATURES = (
    "weight_kg",
    "age_months",
    "days_before_eid",
    "demand_index",
    "rainfall_index",
    "livestock_supply",
    "purchasing_power",
)
# categorical feature -> allowed values
CATEGORICAL_FEATURES: dict[str, tuple[str, ...]] = {
    "breed": BREEDS,
    "gender": GENDERS,
    "region": REGIONS,
}
ALL_FEATURES = NUMERIC_FEATURES + tuple(CATEGORICAL_FEATURES)
