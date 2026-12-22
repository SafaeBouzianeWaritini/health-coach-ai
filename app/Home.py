import streamlit as st

import ui

ui.configure()

pages = [
    st.Page("views/accueil.py", title="Accueil", icon=":material/home:",
            url_path="accueil", default=True),
    st.Page("views/profil.py", title="Mon profil", icon=":material/person:",
            url_path="profil"),
    st.Page("views/resultats.py", title="Mes résultats", icon=":material/monitoring:",
            url_path="resultats"),
]

page = st.navigation(pages)
ui.sidebar_summary()
page.run()