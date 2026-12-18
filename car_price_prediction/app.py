"""Alpha Predictor - used car price prediction website."""
import json
from datetime import date

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

model = joblib.load("model/alpha_model.joblib")
with open("model/meta.json") as f:
    meta = json.load(f)

# Typical ex-showroom price per car model, used to auto-fill the form
_df = pd.read_csv("data/car_data.csv")
_df["Car_Name"] = _df["Car_Name"].str.strip().str.lower()
CAR_PRICES = _df.groupby("Car_Name")["Present_Price"].median().round(2).to_dict()
CURRENT_YEAR = date.today().year


@app.route("/")
def home():
    cars = [{"name": n, "price": CAR_PRICES[n]} for n in meta["car_names"]]
    return render_template("index.html", cars=cars, meta=meta, current_year=CURRENT_YEAR)


@app.route("/predict", methods=["POST"])
def predict():
    try:
        d = request.get_json(force=True)
        year = int(d["year"])
        row = pd.DataFrame(
            [
                {
                    "Present_Price": float(d["present_price"]),
                    "Driven_kms": int(d["kms"]),
                    "Age": CURRENT_YEAR - year,
                    "Owner": int(d["owner"]),
                    "Fuel_Type": d["fuel"],
                    "Selling_type": d["seller"],
                    "Transmission": d["transmission"],
                }
            ]
        )
        if row.loc[0, "Present_Price"] <= 0 or row.loc[0, "Driven_kms"] < 0 or year > CURRENT_YEAR:
            raise ValueError("Please check the values you entered.")

        price = max(float(model.predict(row)[0]), 0.1)
        mae = meta["metrics"][meta["best_model"]]["test_mae_lakhs"]
        low, high = max(price - mae, 0.05), price + mae
        return jsonify(
            ok=True,
            price=round(price, 2),
            low=round(low, 2),
            high=round(high, 2),
            retained=round(price / row.loc[0, "Present_Price"] * 100),
        )
    except (KeyError, ValueError, TypeError) as e:
        return jsonify(ok=False, error=str(e) or "Invalid input"), 400


if __name__ == "__main__":
    app.run(debug=True)
