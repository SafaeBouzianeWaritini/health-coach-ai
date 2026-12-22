import plotly.graph_objects as go
import streamlit as st

import ui
from src.foods import daily_meal_plan
from src.recommender import build_recommendation

WORKOUTS = {
    "Cardio": ("🏃", "Cardio"),
    "Strength": ("💪", "Musculation"),
    "HIIT": ("⚡", "HIIT"),
    "Yoga": ("🧘", "Yoga"),
}
PROTEIN_COLOR, CARB_COLOR, FAT_COLOR = "#0369A1", "#059669", "#D97706"


def bmi_category(bmi):
    if bmi < 18.5:
        return "Insuffisance pondérale"
    if bmi < 25:
        return "Corpulence normale"
    if bmi < 30:
        return "Surpoids"
    return "Obésité"


def new_meals():
    st.session_state["meal_seed"] = st.session_state.get("meal_seed", 42) + 1


def pct(value):
    return f"{value * 100:.1f} %".replace(".", ",")


# ---------- Garde-fous ----------
profile = st.session_state.get("profile")
if profile is None:
    ui.hero("Mes résultats", "Renseignez d'abord votre profil pour obtenir votre plan.")
    if st.button("Renseigner mon profil", type="primary"):
        st.switch_page("views/profil.py")
    st.stop()

level_model, calories_model = ui.get_models()
reco = build_recommendation(profile, level_model, calories_model)

if reco["errors"]:
    ui.hero("Mes résultats", "Votre profil nécessite une attention particulière.")
    for message in reco["errors"]:
        st.error(message)
    if st.button("Modifier mon profil", type="primary"):
        st.switch_page("views/profil.py")
    st.stop()

# ---------- En-tête et indicateurs clés ----------
level_label = ui.LEVEL_LABELS[reco["level"]]
ui.hero("Votre bilan personnalisé", f"Objectif : {profile['goal']} · Niveau estimé : {level_label}")

for message in reco["warnings"]:
    st.warning(message)

if profile["freq_days_week"] is None:
    level_sub = "Attribué par règle (débutant)"
else:
    level_sub = f"Probabilité estimée : {reco['level_proba'][reco['level']] * 100:.0f} %"

c1, c2, c3, c4 = st.columns(4)
with c1:
    ui.stat_card("Indice de masse corporelle", f"{reco['bmi']:.1f}".replace(".", ","),
                 bmi_category(reco["bmi"]), "#0369A1")
with c2:
    ui.stat_card("Calories cibles par jour", f"{ui.fmt(reco['target_kcal'])} kcal",
                 f"Dépense totale : {ui.fmt(reco['tdee'])} kcal")
with c3:
    ui.stat_card("Niveau estimé", level_label, level_sub, "#D97706")
with c4:
    origin = "estimée" if reco["fat_estimated"] else "renseignée"
    ui.stat_card("Masse grasse", f"{reco['fat_percentage']:.0f} %", f"Valeur {origin}", "#7C3AED")

# ---------- Nutrition ----------
ui.section("Votre nutrition", "Répartition quotidienne de vos calories en protéines, glucides et lipides.")
macros = reco["macros"]
left, right = st.columns([1, 1])
with left:
    fig = go.Figure(go.Pie(
        labels=["Protéines", "Glucides", "Lipides"],
        values=[macros["protein_g"] * 4, macros["carbs_g"] * 4, macros["fat_g"] * 9],
        hole=0.62, sort=False, textinfo="percent", textfont_color="#FFFFFF",
        marker=dict(colors=[PROTEIN_COLOR, CARB_COLOR, FAT_COLOR]),
        hovertemplate="%{label} : %{value:.0f} kcal<extra></extra>",
    ))
    fig.update_layout(
        height=320, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", legend=dict(orientation="h", y=-0.05),
        annotations=[dict(text=f"<b>{ui.fmt(reco['target_kcal'])}</b><br>kcal / jour",
                          x=0.5, y=0.5, showarrow=False, font=dict(size=17))],
    )
    st.plotly_chart(fig)
with right:
    ui.stat_card("Protéines", f"{macros['protein_g']} g", "Construction et maintien musculaire", PROTEIN_COLOR)
    st.write("")
    ui.stat_card("Glucides", f"{macros['carbs_g']} g", "Énergie pour l'entraînement", CARB_COLOR)
    st.write("")
    ui.stat_card("Lipides", f"{macros['fat_g']} g", "Hormones et absorption des vitamines", FAT_COLOR)

st.caption(f"Métabolisme de base : {ui.fmt(reco['bmr'])} kcal/jour. "
           f"Dépense totale estimée : {ui.fmt(reco['tdee'])} kcal/jour.")

# ---------- Entraînement ----------
plan = reco["plan"]
weekly_kcal = sum(s["kcal_met"] for s in plan)
ui.section("Votre programme de la semaine",
           f"{len(plan)} séances · environ {ui.fmt(weekly_kcal)} kcal dépensées sur la semaine.")

cols = st.columns(len(plan))
for col, s in zip(cols, plan):
    icon, name = WORKOUTS[s["type"]]
    with col:
        st.markdown(
            f'<div class="session"><div class="session-icon">{icon}</div>'
            f'<div class="session-title">Séance {s["séance"]}</div>'
            f'<div class="session-type">{name}</div>'
            f'<div class="session-meta">{s["durée_min"]} min</div>'
            f'<div class="session-kcal">≈ {s["kcal_met"]} kcal</div></div>',
            unsafe_allow_html=True,
        )

st.write("")
labels = [f"S{s['séance']} · {WORKOUTS[s['type']][1]}" for s in plan]
fig = go.Figure()
fig.add_bar(name="Formule MET (affichée ci-dessus)", x=labels,
            y=[s["kcal_met"] for s in plan], marker_color="#059669")
fig.add_bar(name="Modèle entraîné sur le dataset", x=labels,
            y=[s["kcal_ml"] for s in plan], marker_color="#94A3B8")
fig.update_layout(
    barmode="group", height=340, margin=dict(l=10, r=10, t=40, b=10),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    yaxis_title="kcal par séance", legend=dict(orientation="h", y=1.15),
)
st.plotly_chart(fig)
st.caption("Les deux estimations diffèrent : le modèle a appris les calories du dataset, "
           "qui ne distingue pas les types d'entraînement. La formule MET, issue de la "
           "littérature scientifique, est utilisée comme référence.")

# ---------- Repas ----------
ui.section("Idées de repas pour une journée",
           "Composées selon vos besoins, votre régime et vos allergies.")
foods = ui.get_foods()
meals = daily_meal_plan(
    foods, macros, reco["target_kcal"], diet=profile["diet"],
    allergies=profile["allergies"], seed=st.session_state.get("meal_seed", 42),
)

cols = st.columns(2)
for i, meal in enumerate(meals):
    items_html = "".join(
        f"<li><span>{it['aliment']}</span><b>{it['grammes']} g</b></li>" for it in meal["items"]
    ) or "<li>Aucun aliment compatible avec vos critères</li>"
    with cols[i % 2]:
        st.markdown(
            f'<div class="meal"><div class="meal-head"><h4>{meal["repas"]}</h4>'
            f'<span class="pill">{meal["kcal"]} kcal</span></div><ul>{items_html}</ul>'
            f'<div class="meal-macros">Protéines {meal["protein_g"]} g · '
            f'Glucides {meal["carbs_g"]} g · Lipides {meal["fat_g"]} g</div></div>',
            unsafe_allow_html=True,
        )

total_kcal = sum(m["kcal"] for m in meals)
total_protein = sum(m["protein_g"] for m in meals)
gap = (total_kcal - reco["target_kcal"]) / reco["target_kcal"]
st.caption(f"Total de la journée : {ui.fmt(total_kcal)} kcal pour une cible de "
           f"{ui.fmt(reco['target_kcal'])} kcal ({gap * 100:+.0f} %), "
           f"dont {total_protein} g de protéines pour {macros['protein_g']} g visés.")
if abs(gap) > 0.08 or total_protein < 0.8 * macros["protein_g"]:
    st.info("Vos besoins, votre régime ou vos allergies limitent le choix d'aliments de notre base : "
            "ce plan ne couvre pas entièrement vos besoins. Il s'agit d'une suggestion, "
            "à compléter.")
st.button("Proposer d'autres repas", on_click=new_meals, icon=":material/refresh:")
st.caption("Vérifiez toujours les étiquettes des produits : le filtre d'allergies est indicatif.")

# ---------- Explications ----------
metrics = ui.get_metrics()
level_m, cal_m = metrics.get("level", {}), metrics.get("calories", {})
with st.expander("Comprendre mes résultats"):
    st.markdown(
        "**Calories cibles.** Le métabolisme de base est calculé avec la formule de "
        "Mifflin-St Jeor, puis multiplié par un facteur d'activité. L'objectif ajuste "
        "ce total (−20 % pour perdre du poids, +10 % pour prendre du muscle) sans jamais "
        "descendre sous le métabolisme de base."
    )
    if level_m:
        st.markdown(
            f"**Niveau d'expérience.** Estimé par une régression logistique entraînée sur "
            f"{level_m['n_train']} profils. Sur {level_m['n_test']} profils jamais vus, "
            f"elle trouve le bon niveau dans {pct(level_m['accuracy'])} des cas."
        )
    if cal_m:
        st.markdown(
            f"**Calories d'une séance.** Le modèle de régression se trompe en moyenne de "
            f"{str(cal_m['mae']).replace('.', ',')} kcal (R² = "
            f"{str(cal_m['r2']).replace('.', ',')}) sur son jeu de test."
        )
    st.markdown(
        "**Limites.** Le niveau estimé dépend surtout de la fréquence et de la durée des "
        "séances. Les modèles n'ont appris que sur des adultes de 18 à 59 ans. Ce bilan est "
        "indicatif et ne remplace pas l'avis d'un professionnel de santé."
    )

if st.button("Modifier mon profil", icon=":material/edit:"):
    st.switch_page("views/profil.py")

ui.disclaimer()