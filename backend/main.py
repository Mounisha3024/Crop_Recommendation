
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException,Query
from pydantic import BaseModel, Field
from backend.database import get_db_connection
from mysql.connector import Error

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

# Model for adding a new crop
class CropCreate(BaseModel):
    crop_name: str = Field(min_length=1, max_length=100)
    season: str | None = Field(default=None, max_length=50)
    duration_days: int | None = Field(default=None, gt=0)
    description: str | None = None
# Model for updating an existing crop
class CropUpdate(BaseModel):
    crop_name: str | None = Field(default=None, min_length=1, max_length=100)
    season: str | None = Field(default=None, max_length=50)
    duration_days: int | None = Field(default=None, gt=0)
    description: str | None = None
# Home route
@app.get("/", response_class=FileResponse)
def home():
    return FileResponse(BASE_DIR / "templates" / "index.html")

# Add a new crop to the database
@app.post("/crops")
def add_crop(data: CropCreate):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        crop_name = data.crop_name.strip()

        if not crop_name:
            raise HTTPException(
                status_code=400,
                detail="Crop name cannot be empty."
            )

        cursor.execute(
            "SELECT crop_id FROM crops WHERE LOWER(crop_name) = LOWER(%s)",
            (crop_name,)
        )

        if cursor.fetchone():
            raise HTTPException(
                status_code=409,
                detail="This crop already exists."
            )

        cursor.execute("""
            INSERT INTO crops
            (crop_name, season, duration_days, description)
            VALUES (%s, %s, %s, %s)
        """, (
            crop_name,
            data.season,
            data.duration_days,
            data.description
        ))

        connection.commit()

        return {
            "success": True,
            "message": "Crop added successfully!",
            "crop_id": cursor.lastrowid,
            "crop_name": crop_name
        }

    except HTTPException:
        raise

    except Exception as error:
        if connection:
            connection.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to add crop: {str(error)}"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# Get all crops from the database
@app.get("/crops")
def get_all_crops():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT crop_id, crop_name, season, duration_days, description
            FROM crops
            ORDER BY crop_id
        """)

        crops = cursor.fetchall()

        return {
            "success": True,
            "total_crops": len(crops),
            "crops": crops
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve crops: {str(error)}"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
# Update an existing crop
@app.put("/crops/{crop_id}")
def update_crop(crop_id: int, data: CropUpdate):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Check whether the crop exists
        cursor.execute(
            "SELECT crop_id FROM crops WHERE crop_id = %s",
            (crop_id,)
        )

        if not cursor.fetchone():
            raise HTTPException(
                status_code=404,
                detail="Crop not found."
            )

        # Get only the fields provided by the user
        updates = data.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=400,
                detail="Provide at least one field to update."
            )

        if "crop_name" in updates:
            if updates["crop_name"] is None:
                raise HTTPException(
                    status_code=400,
                    detail="Crop name cannot be empty."
                )

            updates["crop_name"] = updates["crop_name"].strip()

            if not updates["crop_name"]:
                raise HTTPException(
                    status_code=400,
                    detail="Crop name cannot be empty."
                )

            # Check for duplicate crop names
            cursor.execute(
                """
                SELECT crop_id FROM crops
                WHERE LOWER(crop_name) = LOWER(%s)
                AND crop_id != %s
                """,
                (updates["crop_name"], crop_id)
            )

            if cursor.fetchone():
                raise HTTPException(
                    status_code=409,
                    detail="Another crop already has this name."
                )

        # Update the provided fields
        set_clause = ", ".join(
            f"{column} = %s" for column in updates
        )

        values = list(updates.values())
        values.append(crop_id)

        cursor.execute(
            f"UPDATE crops SET {set_clause} WHERE crop_id = %s",
            tuple(values)
        )

        connection.commit()

        return {
            "success": True,
            "message": "Crop updated successfully!",
            "crop_id": crop_id,
            "updated_fields": updates
        }

    except HTTPException:
        raise

    except Exception as error:
        if connection:
            connection.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to update crop: {str(error)}"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
# Delete a crop from the database
@app.delete("/crops/{crop_id}")
def delete_crop(crop_id: int):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Check whether the crop exists
        cursor.execute(
            "SELECT crop_id, crop_name FROM crops WHERE crop_id = %s",
            (crop_id,)
        )

        crop = cursor.fetchone()

        if not crop:
            raise HTTPException(
                status_code=404,
                detail="Crop not found."
            )

        # Delete the crop
        cursor.execute(
            "DELETE FROM crops WHERE crop_id = %s",
            (crop_id,)
        )

        connection.commit()

        return {
            "success": True,
            "message": "Crop deleted successfully!",
            "deleted_crop_id": crop_id,
            "deleted_crop_name": crop["crop_name"]
        }

    except HTTPException:
        raise

    except Error as error:
        if connection:
            connection.rollback()

        if error.errno in (1217, 1451):
            raise HTTPException(
                status_code=409,
                detail="Cannot delete this crop because it is used in existing predictions or market records."
            )

        raise HTTPException(
            status_code=500,
            detail=f"Unable to delete crop: {str(error)}"
        )

    except Exception as error:
        if connection:
            connection.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to delete crop: {str(error)}"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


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

    # Save prediction details in MySQL
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Find the crop ID using the predicted crop name
        cursor.execute(
            "SELECT crop_id FROM crops WHERE LOWER(crop_name) = LOWER(%s)",
            (top_three[0]["crop"],)
        )

        crop_row = cursor.fetchone()

        if crop_row is None:
            raise HTTPException(
                status_code=500,
                detail="Predicted crop was not found in the crops table."
            )

        crop_id = crop_row[0]

        # Save prediction with its crop ID
        query = """
            INSERT INTO predictions (
                nitrogen, phosphorus, potassium,
                temperature, humidity, ph, rainfall,
                predicted_crop, crop_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            input_data["N"],
            input_data["P"],
            input_data["K"],
            input_data["temperature"],
            input_data["humidity"],
            input_data["ph"],
            input_data["rainfall"],
            top_three[0]["crop"],
            crop_id
        )

        cursor.execute(query, values)
        connection.commit()

        print("Prediction saved successfully in MySQL!")

    except HTTPException:
        if connection is not None:
            connection.rollback()
        raise

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("Database save failed:", error)

        raise HTTPException(
            status_code=500,
            detail="Prediction was generated but could not be saved."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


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

    market_crops = {
        "maize": "Maize",
        "cotton": "Cotton",
        "turmeric": "Turmeric"
    }

    crop_key = crop_name.strip().lower()

    if crop_key not in market_crops:
        return {
            "available": False,
            "message": "Historical market data is currently unavailable for this crop."
        }

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                month,
                price_per_quintal,
                total_arrivals
            FROM market_prices
            WHERE LOWER(crop_name) = %s
              AND year = 2020
            ORDER BY month
        """, (crop_key,))

        rows = cursor.fetchall()

        monthly_lookup = {
            row["month"]: row for row in rows
        }

        months = []

        for month_number in range(1, 13):
            row = monthly_lookup.get(month_number, {})

            price = row.get("price_per_quintal")
            arrivals = row.get("total_arrivals")

            months.append({
                "month": month_number,
                "price_per_quintal": (
                    None if price is None else float(price)
                ),
                "total_arrivals": (
                    None if arrivals is None else float(arrivals)
                )
            })

        price_count = sum(
            row["price_per_quintal"] is not None
            for row in months
        )

        arrivals_count = sum(
            row["total_arrivals"] is not None
            for row in months
        )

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
                "prices": price_count,
                "arrivals": arrivals_count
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

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve market data: {str(error)}"
        )

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
# Prediction history endpoint
@app.get("/prediction-history")
def get_prediction_history(limit: int = Query(default=10, ge=1, le=100)):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                prediction_id,
                nitrogen,
                phosphorus,
                potassium,
                temperature,
                humidity,
                ph,
                rainfall,
                predicted_crop,
                prediction_date
            FROM predictions
            ORDER BY prediction_date DESC
            LIMIT %s
        """

        cursor.execute(query, (limit,))
        predictions = cursor.fetchall()

        return {
            "count": len(predictions),
            "predictions": predictions
        }

    except Exception as error:
        print("Prediction history retrieval failed:", error)
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve prediction history."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

@app.get("/analysis")
def get_prediction_analysis():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Get the total number of predictions
        cursor.execute("""
            SELECT COUNT(*) AS total_predictions
            FROM predictions
        """)
        total_result = cursor.fetchone()
        total_predictions = total_result["total_predictions"]

        # Get the number of predictions for each crop
        cursor.execute("""
            SELECT predicted_crop, COUNT(*) AS prediction_count
            FROM predictions
            GROUP BY predicted_crop
            ORDER BY prediction_count DESC
        """)
        crop_distribution = cursor.fetchall()

        # Identify the most recommended crop
        most_recommended_crop = (
            crop_distribution[0]["predicted_crop"]
            if crop_distribution else None
        )

        return {
            "total_predictions": total_predictions,
            "most_recommended_crop": most_recommended_crop,
            "crop_distribution": [
                {
                    "crop": row["predicted_crop"],
                    "count": row["prediction_count"]
                }
                for row in crop_distribution
            ]
        }

    except Exception as error:
        print("Analysis retrieval failed:", error)
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve prediction analysis."
        )

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
