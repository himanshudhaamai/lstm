from flask import Flask, request, jsonify, session
import joblib
import pandas as pd
from pathlib import Path
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import os

from graphingSalesJson import postTrainData
from salesmodel2 import finalize_dataline
from forecasting import futureForecast
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-me")

# Load the saved XGBoost model (path relative to this file, not the shell CWD)
BASE_DIR = Path(__file__).resolve().parent
rmodel = joblib.load(BASE_DIR / "xgboost_model_reg.pkl")
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
LATEST_UPLOAD_PATH: Path | None = None
USERS: dict[str, dict] = {}


@app.get("/")
def index():
    return jsonify(
        {
            "status": "ok",
            "endpoints": ["/predict", "/upload", "/past", "/forecast"],
            "latest_upload": str(LATEST_UPLOAD_PATH) if LATEST_UPLOAD_PATH else None,
        }
    )


@app.post("/api/account/signup")
def signup():
    """
    Minimal auth endpoints so the frontend's Login/Signup pages work.
    This is intentionally simple (in-memory store) and not suitable for production.
    """
    payload = request.get_json(silent=True) or {}
    email = (payload.get("email") or "").strip().lower()
    fname = (payload.get("fname") or "").strip()
    lname = (payload.get("lname") or "").strip()
    password = payload.get("password") or ""

    if not email or not password:
        return jsonify({"success": False, "message": "Email and password are required."}), 400
    if email in USERS:
        return jsonify({"success": False, "message": "Account already exists."}), 409

    USERS[email] = {
        "email": email,
        "fname": fname,
        "lname": lname,
        "password_hash": generate_password_hash(password),
    }
    session["user_email"] = email
    return jsonify({"success": True, "message": "Account created."})


@app.post("/api/account/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    user = USERS.get(email)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"success": False, "message": "Invalid email or password."}), 401

    session["user_email"] = email
    return jsonify({"success": True, "message": "Logged in."})


@app.post("/api/account/logout")
def logout():
    session.pop("user_email", None)
    return jsonify({"success": True, "message": "Logged out."})


@app.get("/api/account/me")
def me():
    email = session.get("user_email")
    if not email:
        return jsonify({"authenticated": False, "user": None})
    user = USERS.get(email) or {"email": email}
    return jsonify(
        {
            "authenticated": True,
            "user": {"email": user.get("email"), "fname": user.get("fname"), "lname": user.get("lname")},
        }
    )


@app.route('/predict', methods=['POST'])
def predict():
    # Get the data sent from the frontend
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Invalid JSON payload"}), 400

    numeric_fields = {"Price per Unit", "Unit Sold", "Operating Profit", "Operating Margin"}
    normalized: dict = {}
    for key, value in data.items():
        if key in numeric_fields:
            try:
                normalized[key] = float(value)
            except Exception:
                return jsonify({"error": f"Field '{key}' must be a number"}), 400
        else:
            normalized[key] = value

    df = pd.DataFrame([normalized])

    try:
        df_final = finalize_dataline(df)
        predictions = rmodel.predict(df_final)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({"predictions": predictions.tolist()})


@app.route("/upload", methods=["POST"])
def upload():
    global LATEST_UPLOAD_PATH
    if "file" not in request.files:
        return jsonify({"error": "No file found"}), 400
    file = request.files["file"]
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    if file:
        filename = secure_filename(file.filename)
        saved_path = UPLOAD_DIR / filename
        file.save(saved_path)

        # Basic CSV validation so users get a clear error early.
        try:
            sample = pd.read_csv(saved_path, nrows=1)
        except Exception as exc:
            saved_path.unlink(missing_ok=True)
            return jsonify({"error": f"Invalid CSV: {exc}"}), 400

        required_cols = {"Invoice Date", "Total Sales"}
        if not required_cols.issubset(set(sample.columns)):
            saved_path.unlink(missing_ok=True)
            return (
                jsonify(
                    {
                        "error": "CSV missing required columns for charts/forecast",
                        "required_columns": sorted(required_cols),
                        "found_columns": sample.columns.tolist(),
                    }
                ),
                400,
            )

        LATEST_UPLOAD_PATH = saved_path
        return jsonify({"status": "uploaded", "filename": filename, "path": str(saved_path)})


@app.route('/past', methods=['POST', 'GET'])
def past():
    try:
        pastsales = (
            postTrainData(LATEST_UPLOAD_PATH) if LATEST_UPLOAD_PATH else postTrainData()
        )
        print(pastsales)
        return jsonify(pastsales)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route('/forecast', methods=['POST', 'GET'])
def future():
    try:
        futuresales = (
            futureForecast(LATEST_UPLOAD_PATH) if LATEST_UPLOAD_PATH else futureForecast()
        )
        print(futuresales)
        return jsonify(futuresales)
    except Exception as exc:
        # Most common cause: TensorFlow/Keras not installed or broken.
        return jsonify({"error": str(exc)}), 501


if __name__ == '__main__':
    app.run(debug=True)
