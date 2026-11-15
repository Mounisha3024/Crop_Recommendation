
import streamlit as st
import pandas as pd
import numpy as np
import joblib

# Page configuration
st.set_page_config(
    page_title="Crop Recommendation System",
    page_icon="🌱",
    layout="wide"
)

# Load saved models and validation data
@st.cache_resource
def load_models():
    artifacts = joblib.load(
        "models/crop_recommendation_artifacts.pkl"
    )
    return artifacts

artifacts = load_models()

classifier = artifacts["classifier"]
anomaly_detector = artifacts["anomaly_detector"]

feature_min = artifacts["feature_min"]
feature_max = artifacts["feature_max"]
feature_names = artifacts["feature_names"]

st.title("🌱 Crop Recommendation System")

st.write(
    "Get crop recommendations based on soil nutrients "
    "and environmental conditions."
)

st.success("Models loaded successfully!")


st.header("Enter Soil and Environmental Details")

with st.form("crop_input_form"):

    col1, col2 = st.columns(2)

    with col1:
        nitrogen = st.number_input(
            "Nitrogen (N)",
            min_value=0.0,
            max_value=500.0,
            value=90.0
        )

        phosphorus = st.number_input(
            "Phosphorus (P)",
            min_value=0.0,
            max_value=500.0,
            value=42.0
        )

        potassium = st.number_input(
            "Potassium (K)",
            min_value=0.0,
            max_value=500.0,
            value=43.0
        )

        temperature = st.number_input(
            "Temperature (°C)",
            min_value=-10.0,
            max_value=60.0,
            value=28.0
        )

    with col2:
        humidity = st.number_input(
            "Humidity (%)",
            min_value=0.0,
            max_value=100.0,
            value=80.0
        )

        ph = st.number_input(
            "Soil pH",
            min_value=0.0,
            max_value=14.0,
            value=6.5
        )

        rainfall = st.number_input(
            "Rainfall (mm)",
            min_value=0.0,
            max_value=1000.0,
            value=100.0
        )

    submit = st.form_submit_button(
        "🌱 Recommend Crop",
        use_container_width=True
    )


if submit:

    # Collect user inputs
    input_data = {
        "N": nitrogen,
        "P": phosphorus,
        "K": potassium,
        "temperature": temperature,
        "humidity": humidity,
        "ph": ph,
        "rainfall": rainfall
    }

    input_df = pd.DataFrame(
        [input_data],
        columns=feature_names
    )

    # Step 1: Check individual feature ranges
    range_warnings = []

    for feature in feature_names:

        value = input_data[feature]

        if value < feature_min[feature]:
            range_warnings.append(
                f"{feature} is below the observed dataset range."
            )

        elif value > feature_max[feature]:
            range_warnings.append(
                f"{feature} is above the observed dataset range."
            )

    st.subheader("Input Validation")

    # Stop recommendation for out-of-range inputs
    if range_warnings:

        st.error("OUT-OF-RANGE INPUT DETECTED!")

        for warning in range_warnings:
            st.write("⚠️", warning)

        st.warning(
            "Crop recommendation skipped. "
            "Please enter values within the observed dataset ranges."
        )

    else:

        # Step 2: Detect unusual combinations
        anomaly_result = anomaly_detector.predict(input_df)[0]

        if anomaly_result == -1:
            st.warning(
                "UNUSUAL COMBINATION DETECTED! "
                "Treat the recommendation cautiously."
            )
        else:
            st.success("No unusual combination detected.")

        # Step 3: Predict crop
        prediction = classifier.predict(input_df)[0]

        probabilities = classifier.predict_proba(input_df)[0]

        top_indices = np.argsort(probabilities)[-3:][::-1]

        st.subheader("🌾 Crop Recommendation")

        st.success(f"Recommended Crop: {prediction.title()}")

        st.write("### Top 3 Recommendations")

        for index in top_indices:

            crop = classifier.classes_[index]
            confidence = probabilities[index] * 100

            st.write(
                f"**{crop.title()}** — {confidence:.2f}%"
            )
