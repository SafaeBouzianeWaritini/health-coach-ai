from pathlib import Path

import joblib
import pandas as pd

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"

GOALS = ["Perdre du poids", "Maintenir", "Prendre du muscle"]

ACTIVITY_FACTORS = {
    "Sédentaire (peu ou pas d'exercice)": 1.2,
    "Légèrement actif (1-3 séances/sem.)": 1.375,
    "Modérément actif (3-5 séances/sem.)": 1.55,
    "Très actif (6-7 séances/sem.)": 1.725,
    "Extrêmement actif (travail physique + sport)": 1.9,
}

MET_VALUES = {"Cardio": 6.8, "HIIT": 8.0, "Strength": 3.5, "Yoga": 2.3}

GOAL_CALORIE_FACTOR = {"Perdre du poids": 0.80, "Maintenir": 1.00, "Prendre du muscle": 1.10}
PROTEIN_G_PER_KG = {"Perdre du poids": 2.0, "Maintenir": 1.6, "Prendre du muscle": 1.8}

SESSIONS_PER_WEEK = {1: 3, 2: 4, 3: 5}
SESSION_MINUTES = {1: 45, 2: 60, 3: 75}
WORKOUT_MIX = {
    "Perdre du poids": ["Cardio", "Strength", "HIIT", "Cardio", "Strength"],
    "Maintenir": ["Cardio", "Strength", "Yoga", "HIIT", "Strength"],
    "Prendre du muscle": ["Strength", "Strength", "Cardio", "Strength", "Yoga"],
}


def load_models():
    level_model = joblib.load(MODELS_DIR / "level_model.joblib")
    calories_model = joblib.load(MODELS_DIR / "calories_model.joblib")
    return level_model, calories_model


# ---------- Calculs scientifiques ----------

def compute_bmi(weight_kg, height_cm):
    return weight_kg / (height_cm / 100) ** 2


def compute_bmr(weight_kg, height_cm, age, gender):
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + 5 if gender == "Male" else base - 161


def estimate_body_fat(bmi, age, gender):
    sex = 1 if gender == "Male" else 0
    estimate = 1.20 * bmi + 0.23 * age - 10.8 * sex - 5.4
    return min(max(estimate, 10), 35)


def calorie_target(tdee, bmr, goal):
    return max(tdee * GOAL_CALORIE_FACTOR[goal], bmr)


def compute_macros(target_kcal, weight_kg, goal):
    protein_g = PROTEIN_G_PER_KG[goal] * weight_kg
    fat_g = 0.25 * target_kcal / 9
    carbs_g = max((target_kcal - protein_g * 4 - fat_g * 9) / 4, 0)
    return {"protein_g": round(protein_g), "fat_g": round(fat_g), "carbs_g": round(carbs_g)}


def calories_met(workout_type, weight_kg, hours):
    return MET_VALUES[workout_type] * weight_kg * hours


# ---------- Sécurité ----------

def check_profile(age, bmi, goal):
    """Retourne une liste d'erreurs bloquantes et une liste d'avertissements."""
    errors, warnings = [], []
    if age < 18:
        errors.append("Cette application est prévue pour les adultes (18 ans et plus).")
    if bmi < 18.5 and goal == "Perdre du poids":
        errors.append("Avec un IMC inférieur à 18,5, un objectif de perte de poids "
                      "n'est pas proposé. Parlez-en à un professionnel de santé.")
    if bmi >= 30:
        warnings.append("IMC élevé : consultez un médecin avant de commencer un programme intense.")
    return errors, warnings


# ---------- Modèles de machine learning ----------

def predict_level(level_model, p):
    row = pd.DataFrame([{
        "age": p["age"], "weight_kg": p["weight_kg"], "height_m": p["height_cm"] / 100,
        "fat_percentage": p["fat_percentage"], "freq_days_week": p["freq_days_week"],
        "session_hours": p["session_hours"], "gender": p["gender"],
    }])
    level = int(level_model.predict(row)[0])
    proba = {int(c): float(v) for c, v in zip(level_model.classes_,
                                              level_model.predict_proba(row)[0])}
    return level, proba


def predict_calories_ml(calories_model, p, level, workout_type, hours):
    row = pd.DataFrame([{
        "age": p["age"], "weight_kg": p["weight_kg"], "height_m": p["height_cm"] / 100,
        "fat_percentage": p["fat_percentage"], "session_hours": hours,
        "experience_level": level, "gender": p["gender"], "workout_type": workout_type,
    }])
    return float(calories_model.predict(row)[0])


# ---------- Plan d'entraînement ----------

def weekly_plan(level, goal, weight_kg, calories_model, p):
    hours = SESSION_MINUTES[level] / 60
    plan = []
    for i, workout in enumerate(WORKOUT_MIX[goal][:SESSIONS_PER_WEEK[level]], start=1):
        if level == 1 and workout == "HIIT":
            workout = "Cardio"  # pas de HIIT pour les débutants
        plan.append({
            "séance": i,
            "type": workout,
            "durée_min": SESSION_MINUTES[level],
            "kcal_met": round(calories_met(workout, weight_kg, hours)),
            "kcal_ml": round(predict_calories_ml(calories_model, p, level, workout, hours)),
        })
    return plan


# ---------- Fonction principale ----------

def build_recommendation(p, level_model, calories_model):
    p = dict(p)
    bmi = compute_bmi(p["weight_kg"], p["height_cm"])

    errors, warnings = check_profile(p["age"], bmi, p["goal"])
    if errors:
        return {"errors": errors}

    # --- domaine de validité : plages vues par les modèles à l'entraînement ---
    trains = p.get("freq_days_week") is not None
    ranges = {
        "age": ("Âge", 18, 59),
        "weight_kg": ("Poids (kg)", 40, 130),
        "height_cm": ("Taille (cm)", 150, 200),
    }
    if trains:
        ranges["freq_days_week"] = ("Séances par semaine", 2, 5)
        ranges["session_hours"] = ("Durée de séance (h)", 0.5, 2.0)
    for key, (label, low, high) in ranges.items():
        if not low <= p[key] <= high:
            warnings.append(f"{label} hors de la plage d'entraînement ({low} à {high}) : "
                            "prédictions moins fiables.")

    fat_estimated = p.get("fat_percentage") is None
    if fat_estimated:
        p["fat_percentage"] = estimate_body_fat(bmi, p["age"], p["gender"])
        warnings.append("Pourcentage de graisse estimé : le niveau prédit est moins fiable.")

    bmr = compute_bmr(p["weight_kg"], p["height_cm"], p["age"], p["gender"])
    tdee = bmr * ACTIVITY_FACTORS[p["activity"]]
    target = calorie_target(tdee, bmr, p["goal"])

    if trains:
        level, proba = predict_level(level_model, p)
    else:
        level, proba = 1, {1: 1.0, 2: 0.0, 3: 0.0}
        warnings.append("Débutant : niveau 1 attribué par règle "
                        "(le modèle ne couvre que 2 à 5 séances par semaine).")

    return {
        "errors": [],
        "warnings": warnings,
        "bmi": round(bmi, 1),
        "fat_percentage": round(p["fat_percentage"], 1),
        "fat_estimated": fat_estimated,
        "bmr": round(bmr),
        "tdee": round(tdee),
        "target_kcal": round(target),
        "macros": compute_macros(target, p["weight_kg"], p["goal"]),
        "level": level,
        "level_proba": proba,
        "plan": weekly_plan(level, p["goal"], p["weight_kg"], calories_model, p),
    }