import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import joblib

# Load dataset
data = pd.read_csv("dataset/crops.csv")

# Encode crop names
encoder = LabelEncoder()
data["Crop_Type"] = encoder.fit_transform(data["Crop_Type"])

# Features and target
X = data.drop("Profit", axis=1)
y = data["Profit"]

# Train model
model = RandomForestRegressor()
model.fit(X, y)

# Save model and encoder
joblib.dump(model, "model.pkl")
joblib.dump(encoder, "encoder.pkl")

print("Model trained successfully!")