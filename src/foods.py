import random
from pathlib import Path

import pandas as pd

FOODS_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "foods.csv"

DIET_RANK = {"omnivore": 0, "vegetarian": 1, "vegan": 2}

# (nom affiché, slot dans le CSV, part des besoins journaliers)
MEALS = [
    ("Petit-déjeuner", "breakfast", 0.25),
    ("Déjeuner", "main", 0.35),
    ("Collation", "snack", 0.10),
    ("Dîner", "main", 0.30),
]

PROTEIN_COVER = 0.85   # part des protéines du repas apportée par l'aliment protéiné
CARB_COVER = 0.90      # part des glucides du repas apportée par l'aliment glucidique
VEG_GRAMS = 150


def load_foods(path=FOODS_PATH):
    foods = pd.read_csv(path)
    foods["allergens"] = foods["allergens"].fillna("")
    return foods


def filter_foods(foods, diet="omnivore", allergies=()):
    mask = foods["diet"].map(DIET_RANK) >= DIET_RANK[diet]
    for allergy in allergies:
        mask &= ~foods["allergens"].str.split(";").apply(lambda lst: allergy in lst)
    return foods[mask]


def _round5(x):
    return int(round(x / 5) * 5)


def _pick(pool, role, rng, used):
    options = pool[pool["role"] == role]
    fresh = options[~options["name"].isin(used)]
    options = fresh if len(fresh) else options
    if options.empty:
        return None
    return options.iloc[rng.randrange(len(options))]


def _item(food, grams):
    f = grams / 100
    return {
        "aliment": food["name"], "grammes": grams,
        "kcal": food["kcal"] * f, "protein_g": food["protein"] * f,
        "carbs_g": food["carbs"] * f, "fat_g": food["fat"] * f,
    }


def _sum(items, key):
    return sum(i[key] for i in items)


def compose_meal(slot, share, macros, target_kcal, pool, rng, used):
    target = {k: v * share for k, v in macros.items()}
    slot_pool = pool[pool["slots"].str.contains(slot)]
    chosen = []   # liste de (aliment, grammes)

    def so_far(key):
        return sum(f[key] * g / 100 for f, g in chosen)

    # 1) aliment protéiné
    food = _pick(slot_pool, "protein", rng, used)
    if food is not None:
        grams = PROTEIN_COVER * target["protein_g"] / food["protein"] * 100
        chosen.append((food, grams))
        used.add(food["name"])

    # 2) aliment glucidique (on tient compte des glucides déjà apportés)
    food = _pick(slot_pool, "carb", rng, used)
    if food is not None:
        need = CARB_COVER * target["carbs_g"] - so_far("carbs")
        chosen.append((food, max(need, 0) / food["carbs"] * 100))
        used.add(food["name"])

    # 3) légume (repas principaux seulement)
    if slot == "main":
        food = _pick(slot_pool, "veg", rng, used)
        if food is not None:
            chosen.append((food, VEG_GRAMS))

    # 4) matière grasse : complète les lipides manquants
    food = _pick(slot_pool, "fat", rng, used)
    if food is not None:
        need = target["fat_g"] - so_far("fat")
        chosen.append((food, max(need, 0) / food["fat"] * 100))

    # 5) ajustement : on met le repas à l'échelle pour viser les calories du repas
    meal_kcal = so_far("kcal")
    if meal_kcal > 0:
        factor = min(max(share * target_kcal / meal_kcal, 0.75), 1.30)
        chosen = [(f, g * factor) for f, g in chosen]

    # 6) plafond de portion réaliste, arrondi à 5 g, suppression des quantités négligeables
    items = []
    for food, grams in chosen:
        grams = _round5(min(grams, food["max_g"]))
        if grams >= 5:
            items.append(_item(food, grams))
    return items


def daily_meal_plan(foods, macros, target_kcal, diet="omnivore", allergies=(), seed=42):
    pool = filter_foods(foods, diet, allergies)
    rng = random.Random(seed)
    used, plan = set(), []
    for label, slot, share in MEALS:
        items = compose_meal(slot, share, macros, target_kcal, pool, rng, used)
        plan.append({
            "repas": label, "items": items,
            "kcal": round(_sum(items, "kcal")),
            "protein_g": round(_sum(items, "protein_g")),
            "carbs_g": round(_sum(items, "carbs_g")),
            "fat_g": round(_sum(items, "fat_g")),
        })
    return plan