"""Train the Alpha Predictor model and save it to model/alpha_model.joblib"""
import json
from datetime import date

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

CURRENT_YEAR = date.today().year

df = pd.read_csv("data/car_data.csv")
df["Car_Name"] = df["Car_Name"].str.strip().str.lower()
df["Age"] = CURRENT_YEAR - df["Year"]

NUM = ["Present_Price", "Driven_kms", "Age", "Owner"]
CAT = ["Fuel_Type", "Selling_type", "Transmission"]
FEATURES = NUM + CAT

X, y = df[FEATURES], df["Selling_Price"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

prep = ColumnTransformer(
    [("cat", OneHotEncoder(handle_unknown="ignore"), CAT)], remainder="passthrough"
)

candidates = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=300, random_state=42),
    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=300, learning_rate=0.05, max_depth=3, random_state=42
    ),
}

results = {}
best_name, best_pipe, best_r2 = None, None, -np.inf
for name, est in candidates.items():
    pipe = Pipeline([("prep", prep), ("model", est)])
    cv = cross_val_score(pipe, X_train, y_train, cv=5, scoring="r2").mean()
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    r2, mae = r2_score(y_test, pred), mean_absolute_error(y_test, pred)
    results[name] = {"cv_r2": round(cv, 3), "test_r2": round(r2, 3), "test_mae_lakhs": round(mae, 3)}
    print(f"{name:18s} CV R2={cv:.3f}  Test R2={r2:.3f}  MAE={mae:.3f} lakh")
    if cv > best_r2:
        best_name, best_pipe, best_r2 = name, pipe, cv

# Refit the winner on all data for the final model
best_pipe.fit(X, y)
joblib.dump(best_pipe, "model/alpha_model.joblib")

meta = {
    "best_model": best_name,
    "metrics": results,
    "current_year": CURRENT_YEAR,
    "year_min": int(df["Year"].min()),
    "year_max": int(df["Year"].max()),
    "price_max": float(df["Present_Price"].max()),
    "kms_max": int(df["Driven_kms"].max()),
    "car_names": sorted(df["Car_Name"].unique().tolist()),
    "rows": int(len(df)),
}
with open("model/meta.json", "w") as f:
    json.dump(meta, f, indent=2)

print(f"\nSaved best model: {best_name}")
