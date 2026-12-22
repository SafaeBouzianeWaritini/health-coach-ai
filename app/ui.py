"""Fonctions partagées par toutes les pages de l'application."""
import json
import sys
from pathlib import Path

import streamlit as st

# Permet d'écrire "from src... import ..." depuis n'importe quelle page
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.foods import load_foods            # noqa: E402
from src.recommender import load_models     # noqa: E402

ASSETS = Path(__file__).resolve().parent / "assets"
METRICS_PATH = ROOT / "models" / "metrics.json"

LEVEL_LABELS = {1: "Débutant", 2: "Intermédiaire", 3: "Avancé"}


def configure():
    """Configuration globale : à appeler une seule fois, dans Home.py."""
    st.set_page_config(page_title="Coach Santé IA", page_icon="🏋️", layout="wide")
    st.logo(str(ASSETS / "logo.svg"), icon_image=str(ASSETS / "icon.svg"), size="large")
    css = (ASSETS / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def sidebar_summary():
    """Petit résumé du profil, affiché sous le menu."""
    profile = st.session_state.get("profile")
    if profile:
        sexe = "Femme" if profile["gender"] == "Female" else "Homme"
        text = (f"{sexe}, {profile['age']} ans<br>{profile['weight_kg']} kg · "
                f"{profile['height_cm']} cm<br>Objectif : {profile['goal']}")
    else:
        text = "Aucun profil renseigné pour le moment."
    with st.sidebar:
        st.markdown(
            f'<div class="side-card"><div class="side-label">Votre profil</div>'
            f'<div class="side-text">{text}</div></div>',
            unsafe_allow_html=True,
        )


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


def card(icon, title, text):
    st.markdown(f'<div class="card"><div class="icon">{icon}</div>'
                f"<h3>{title}</h3><p>{text}</p></div>", unsafe_allow_html=True)


def stat_card(label, value, sub="", accent="#059669"):
    st.markdown(
        f'<div class="stat" style="border-top-color:{accent}">'
        f'<div class="stat-label">{label}</div><div class="stat-value">{value}</div>'
        f'<div class="stat-sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def section(title, subtitle=""):
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(f'<div class="section"><h2>{title}</h2>{sub}</div>', unsafe_allow_html=True)


def disclaimer():
    st.markdown(
        '<div class="disclaimer"><b>Avertissement :</b> cette application est un projet '
        "pédagogique. Elle ne remplace pas l'avis d'un médecin, d'un diététicien ou d'un "
        "coach diplômé.</div>",
        unsafe_allow_html=True,
    )


def fmt(n):
    """1234 -> '1 234'"""
    return f"{n:,}".replace(",", " ")


@st.cache_resource
def get_models():
    return load_models()


@st.cache_data
def get_foods():
    return load_foods()


@st.cache_data
def get_metrics():
    if METRICS_PATH.exists():
        return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    return {}