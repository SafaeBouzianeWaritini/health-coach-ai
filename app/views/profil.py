import streamlit as st

import ui
from src.recommender import ACTIVITY_FACTORS, GOALS

GENDERS = {"Homme": "Male", "Femme": "Female"}
DIETS = {"Omnivore": "omnivore", "Végétarien": "vegetarian", "Végan": "vegan"}
ALLERGENS = {"Lactose": "lactose", "Gluten": "gluten", "Fruits à coque": "nuts",
             "Œufs": "egg", "Poisson": "fish", "Soja": "soy"}

# Valeurs précédemment saisies (pour modifier un profil sans tout ressaisir)
prev = st.session_state.get("profile", {})

ui.hero("Mon profil", "Quelques informations pour personnaliser votre plan.")

# ---------- 1. Informations physiques ----------
with st.container(border=True):
    st.subheader("1. Informations physiques")
    gender_label = st.radio("Sexe", list(GENDERS), horizontal=True,
                            index=1 if prev.get("gender") == "Female" else 0)
    c1, c2, c3 = st.columns(3)
    age = c1.slider("Âge (ans)", 18, 59, prev.get("age", 30))
    weight = c2.slider("Poids (kg)", 40, 130, prev.get("weight_kg", 70))
    height = c3.slider("Taille (cm)", 150, 200, prev.get("height_cm", 175))

    knows_fat = st.toggle("Je connais mon pourcentage de masse grasse",
                          value=prev.get("fat_percentage") is not None)
    if knows_fat:
        fat = st.slider("Masse grasse (%)", 10, 35, int(prev.get("fat_percentage") or 22))
    else:
        fat = None
        st.caption("Sans cette valeur, elle sera estimée à partir de votre IMC, "
                   "de votre âge et de votre sexe (moins précis).")

# ---------- 2. Entraînement ----------
with st.container(border=True):
    st.subheader("2. Entraînement")
    trains = st.toggle("Je m'entraîne déjà régulièrement",
                       value=prev.get("freq_days_week") is not None)
    if trains:
        c1, c2 = st.columns(2)
        freq = c1.slider("Séances par semaine", 2, 5, prev.get("freq_days_week") or 3)
        hours = c2.slider("Durée d'une séance (heures)", 0.5, 2.0,
                          float(prev.get("session_hours") or 1.0), step=0.25)
    else:
        freq, hours = None, None
    activities = list(ACTIVITY_FACTORS)
    activity = st.selectbox(
        "Niveau d'activité quotidien (travail, déplacements, sport)", activities,
        index=activities.index(prev["activity"]) if prev.get("activity") in activities else 1,
    )

# ---------- 3. Objectif et alimentation ----------
with st.container(border=True):
    st.subheader("3. Objectif et alimentation")
    goal = st.radio("Objectif", GOALS, horizontal=True,
                    index=GOALS.index(prev["goal"]) if prev.get("goal") in GOALS else 0)
    c1, c2 = st.columns(2)
    diet_label = c1.selectbox(
        "Régime alimentaire", list(DIETS),
        index=next((i for i, v in enumerate(DIETS.values()) if v == prev.get("diet")), 0),
    )
    allergy_labels = c2.multiselect(
        "Allergies ou intolérances", list(ALLERGENS),
        default=[label for label, code in ALLERGENS.items()
                 if code in prev.get("allergies", [])],
    )

st.write("")
if st.button("Calculer mon plan", type="primary", icon=":material/arrow_forward:"):
    st.session_state["profile"] = {
        "age": age,
        "gender": GENDERS[gender_label],
        "weight_kg": weight,
        "height_cm": height,
        "fat_percentage": fat,
        "freq_days_week": freq,
        "session_hours": hours,
        "activity": activity,
        "goal": goal,
        "diet": DIETS[diet_label],
        "allergies": [ALLERGENS[a] for a in allergy_labels],
    }
    st.session_state["meal_seed"] = 42
    st.switch_page("views/resultats.py")

ui.disclaimer()