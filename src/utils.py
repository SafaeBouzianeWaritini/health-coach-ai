from pathlib import Path
import pandas as pd

RAW_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "gym_members_exercise_tracking.csv"

def load_data(path=RAW_PATH):
    df = pd.read_csv(path)
    df = df.rename(columns={
        "Weight (kg)": "weight_kg",
        "Height (m)": "height_m",
        "Session_Duration (hours)": "session_hours",
        "Water_Intake (liters)": "water_l",
        "Workout_Frequency (days/week)": "freq_days_week",
    })
    df.columns = df.columns.str.lower()
    return df