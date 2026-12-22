# Coach Santé IA

Application Streamlit qui recommande un plan de nutrition et d'entraînement
selon le profil de l'utilisateur (projet du module Technologies IA).

## Installation
pip install -r requirements.txt

## Lancement
streamlit run app/Home.py

## Données
Les modèles sont entraînés sur le Gym Members Exercise Dataset (Kaggle, Vala Khorasani).
Pour réentraîner : télécharger le CSV, le placer dans data/raw/ sous le nom
gym_members_exercise_tracking.csv, puis lancer : python -m src.train

Projet pédagogique : ne remplace pas l'avis d'un professionnel de santé.
