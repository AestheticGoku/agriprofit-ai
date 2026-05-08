from flask import Flask, render_template, request
import joblib
import mysql.connector
import requests

app = Flask(__name__)

# Load trained ML model and encoder
model = joblib.load("model.pkl")
encoder = joblib.load("encoder.pkl")

# MySQL Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_PASSWORD",
    database="crop_prediction"
)

cursor = db.cursor()

# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# PREDICT PAGE
@app.route("/predict-page")
def predict_page():
    return render_template("predict.html")


# PREDICTION ROUTE
@app.route("/predict", methods=["POST"])
def predict():

    # CITY INPUT
    city = request.form["city"]

    # WEATHER API
    api_key = "YOUR_API_KEY"

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}"

    response = requests.get(url)

    weather_data = response.json()

    # GET RAINFALL
    try:

        rainfall = weather_data.get("rain", {}).get("1h", 0)

    except:

        rainfall = 0

    # OPTIONAL TEMPERATURE
    temperature = weather_data["main"]["temp"] - 273.15

    # OTHER FORM DATA
    area = float(request.form["area"])

    fertilizer = float(request.form["fertilizer"])

    labor = float(request.form["labor"])

    crop = request.form["crop"]

    # ENCODE CROP
    crop_encoded = encoder.transform([crop])[0]

    # PREDICT PROFIT
    prediction = model.predict([
        [rainfall, area, fertilizer, labor, crop_encoded]
    ])

    profit = round(prediction[0], 2)

    # RISK ANALYSIS
    if profit > 80000:

        risk = "Low Risk"

        recommendation = (
            "Good season for cultivation."
        )

    elif profit > 60000:

        risk = "Moderate Risk"

        recommendation = (
            "Cultivation possible with caution."
        )

    else:

        risk = "High Risk"

        recommendation = (
            "Profitability may be unstable."
        )

    # SAVE TO MYSQL
    cursor.execute("""
    INSERT INTO predictions(
        crop,
        rainfall,
        area,
        fertilizer,
        labor,
        predicted_profit
    )
    VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        crop,
        rainfall,
        area,
        fertilizer,
        labor,
        profit
    ))

    db.commit()

    return render_template(
        "result.html",
        profit=profit,
        risk=risk,
        recommendation=recommendation
    )


# DASHBOARD
@app.route("/dashboard")
def dashboard():

    cursor.execute("""
    SELECT *
    FROM predictions
    ORDER BY id DESC
    """)

    data = cursor.fetchall()

    crops = []
    profits = []

    for row in data:

        crops.append(row[1])

        profits.append(row[6])

    # MOST PROFITABLE CROP
    crop_totals = {}

    for i in range(len(crops)):

        if crops[i] not in crop_totals:

            crop_totals[crops[i]] = profits[i]

        else:

            crop_totals[crops[i]] += profits[i]

    best_crop = max(
        crop_totals,
        key=crop_totals.get
    )

    # HIGHEST PROFIT
    highest_profit = max(profits) if profits else 0

    return render_template(
        "dashboard.html",
        crops=crops,
        profits=profits,
        best_crop=best_crop,
        records=data,
        highest_profit=highest_profit
    )


if __name__ == "__main__":
    app.run(debug=True)