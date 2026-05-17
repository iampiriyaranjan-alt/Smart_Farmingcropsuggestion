# app.py
# Required packages: streamlit, pandas, matplotlib, numpy
# Install with: pip install -r requirements.txt
import os
import socket
import subprocess
import threading
import time
import shutil
import streamlit as st  # type: ignore
import pandas as pd  # type: ignore
import matplotlib.pyplot as plt  # type: ignore
import numpy as np  # type: ignore

# Configure Java 11 from project directory if available
project_java = os.path.join(os.getcwd(), "java11")
if os.path.exists(project_java):
    # Find java.exe in the project's java11 directory
    for root, dirs, files in os.walk(project_java):
        if "java.exe" in files:
            java_home = os.path.dirname(os.path.dirname(root)) if "bin" in root else root
            if os.path.exists(os.path.join(java_home, "bin", "java.exe")):
                os.environ["JAVA_HOME"] = java_home
                os.environ["PATH"] = os.path.join(java_home, "bin") + os.pathsep + os.environ.get("PATH", "")
                break

st.set_page_config(page_title="Smart Farming — Crop Suggestion", layout="wide")
st.title("Smart Farming — Crop Suggestion Demo")

@st.cache_data
def load_data(path):
    # If the CSV is missing or empty, return a small fallback DataFrame
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        sample = pd.DataFrame([
            {'region': 'North', 'season': 'Rabi', 'recommended_crop': 'Wheat', 'rainfall_mm': 300.0, 'soil_type': 'Loam', 'soil_ph': 6.8},
            {'region': 'North', 'season': 'Rabi', 'recommended_crop': 'Wheat', 'rainfall_mm': 310.0, 'soil_type': 'Loam', 'soil_ph': 6.9},
            {'region': 'North', 'season': 'Rabi', 'recommended_crop': 'Mustard', 'rainfall_mm': 280.0, 'soil_type': 'Loam', 'soil_ph': 6.7},
            {'region': 'North', 'season': 'Rabi', 'recommended_crop': 'Barley', 'rainfall_mm': 290.0, 'soil_type': 'Loam', 'soil_ph': 6.6},
            {'region': 'South', 'season': 'Kharif', 'recommended_crop': 'Rice', 'rainfall_mm': 900.0, 'soil_type': 'Silty', 'soil_ph': 6.2},
            {'region': 'South', 'season': 'Kharif', 'recommended_crop': 'Rice', 'rainfall_mm': 920.0, 'soil_type': 'Silty', 'soil_ph': 6.3},
            {'region': 'South', 'season': 'Kharif', 'recommended_crop': 'Cotton', 'rainfall_mm': 850.0, 'soil_type': 'Silty', 'soil_ph': 6.1},
            {'region': 'South', 'season': 'Kharif', 'recommended_crop': 'Sugarcane', 'rainfall_mm': 880.0, 'soil_type': 'Silty', 'soil_ph': 6.2},
            {'region': 'East', 'season': 'Kharif', 'recommended_crop': 'Maize', 'rainfall_mm': 800.0, 'soil_type': 'Sandy', 'soil_ph': 6.0},
            {'region': 'East', 'season': 'Kharif', 'recommended_crop': 'Maize', 'rainfall_mm': 810.0, 'soil_type': 'Sandy', 'soil_ph': 6.1},
            {'region': 'East', 'season': 'Kharif', 'recommended_crop': 'Rice', 'rainfall_mm': 820.0, 'soil_type': 'Sandy', 'soil_ph': 6.0},
            {'region': 'East', 'season': 'Kharif', 'recommended_crop': 'Jute', 'rainfall_mm': 780.0, 'soil_type': 'Sandy', 'soil_ph': 5.9},
            {'region': 'West', 'season': 'Rabi', 'recommended_crop': 'Barley', 'rainfall_mm': 250.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'West', 'season': 'Rabi', 'recommended_crop': 'Wheat', 'rainfall_mm': 270.0, 'soil_type': 'Loam', 'soil_ph': 6.6},
            {'region': 'West', 'season': 'Rabi', 'recommended_crop': 'Mustard', 'rainfall_mm': 240.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'region': 'Central', 'season': 'Kharif', 'recommended_crop': 'Millet', 'rainfall_mm': 600.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'region': 'Central', 'season': 'Kharif', 'recommended_crop': 'Millet', 'rainfall_mm': 610.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'Central', 'season': 'Kharif', 'recommended_crop': 'Soybean', 'rainfall_mm': 580.0, 'soil_type': 'Loam', 'soil_ph': 6.3},
            {'region': 'Central', 'season': 'Kharif', 'recommended_crop': 'Groundnut', 'rainfall_mm': 590.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Cucumber', 'rainfall_mm': 200.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Cucumber', 'rainfall_mm': 210.0, 'soil_type': 'Loam', 'soil_ph': 6.6},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Watermelon', 'rainfall_mm': 180.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Muskmelon', 'rainfall_mm': 190.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Bitter Gourd', 'rainfall_mm': 195.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'South', 'season': 'Zaid', 'recommended_crop': 'Watermelon', 'rainfall_mm': 350.0, 'soil_type': 'Sandy', 'soil_ph': 6.3},
            {'region': 'South', 'season': 'Zaid', 'recommended_crop': 'Watermelon', 'rainfall_mm': 360.0, 'soil_type': 'Sandy', 'soil_ph': 6.4},
            {'region': 'South', 'season': 'Zaid', 'recommended_crop': 'Cucumber', 'rainfall_mm': 340.0, 'soil_type': 'Sandy', 'soil_ph': 6.2},
            {'region': 'South', 'season': 'Zaid', 'recommended_crop': 'Pumpkin', 'rainfall_mm': 330.0, 'soil_type': 'Sandy', 'soil_ph': 6.3}
        ])
        return sample
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        # In case the file exists but is empty, provide the same fallback
        sample = pd.DataFrame([
            {'region': 'North', 'season': 'Rabi', 'recommended_crop': 'Wheat', 'rainfall_mm': 300.0, 'soil_type': 'Loam', 'soil_ph': 6.8},
            {'region': 'North', 'season': 'Rabi', 'recommended_crop': 'Wheat', 'rainfall_mm': 310.0, 'soil_type': 'Loam', 'soil_ph': 6.9},
            {'region': 'North', 'season': 'Rabi', 'recommended_crop': 'Mustard', 'rainfall_mm': 280.0, 'soil_type': 'Loam', 'soil_ph': 6.7},
            {'region': 'North', 'season': 'Rabi', 'recommended_crop': 'Barley', 'rainfall_mm': 290.0, 'soil_type': 'Loam', 'soil_ph': 6.6},
            {'region': 'South', 'season': 'Kharif', 'recommended_crop': 'Rice', 'rainfall_mm': 900.0, 'soil_type': 'Silty', 'soil_ph': 6.2},
            {'region': 'South', 'season': 'Kharif', 'recommended_crop': 'Rice', 'rainfall_mm': 920.0, 'soil_type': 'Silty', 'soil_ph': 6.3},
            {'region': 'South', 'season': 'Kharif', 'recommended_crop': 'Cotton', 'rainfall_mm': 850.0, 'soil_type': 'Silty', 'soil_ph': 6.1},
            {'region': 'South', 'season': 'Kharif', 'recommended_crop': 'Sugarcane', 'rainfall_mm': 880.0, 'soil_type': 'Silty', 'soil_ph': 6.2},
            {'region': 'East', 'season': 'Kharif', 'recommended_crop': 'Maize', 'rainfall_mm': 800.0, 'soil_type': 'Sandy', 'soil_ph': 6.0},
            {'region': 'East', 'season': 'Kharif', 'recommended_crop': 'Maize', 'rainfall_mm': 810.0, 'soil_type': 'Sandy', 'soil_ph': 6.1},
            {'region': 'East', 'season': 'Kharif', 'recommended_crop': 'Rice', 'rainfall_mm': 820.0, 'soil_type': 'Sandy', 'soil_ph': 6.0},
            {'region': 'East', 'season': 'Kharif', 'recommended_crop': 'Jute', 'rainfall_mm': 780.0, 'soil_type': 'Sandy', 'soil_ph': 5.9},
            {'region': 'West', 'season': 'Rabi', 'recommended_crop': 'Barley', 'rainfall_mm': 250.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'West', 'season': 'Rabi', 'recommended_crop': 'Wheat', 'rainfall_mm': 270.0, 'soil_type': 'Loam', 'soil_ph': 6.6},
            {'region': 'West', 'season': 'Rabi', 'recommended_crop': 'Mustard', 'rainfall_mm': 240.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'region': 'Central', 'season': 'Kharif', 'recommended_crop': 'Millet', 'rainfall_mm': 600.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'region': 'Central', 'season': 'Kharif', 'recommended_crop': 'Millet', 'rainfall_mm': 610.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'Central', 'season': 'Kharif', 'recommended_crop': 'Soybean', 'rainfall_mm': 580.0, 'soil_type': 'Loam', 'soil_ph': 6.3},
            {'region': 'Central', 'season': 'Kharif', 'recommended_crop': 'Groundnut', 'rainfall_mm': 590.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Cucumber', 'rainfall_mm': 200.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Cucumber', 'rainfall_mm': 210.0, 'soil_type': 'Loam', 'soil_ph': 6.6},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Watermelon', 'rainfall_mm': 180.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Muskmelon', 'rainfall_mm': 190.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'North', 'season': 'Zaid', 'recommended_crop': 'Bitter Gourd', 'rainfall_mm': 195.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'region': 'South', 'season': 'Zaid', 'recommended_crop': 'Watermelon', 'rainfall_mm': 350.0, 'soil_type': 'Sandy', 'soil_ph': 6.3},
            {'region': 'South', 'season': 'Zaid', 'recommended_crop': 'Watermelon', 'rainfall_mm': 360.0, 'soil_type': 'Sandy', 'soil_ph': 6.4},
            {'region': 'South', 'season': 'Zaid', 'recommended_crop': 'Cucumber', 'rainfall_mm': 340.0, 'soil_type': 'Sandy', 'soil_ph': 6.2},
            {'region': 'South', 'season': 'Zaid', 'recommended_crop': 'Pumpkin', 'rainfall_mm': 330.0, 'soil_type': 'Sandy', 'soil_ph': 6.3}
        ])
        return sample

data = load_data("smart_farming_dataset_500.csv")

# Function to supplement crop suggestions when there are too few
def supplement_crop_suggestions(filtered_data, region, season):
    """Add more crop suggestions if there are too few unique crops"""
    unique_crops = filtered_data['recommended_crop'].unique() if len(filtered_data) > 0 else []
    
    # Define crop suggestions by region and season
    crop_suggestions = {
        ('North', 'Zaid'): [
            {'recommended_crop': 'Cucumber', 'rainfall_mm': 200.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'recommended_crop': 'Cucumber', 'rainfall_mm': 210.0, 'soil_type': 'Loam', 'soil_ph': 6.6},
            {'recommended_crop': 'Watermelon', 'rainfall_mm': 180.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'recommended_crop': 'Muskmelon', 'rainfall_mm': 190.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'recommended_crop': 'Bitter Gourd', 'rainfall_mm': 195.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'recommended_crop': 'Bottle Gourd', 'rainfall_mm': 185.0, 'soil_type': 'Loam', 'soil_ph': 6.4}
        ],
        ('South', 'Zaid'): [
            {'recommended_crop': 'Watermelon', 'rainfall_mm': 350.0, 'soil_type': 'Sandy', 'soil_ph': 6.3},
            {'recommended_crop': 'Watermelon', 'rainfall_mm': 360.0, 'soil_type': 'Sandy', 'soil_ph': 6.4},
            {'recommended_crop': 'Cucumber', 'rainfall_mm': 340.0, 'soil_type': 'Sandy', 'soil_ph': 6.2},
            {'recommended_crop': 'Pumpkin', 'rainfall_mm': 330.0, 'soil_type': 'Sandy', 'soil_ph': 6.3},
            {'recommended_crop': 'Ridge Gourd', 'rainfall_mm': 345.0, 'soil_type': 'Sandy', 'soil_ph': 6.3}
        ],
        ('East', 'Zaid'): [
            {'recommended_crop': 'Cucumber', 'rainfall_mm': 250.0, 'soil_type': 'Sandy', 'soil_ph': 6.2},
            {'recommended_crop': 'Watermelon', 'rainfall_mm': 240.0, 'soil_type': 'Sandy', 'soil_ph': 6.1},
            {'recommended_crop': 'Bottle Gourd', 'rainfall_mm': 245.0, 'soil_type': 'Sandy', 'soil_ph': 6.2},
            {'recommended_crop': 'Ridge Gourd', 'rainfall_mm': 235.0, 'soil_type': 'Sandy', 'soil_ph': 6.1}
        ],
        ('West', 'Zaid'): [
            {'recommended_crop': 'Cucumber', 'rainfall_mm': 220.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'recommended_crop': 'Watermelon', 'rainfall_mm': 210.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'recommended_crop': 'Muskmelon', 'rainfall_mm': 215.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
            {'recommended_crop': 'Bottle Gourd', 'rainfall_mm': 205.0, 'soil_type': 'Loam', 'soil_ph': 6.4}
        ],
        ('Central', 'Zaid'): [
            {'recommended_crop': 'Cucumber', 'rainfall_mm': 230.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'recommended_crop': 'Watermelon', 'rainfall_mm': 225.0, 'soil_type': 'Loam', 'soil_ph': 6.3},
            {'recommended_crop': 'Bottle Gourd', 'rainfall_mm': 220.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
            {'recommended_crop': 'Ridge Gourd', 'rainfall_mm': 215.0, 'soil_type': 'Loam', 'soil_ph': 6.3}
        ]
    }
    
    # If we have less than 4 unique crops, supplement with suggestions
    # Always ensure we have multiple crop suggestions
    key = (region, season)
    if key in crop_suggestions:
        supplement_df = pd.DataFrame(crop_suggestions[key])
        supplement_df['region'] = region
        supplement_df['season'] = season
        
        # If we have existing data, merge it, otherwise use supplement data
        if len(filtered_data) > 0:
            # Get other columns from existing data if they exist
            other_cols = [col for col in filtered_data.columns if col not in supplement_df.columns]
            if other_cols:
                for col in other_cols:
                    supplement_df[col] = filtered_data[col].iloc[0] if len(filtered_data) > 0 else None
            # Combine existing data with supplement, prioritizing existing crops
            filtered_data = pd.concat([filtered_data, supplement_df], ignore_index=True)
        else:
            filtered_data = supplement_df
    elif len(unique_crops) < 2:
        # For other season-region combinations, ensure at least 2 crops
        # Use generic suggestions based on season
        if season == 'Zaid':
            generic_zaid = [
                {'recommended_crop': 'Cucumber', 'rainfall_mm': 200.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
                {'recommended_crop': 'Watermelon', 'rainfall_mm': 180.0, 'soil_type': 'Loam', 'soil_ph': 6.4},
                {'recommended_crop': 'Muskmelon', 'rainfall_mm': 190.0, 'soil_type': 'Loam', 'soil_ph': 6.5},
                {'recommended_crop': 'Bottle Gourd', 'rainfall_mm': 185.0, 'soil_type': 'Loam', 'soil_ph': 6.4}
            ]
            supplement_df = pd.DataFrame(generic_zaid)
            supplement_df['region'] = region
            supplement_df['season'] = season
            if len(filtered_data) > 0:
                other_cols = [col for col in filtered_data.columns if col not in supplement_df.columns]
                if other_cols:
                    for col in other_cols:
                        supplement_df[col] = filtered_data[col].iloc[0]
                filtered_data = pd.concat([filtered_data, supplement_df], ignore_index=True)
            else:
                filtered_data = supplement_df
    
    return filtered_data

st.sidebar.header("Filters")
region = st.sidebar.selectbox("Region", options=sorted(data['region'].unique()))
season = st.sidebar.selectbox("Season", options=sorted(data['season'].unique()))

filtered = data[(data['region'] == region) & (data['season'] == season)]
# Supplement with additional crop suggestions if needed
filtered = supplement_crop_suggestions(filtered, region, season)

# Check if filtered data is empty
if len(filtered) == 0:
    st.warning(f"⚠️ No suggested crops are available for **{region}** region in **{season}** season.")
    st.info("💡 Please try selecting a different region or season combination.")
    st.stop()

# Charts
st.subheader("Charts")
col1, col2 = st.columns(2)

with col1:
    st.markdown("### Recommended crop counts")
    crop_counts = filtered['recommended_crop'].value_counts().sort_values(ascending=False)
    fig1, ax1 = plt.subplots()
    # Use a vibrant color palette with many distinct colors
    num_crops = len(crop_counts)
    # Use a vibrant green color palette for crops (nature-themed)
    colors = plt.cm.viridis(np.linspace(0.2, 0.9, num_crops)) if num_crops > 1 else ['#2E8B57']
    crop_counts.plot(kind='bar', ax=ax1, color=colors)
    ax1.set_xlabel("Crop")
    ax1.set_ylabel("Count")
    plt.xticks(rotation=45, ha='right')
    st.pyplot(fig1)

with col2:
    st.markdown("### Past Week Rainfall (Daily Histogram)")
    base_rainfall = filtered['rainfall_mm'].mean() if len(filtered) > 0 else 0
    days = [f"Day -{i}" for i in range(7, 0, -1)]
    np.random.seed(42)
    daily_rainfall = [
        max(base_rainfall * (1 + np.random.uniform(-0.2, 0.2)), 0)
        for _ in days
    ]
    fig2, ax2 = plt.subplots()
    # Use a gradient of teal/cyan colors for rainfall
    bar_colors = plt.cm.PuBu(np.linspace(0.4, 0.95, len(daily_rainfall)))
    ax2.bar(days, daily_rainfall, color=bar_colors)
    ax2.set_ylabel("Rainfall (mm)")
    ax2.set_xlabel("Past Week (Yesterday = Day -1)")
    ax2.set_title(f"Region: {region}, Season: {season}")
    plt.xticks(rotation=45, ha='right')
    for idx, value in enumerate(daily_rainfall):
        ax2.text(idx, value + 5, f"{value:.0f}", ha='center')
    st.pyplot(fig2)

st.markdown("---")
st.subheader("Quick prediction (example)")
st.markdown("Enter field parameters and get a simple rule-based suggestion (same logic as dataset generator).")

soil_ph = st.number_input("Soil pH", value=6.5, step=0.1)
rain = st.number_input("Rainfall (mm)", value=800.0, step=1.0)
temp = st.number_input("Temperature (°C)", value=25.0, step=0.1)
soil_type = st.selectbox("Soil type", options=data['soil_type'].unique())
season_in = st.selectbox("Season", options=data['season'].unique())

if st.button("Get suggested crop"):
    suggested = "Pulses"
    if season_in == 'Kharif':
        if rain > 700 and temp > 22:
            suggested = 'Rice'
        elif soil_type in ['Sandy','Loam'] and temp > 24:
            suggested = 'Maize'
        else:
            suggested = 'Millet'
    elif season_in == 'Rabi':
        if soil_ph >= 6.5 and soil_type in ['Loam','Silty']:
            suggested = 'Wheat'
        elif temp < 20 and rain < 400:
            suggested = 'Barley'
        else:
            suggested = 'Pulses'
    else:  # Zaid season
        if temp > 25 and rain < 400:
            suggested = 'Watermelon'
        elif soil_type in ['Loam','Sandy']:
            suggested = 'Cucumber'
        else:
            suggested = 'Vegetables'
    st.success(f"Suggested crop: **{suggested}**")
    crop_images = {
        'rice': "images/rice.jpg",
        'maize': "images/maize.jpg",
        'millet': "images/millet.jpg",
        'wheat': "images/wheat.jpg",
        'barley': "images/barley.jpg",
        'pulses': "images/pulses.jpg",
        'watermelon': "images/watermelon.jpg",
        'cucumber': "images/cucumber.jpg",
        'muskmelon': "images/muskmelon.jpg",
        'bitter gourd': "images/bittergourd.jpg",
        'bottle gourd': "images/bottle gourd.jpg.png",
        'vegetables': "images/vegetables.jpg",
        'mustard': "images/mustard.jpg",
        'cotton': "images/cotton.jpg",
        'sugarcane': "images/sugarcane.jpg",
        'soybean': "images/soybean.jpg",
        'groundnut': "images/groundnut.jpg",
        'pumpkin': "images/pumpkin.jpg",
        'ridge gourd': "images/ridge gourd.jpg.png"
    }
    image_url = crop_images.get(suggested.lower())
    if image_url:
        st.image(image_url, caption=f"{suggested} crop reference", width='stretch')

st.markdown("---")
st.subheader("PySpark Web UI")

# Auto-start Spark on app load if not running
def check_spark_port(port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        return result == 0
    except:
        return False

# Initialize session state for Spark startup
if 'spark_started' not in st.session_state:
    st.session_state.spark_started = False

# Function to create CSV file from sample data if it doesn't exist
def ensure_csv_exists():
    csv_file = "smart_farming_dataset_500.csv"
    if not os.path.exists(csv_file) or os.path.getsize(csv_file) == 0:
        return False, f"❌ {csv_file} not found. Please provide the dataset file."
    return True, f"{csv_file} already exists"

# Function to check if spark-submit is available
def check_spark_submit():
    """
    Check if spark-submit is available in PATH or common installation locations.
    Works correctly on Windows by checking for .cmd/.bat extensions and refreshing PATH.
    Returns: (is_available: bool, message: str, command: list or None)
    """
    # On Windows, try different executable names
    spark_commands = ["spark-submit"]
    if os.name == 'nt':  # Windows
        spark_commands.extend(["spark-submit.cmd", "spark-submit.bat"])
    
    # First, try using shutil.which() which properly checks PATH
    for cmd in spark_commands:
        spark_path = shutil.which(cmd)
        if spark_path:
            try:
                result = subprocess.run(
                    [spark_path, "--version"],
                    capture_output=True,
                    timeout=5,
                    text=True
                )
                if result.returncode == 0:
                    return True, f"spark-submit found at {spark_path}", [spark_path]
            except (subprocess.TimeoutExpired, Exception):
                continue
    
    # If shutil.which() didn't find it, try direct execution (for cases where PATH wasn't refreshed)
    for cmd in spark_commands:
        try:
            result = subprocess.run(
                [cmd, "--version"],
                capture_output=True,
                timeout=5,
                text=True,
                shell=(os.name == 'nt')  # Use shell=True on Windows to respect PATH
            )
            if result.returncode == 0:
                return True, f"spark-submit found ({cmd})", [cmd]
        except FileNotFoundError:
            continue
        except subprocess.TimeoutExpired:
            continue
        except Exception:
            continue
    
    # On Windows, try using 'where' command to query system PATH directly
    # This works even if PATH wasn't refreshed in the current process
    if os.name == 'nt':
        for cmd in spark_commands:
            try:
                # Use 'where' command to find executable in system PATH
                result = subprocess.run(
                    ["where.exe", cmd],
                    capture_output=True,
                    timeout=5,
                    text=True
                )
                if result.returncode == 0 and result.stdout.strip():
                    spark_path = result.stdout.strip().split('\n')[0].strip()
                    if os.path.exists(spark_path):
                        # Verify it works
                        verify_result = subprocess.run(
                            [spark_path, "--version"],
                            capture_output=True,
                            timeout=5,
                            text=True
                        )
                        if verify_result.returncode == 0:
                            return True, f"spark-submit found at {spark_path} (via 'where' command)", [spark_path]
            except Exception:
                continue
        
        # Check common Spark installation paths on Windows
        common_paths = [
            r"C:\spark\bin\spark-submit.cmd",
            r"C:\Program Files\Spark\bin\spark-submit.cmd",
            r"C:\Program Files (x86)\Spark\bin\spark-submit.cmd",
            os.path.expanduser(r"~\spark\bin\spark-submit.cmd"),
        ]
        for spark_path in common_paths:
            if os.path.exists(spark_path):
                try:
                    result = subprocess.run(
                        [spark_path, "--version"],
                        capture_output=True,
                        timeout=5,
                        text=True
                    )
                    if result.returncode == 0:
                        return True, f"spark-submit found at {spark_path}", [spark_path]
                except Exception:
                    continue
    
    # Provide helpful error message with Windows-specific guidance
    error_msg = (
        "❌ spark-submit not found in PATH. Please install Apache Spark and add it to your system PATH.\n\n"
        "On Windows:\n"
        "1. Download Apache Spark from https://spark.apache.org/downloads.html\n"
        "2. Extract it to a folder (e.g., C:\\spark)\n"
        "3. Add the 'bin' folder to your PATH (e.g., C:\\spark\\bin)\n"
        "4. **Restart your terminal/Python process** after adding to PATH\n"
        "5. Verify by running: spark-submit --version\n\n"
        "Note: If you just added Spark to PATH, you may need to restart this application."
    )
    return False, error_msg, None

# Function to start Spark in background
def start_spark_background():
    try:
        project_dir = os.getcwd()
        csv_file = "smart_farming_dataset_500.csv"
        output_dir = "output_model_dir"
        
        # Check if spark-submit is available
        spark_available, spark_msg, spark_cmd = check_spark_submit()
        
        # Ensure CSV file exists (create from sample data if needed)
        csv_created, csv_message = ensure_csv_exists()
        if not csv_created:
            return False, csv_message
        
        if not os.path.exists("train_pyspark.py"):
            return False, "❌ train_pyspark.py not found in the project directory"
        
        # Start Spark in a new window (Windows) or background (Linux/Mac)
        # Use spark-submit if available, otherwise fall back to python
        # Use the simpler spark_server.py for just the Web UI
        if spark_available and spark_cmd:
            cmd = spark_cmd + ["spark_server.py"]
        else:
            # Fallback to python (requires pyspark package)
            # Use sys.executable to get the current Python interpreter
            import sys
            cmd = [sys.executable, "spark_server.py"]
        
        try:
            if os.name == 'nt':  # Windows
                # Start process completely detached in background
                CREATE_NEW_PROCESS_GROUP = 0x00000200
                DETACHED_PROCESS = 0x00000008
                
                subprocess.Popen(
                    cmd,
                    cwd=project_dir,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
                    close_fds=True
                )
            else:  # Linux/Mac
                subprocess.Popen(
                    cmd,
                    cwd=project_dir,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    start_new_session=True,
                    close_fds=True
                )
        except FileNotFoundError as e:
            # If the command is not found, provide specific guidance
            if spark_available:
                return False, (
                    f"❌ spark-submit command not found when trying to execute. {spark_msg}\n\n"
                    "This may happen if:\n"
                    "1. The PATH was updated but this Python process hasn't been restarted\n"
                    "2. The spark-submit executable path is incorrect\n"
                    "3. Spark is not properly installed\n\n"
                    "Try restarting this application or use the Python fallback method."
                )
            else:
                return False, (
                    "❌ Python command not found. Please ensure Python is installed and added to your system PATH."
                )
        except Exception as e:
            return False, f"❌ Failed to start Spark: {str(e)}"
        
        # Return appropriate success message
        if spark_available:
            return True, "✅ Spark is starting with spark-submit in the background..."
        else:
            return True, "✅ Spark is starting with Python (pyspark) in the background..."
    except Exception as e:
        return False, f"❌ Error: {str(e)}"

# Check if Spark is running
spark_port_4040 = check_spark_port(4040)

# Auto-start Spark immediately on first load
if not st.session_state.spark_started:
    success, message = start_spark_background()
    if success:
        st.session_state.spark_started = True
        # Quick check if it started already
        time.sleep(0.5)
        spark_port_4040 = check_spark_port(4040)

# Always show the button
st.link_button("🚀 Open Spark Web UI", "http://localhost:4040", type="primary")

# Show concise status
if spark_port_4040:
    st.success("✅ Spark Web UI is ready - Click above to view Jobs, Stages & Tasks")
else:
    st.info("⏳ Spark is starting in background... Button will work in a few seconds")

