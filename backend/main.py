
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


# Load the saved ML artifacts
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

OGD_API_KEY = os.getenv("OGD_API_KEY")

MODEL_PATH = BASE_DIR / "models" / "crop_recommendation_artifacts.pkl"

artifacts = joblib.load(MODEL_PATH)

classifier = artifacts["classifier"]
anomaly_detector = artifacts["anomaly_detector"]
feature_min = artifacts["feature_min"]
feature_max = artifacts["feature_max"]
feature_names = artifacts["feature_names"]


# Create FastAPI application
app = FastAPI(
    title="Crop Recommendation API",
    description="API for recommending suitable crops using Machine Learning",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)
# Serve historical market analysis charts
app.mount(
    "/market-charts",
    StaticFiles(directory=BASE_DIR / "market_analysis_charts"),
    name="market-charts"
)

# Define the seven input features
class CropInput(BaseModel):
    N: float
    P: float
    K: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float


# Home route
@app.get("/", response_class=FileResponse)
def home():
    return FileResponse(BASE_DIR / "templates" / "index.html")


# Prediction route
@app.post("/predict")
def predict_crop(data: CropInput):

    input_data = data.model_dump()

    # Arrange inputs in the correct feature order
    input_df = pd.DataFrame(
        [[input_data[feature] for feature in feature_names]],
        columns=feature_names
    )

    # Validate input ranges
    for feature in feature_names:

        if input_data[feature] < feature_min[feature]:
            raise HTTPException(
                status_code=422,
                detail=f"{feature} is below the minimum allowed value."
            )

        if input_data[feature] > feature_max[feature]:
            raise HTTPException(
                status_code=422,
                detail=f"{feature} is above the maximum allowed value."
            )

    # Check for unusual input combinations
    anomaly_result = anomaly_detector.predict(input_df)[0]

    # Predict crop probabilities
    probabilities = classifier.predict_proba(input_df)[0]

    # Get the top three crop predictions
    top_indices = probabilities.argsort()[-3:][::-1]

    top_three = []

    for index in top_indices:
        top_three.append({
            "crop": str(classifier.classes_[index]),
            "probability": round(float(probabilities[index]) * 100, 2)
        })

    return {
        "recommended_crop": top_three[0]["crop"],
        "top_three": top_three,
        "anomaly_warning": bool(anomaly_result == -1),
        "message": (
            "Warning: This combination of values appears unusual."
            if anomaly_result == -1
            else "Prediction completed successfully."
        )
    }


# Market analysis endpoint
@app.get("/market-analysis/{crop_name}")
def get_market_analysis(crop_name: str):

    # Allow only crops for which we have market charts
    market_crops = {
        "maize": "Maize",
        "cotton": "Cotton",
        "turmeric": "Turmeric"
    }

    crop_key = crop_name.strip().lower()

    # Check whether historical market data exists for this crop
    if crop_key not in market_crops:
        return {
            "available": False,
            "message": "Historical market data is currently unavailable for this crop."
        }

    # Read the AGMARKNET historical dataset
    market_df = pd.read_csv(
        BASE_DIR / "agmarknet_history_2020.csv"
    )

    # Select the requested crop
    crop_data = market_df[
        market_df["Crop"].str.lower() == crop_key
    ].copy()

    # Convert values into numeric format
    crop_data["Month"] = pd.to_numeric(
        crop_data["Month"], errors="coerce"
    )
    crop_data["Price_Per_Quintal"] = pd.to_numeric(
        crop_data["Price_Per_Quintal"], errors="coerce"
    )
    crop_data["Total_Arrivals"] = pd.to_numeric(
        crop_data["Total_Arrivals"], errors="coerce"
    )

    # Arrange data from January to December
    monthly_data = crop_data.set_index("Month").reindex(range(1, 13))

    months = []

    for month_number, row in monthly_data.iterrows():

        price = row["Price_Per_Quintal"]
        arrivals = row["Total_Arrivals"]

        months.append({
            "month": int(month_number),
            "price_per_quintal": (
                None if pd.isna(price) else float(price)
            ),
            "total_arrivals": (
                None if pd.isna(arrivals) else float(arrivals)
            )
        })

    # Count available records
    price_count = monthly_data["Price_Per_Quintal"].count()
    arrivals_count = monthly_data["Total_Arrivals"].count()

    has_data = price_count > 0 or arrivals_count > 0

    return {
        "available": bool(has_data),
        "crop": market_crops[crop_key],
        "state": "Telangana",
        "year": 2020,
        "source": "AGMARKNET",
        "price_unit": "Rs. per Quintal",
        "arrivals_description": "Total arrivals as reported by AGMARKNET",
        "data_available": {
            "prices": int(price_count),
            "arrivals": int(arrivals_count)
        },
        "months": months,
        "charts": {
            "price": f"/market-charts/{crop_key}_price_2020.png",
            "arrivals": f"/market-charts/{crop_key}_arrivals_2020.png"
        },
        "message": (
            "Historical market data loaded successfully."
            if has_data
            else "No historical market records are available for this crop."
        )
    }
