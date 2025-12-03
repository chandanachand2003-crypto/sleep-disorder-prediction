# ===============================
# Import Libraries
# ===============================
from flask import Flask, render_template, request, redirect, url_for, session, flash
import pickle
import pandas as pd
import os

# ===============================
# Initialize Flask
# ===============================
app = Flask(__name__)
app.secret_key = "yoursecretkey"  # Required for session management

# ===============================
# Load Dataset & Model
# ===============================
df = pd.read_csv(r"D:\Nandu\SleepDisorder\sleep_disorder_dataset.csv")

# Load trained ML model
with open("sleep_model.pkl", "rb") as f:
    model = pickle.load(f)

# ===============================
# Dummy User (replace later with DB)
# ===============================
USER = {"username": "admin", "password": "admin123"}

# ===============================
# Routes
# ===============================


@app.route('/')
def home():
    return redirect(url_for('dashboard'))

@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        # save to dummy dict (for now)
        USER['username'] = username
        USER['password'] = password
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for('login'))

    return render_template("register.html")


@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        if username == USER["username"] and password == USER["password"]:
            session["user"] = username
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))   # 👈 goes to dashboard
        else:
            flash("Invalid credentials. Try again.", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route('/logout')
def logout():
    session.pop("user", None)
    flash("Logged out successfully!", "info")
    return redirect(url_for("login"))


@app.route('/about')
def about():
    return render_template("about.html")


@app.route('/symptoms')
def symptoms():
    return render_template("symptoms.html")


# ===============================
# Prediction Page
# ===============================
@app.route('/prediction', methods=["GET", "POST"])
def prediction():
    result = None
    details = None
    probabilities = None

    if request.method == "POST":
        try:
            # Option 1: User entered patient index
            index_input = request.form.get("patient_index")

            if index_input:
                index = int(index_input)

                # Drop target and non-feature cols
                sample_row = df.drop(
                    columns=["Sleep_Disorder_Type", "Diagnosis_Confirmed", "Patient_ID"],
                    errors="ignore"
                ).iloc[index]

                # Convert to DataFrame for sklearn
                sample_row_df = pd.DataFrame([sample_row])

                pred_class = model.predict(sample_row_df)[0]
                probas = model.predict_proba(sample_row_df)[0]

                result = f"Predicted Disorder: {pred_class}"
                details = sample_row.to_dict()
                probabilities = dict(zip(model.classes_, probas))

            else:
                # Option 2: Manual entry
                age = float(request.form['age'])
                gender = request.form['gender']
                ahi_score = float(request.form['ahi_score'])
                sao2_level = float(request.form['sao2_level'])
                ocr_text = request.form['ocr_text']

                input_data = pd.DataFrame([{
                    "Age": age,
                    "Gender": gender,
                    "AHI_Score": ahi_score,
                    "SaO2_Level": sao2_level,
                    "OCR_Extracted_Text": ocr_text
                }])

                pred_class = model.predict(input_data)[0]
                probas = model.predict_proba(input_data)[0]

                result = f"Predicted Disorder: {pred_class}"
                
                probabilities = dict(zip(model.classes_, probas))
                
        except Exception as e:
            result = f"Error: {str(e)}"

    return render_template("prediction.html", result=result, details=details, probabilities=probabilities)

# ===============================
# Disease Info Pages
# ===============================
@app.route('/insomnia')
def insomnia():
    return render_template("insomnia.html")

@app.route('/apnea')
def apnea():
    return render_template("apnea.html")

@app.route('/restless')
def restless():
    return render_template("restless.html")

@app.route('/narcolepsy')
def narcolepsy():
    return render_template("narcolepsy.html")

@app.route('/disease')
def disease():
    return render_template("disease.html")

# ===============================
# Dashboard
# ===============================
@app.route('/dashboard')
def dashboard():
    if "user" not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for("login"))

    # Example stats
    stats = {
        "total_users": 120,
        "predictions_done": 45,
        "insomnia_cases": 18,
        "sleep_apnea_cases": 12,
        "healthy_cases": 15
    }

    return render_template("dashboard.html", stats=stats)

# ===============================
# Run App
# ===============================
if __name__ == "__main__":
    app.run(debug=True)
