import streamlit as st

import ui

ui.hero(
    "Coach Santé IA",
    "Un plan de nutrition et d'entraînement personnalisé, calculé à partir de votre profil.",
)

col1, col2, col3 = st.columns(3)
with col1:
    ui.card("🧠", "Niveau estimé par IA",
            "Un modèle de classification estime votre niveau d'expérience (1 à 3) "
            "à partir de votre profil et de vos habitudes.")
with col2:
    ui.card("🥗", "Nutrition sur mesure",
            "Besoins en calories (formule de Mifflin-St Jeor), répartition des macros "
            "et idées de repas adaptées à votre régime.")
with col3:
    ui.card("📅", "Programme hebdomadaire",
            "Des séances adaptées à votre objectif, avec une estimation des calories brûlées.")

ui.section("Comment ça marche ?")
s1, s2, s3 = st.columns(3)
with s1:
    st.markdown('<div class="step"><div class="step-num">1</div><div><b>Votre profil</b>'
                "<span>Renseignez vos informations et votre objectif.</span></div></div>",
                unsafe_allow_html=True)
with s2:
    st.markdown('<div class="step"><div class="step-num">2</div><div><b>Votre bilan</b>'
                "<span>Obtenez vos besoins, vos macros et votre niveau.</span></div></div>",
                unsafe_allow_html=True)
with s3:
    st.markdown('<div class="step"><div class="step-num">3</div><div><b>Votre plan</b>'
                "<span>Suivez votre programme et vos idées de repas.</span></div></div>",
                unsafe_allow_html=True)

st.write("")
if st.button("Commencer mon bilan", type="primary", icon=":material/arrow_forward:"):
    st.switch_page("views/profil.py")

ui.disclaimer()