from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import json
import sys
import os
import re

sys.path.insert(0, os.path.dirname(__file__))
from database.init_db import init_db
from ml_model.recommender import get_recommender

app = Flask(__name__)
app.secret_key = "nepali_diet_2024_secure_key"
CORS(app)

DB_PATH = "database/nepali_diet.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def login_required_api(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Not authenticated"}), 401
        return f(*args, **kwargs)
    return decorated

# ── Pages ──────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("login.html")

@app.route("/register")
def register_page():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("index"))
    return render_template("dashboard.html", user_id=session["user_id"])

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

# ── Auth API ───────────────────────────────────────────────────────────────────

@app.route("/api/register", methods=["POST"])
def register():
    data = request.json
    required = ["name", "email", "password", "age", "gender", "diet_preference", "health_goal", "activity_level"]
    if not all(k in data and data[k] for k in required):
        return jsonify({"error": "All fields are required."}), 400

    email = data["email"].strip().lower()
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return jsonify({"error": "Invalid email address."}), 400

    if len(data["password"]) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE email = ?", (email,))
    if c.fetchone():
        conn.close()
        return jsonify({"error": "An account with this email already exists."}), 409

    pw_hash = generate_password_hash(data["password"])
    c.execute("""INSERT INTO users (name, email, password_hash, age, gender, diet_preference, health_goal, activity_level)
                 VALUES (?,?,?,?,?,?,?,?)""",
              (data["name"].strip(), email, pw_hash, int(data["age"]),
               data["gender"], data["diet_preference"], data["health_goal"], data["activity_level"]))
    user_id = c.lastrowid
    conn.commit()
    conn.close()

    session["user_id"] = user_id
    session["user_name"] = data["name"].strip()
    get_recommender().load_foods()
    return jsonify({"message": "Account created.", "user_id": user_id})

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    if not data.get("email") or not data.get("password"):
        return jsonify({"error": "Email and password are required."}), 400

    email = data["email"].strip().lower()
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()

    if not user or not check_password_hash(user["password_hash"], data["password"]):
        return jsonify({"error": "Incorrect email or password."}), 401

    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    return jsonify({"message": "Logged in.", "user_id": user["id"]})

@app.route("/api/me")
@login_required_api
def me():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, name, email, age, gender, diet_preference, health_goal, activity_level FROM users WHERE id = ?",
              (session["user_id"],))
    user = c.fetchone()
    conn.close()
    if not user:
        session.clear()
        return jsonify({"error": "User not found"}), 404
    return jsonify(dict(user))

# ── Recommendations ────────────────────────────────────────────────────────────

@app.route("/api/recommend/<meal_type>")
@login_required_api
def recommend(meal_type):
    rec = get_recommender()
    results = rec.recommend(session["user_id"], meal_type, top_n=6)
    return jsonify(results)

@app.route("/api/predict_next")
@login_required_api
def predict_next():
    rec = get_recommender()
    results = rec.predict_next_meal(session["user_id"])
    return jsonify(results)

@app.route("/api/daily_plan")
@login_required_api
def daily_plan():
    rec = get_recommender()
    plan = {}
    for meal in ["breakfast", "lunch", "snack", "dinner"]:
        results = rec.recommend(session["user_id"], meal, top_n=1)
        if results:
            plan[meal] = results[0]["food"]
    totals = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0}
    for meal, food in plan.items():
        for nutrient in totals:
            totals[nutrient] += food.get(nutrient) or 0
    plan["totals"] = {k: round(v, 1) for k, v in totals.items()}
    return jsonify(plan)

# ── Meal Logging ───────────────────────────────────────────────────────────────

@app.route("/api/log_meal", methods=["POST"])
@login_required_api
def log_meal():
    data = request.json
    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO meal_logs (user_id, food_id, meal_type, rating) VALUES (?,?,?,?)",
              (session["user_id"], data["food_id"], data["meal_type"], data.get("rating", 3)))
    conn.commit()
    conn.close()
    return jsonify({"message": "Meal logged."})

@app.route("/api/meal_history")
@login_required_api
def meal_history():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT ml.id, ml.meal_type, ml.rating, ml.logged_at,
               f.name, f.nepali_name, f.calories, f.category, f.description
        FROM meal_logs ml
        JOIN foods f ON f.id = ml.food_id
        WHERE ml.user_id = ?
        ORDER BY ml.logged_at DESC LIMIT 30
    """, (session["user_id"],))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify(rows)

@app.route("/api/stats")
@login_required_api
def user_stats():
    uid = session["user_id"]
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) as total FROM meal_logs WHERE user_id = ?", (uid,))
    total_meals = c.fetchone()["total"]
    c.execute("SELECT AVG(rating) as avg_rating FROM meal_logs WHERE user_id = ?", (uid,))
    avg_rating = c.fetchone()["avg_rating"]
    c.execute("""SELECT f.name, COUNT(*) as cnt, AVG(ml.rating) as avg_r
        FROM meal_logs ml JOIN foods f ON f.id = ml.food_id
        WHERE ml.user_id = ? GROUP BY f.id ORDER BY cnt DESC LIMIT 5""", (uid,))
    top_foods = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify({
        "total_meals": total_meals,
        "avg_rating": round(avg_rating, 1) if avg_rating else 0,
        "top_foods": top_foods
    })

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    init_db()
    app.run(debug=True, port=5000)
