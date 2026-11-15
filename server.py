
from flask import Flask, render_template, request, jsonify
import joblib
import pandas as pd

# Create the Flask application
app = Flask(__name__)

# Load our trained ML model
data = joblib.load("models/crop_recommendation_artifacts.pkl")

# Extract the model components
classifier = data["classifier"]
anomaly_detector = data["anomaly_detector"]
feature_min = data["feature_min"]
feature_max = data["feature_max"]
feature_names = data["feature_names"]

# Home page route
@app.route("/")
def home():
    return render_template("index.html")


# Prediction route
@app.route("/predict", methods=["POST"])
def predict():

    # Get input data sent by JavaScript
    input_data = request.get_json()

    # Convert input values into a list of numbers
    values = []

    for feature in feature_names:
        values.append(float(input_data[feature]))

    # Create a DataFrame with the correct feature names
    input_df = pd.DataFrame([values], columns=feature_names)

    # Check minimum and maximum values
    for feature in feature_names:

        if input_df[feature][0] < feature_min[feature]:
            return jsonify({
                "error": feature + " is below the minimum allowed value."
            })

        if input_df[feature][0] > feature_max[feature]:
            return jsonify({
                "error": feature + " is above the maximum allowed value."
            })

    # Check unusual input combinations
    anomaly_result = anomaly_detector.predict(input_df)[0]

    if anomaly_result == -1:
        return jsonify({
            "error": "The entered soil and weather combination is unusual. Please check your values."
        })

    # Predict the crop

    # Predict crop probabilities
    probabilities = classifier.predict_proba(input_df)[0]

    # Get the top 3 crop indexes
    top_three_indices = probabilities.argsort()[-3:][::-1]

    # Prepare the top 3 crop recommendations
    top_three_crops = []

    for index in top_three_indices:
        top_three_crops.append({
            "crop": str(classifier.classes_[index]),
            "probability": round(float(probabilities[index]) * 100, 2)
        })

    return jsonify({
        "top_three": top_three_crops,
        "crop": top_three_crops[0]["crop"]
    })





# Start the Flask server
if __name__ == "__main__":
    app.run(debug=True)
