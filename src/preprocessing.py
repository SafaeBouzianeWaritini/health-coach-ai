from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Modèle A : estimer le niveau (classification)
LEVEL_TARGET = "experience_level"
LEVEL_NUM = ["age", "weight_kg", "height_m", "fat_percentage",
             "freq_days_week", "session_hours"]
LEVEL_CAT = ["gender"]
LEVEL_FEATURES = LEVEL_NUM + LEVEL_CAT

# Modèle B : estimer les calories (régression)
CAL_TARGET = "calories_burned"
CAL_NUM = ["age", "weight_kg", "height_m", "fat_percentage",
           "session_hours", "experience_level"]
CAL_CAT = ["gender", "workout_type"]
CAL_FEATURES = CAL_NUM + CAL_CAT


def build_preprocessor(numeric, categorical):
    return ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
    ])