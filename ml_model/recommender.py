import sqlite3
import numpy as np
import json
import pickle
import os
from collections import defaultdict

DB_PATH = "database/nepali_diet.db"
MODEL_PATH = "ml_model/recommender.pkl"

class NepaliDietRecommender:
    """
    Collaborative filtering + content-based hybrid recommender for Nepali meals.
    Uses:
      1. Content-based filtering: match food attributes to user profile
      2. Collaborative: learn from meal_logs ratings
    """

    def __init__(self):
        self.food_data = {}
        self.user_food_matrix = {}
        self.trained = False

    def load_foods(self):
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM foods")
        rows = c.fetchall()
        conn.close()
        for row in rows:
            self.food_data[row["id"]] = dict(row)
        return self.food_data

    def get_content_score(self, food, user):
        """Score a food item based on user profile match (0-1)"""
        score = 0.0
        total_weight = 0.0

        # Diet type match (weight 3)
        w = 3.0
        if user["diet_preference"] == "non-vegetarian":
            score += w  # all foods ok
        elif user["diet_preference"] == "vegetarian":
            if food["diet_type"] in ("vegetarian", "vegan"):
                score += w
            else:
                return 0  # hard exclude
        elif user["diet_preference"] == "vegan":
            if food["diet_type"] == "vegan":
                score += w
            else:
                return 0
        total_weight += w

        # Age range match (weight 4)
        w = 4.0
        age = user["age"]
        if food["age_min"] <= age <= food["age_max"]:
            score += w
        else:
            return 0  # hard exclude
        total_weight += w

        # Health goal match (weight 3)
        w = 3.0
        try:
            food_goals = json.loads(food["health_goals"]) if food["health_goals"] else []
        except:
            food_goals = []
        if user["health_goal"] in food_goals or "balanced" in food_goals:
            score += w
        total_weight += w

        # Calorie preference based on goal (weight 2)
        w = 2.0
        cals = food["calories"] or 300
        if user["health_goal"] == "weight_loss" and cals < 350:
            score += w
        elif user["health_goal"] == "weight_gain" and cals > 300:
            score += w
        elif user["health_goal"] == "muscle_build" and (food["protein"] or 0) > 10:
            score += w
        elif user["health_goal"] == "balanced":
            score += w * 0.7
        total_weight += w

        return score / total_weight if total_weight > 0 else 0

    def get_collaborative_score(self, food_id, user_id):
        """
        Simple user-based collaborative filtering.
        Looks at other users with similar preferences who rated this food.
        """
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Get average rating for this food from all users
        c.execute("""
            SELECT AVG(rating), COUNT(*) FROM meal_logs 
            WHERE food_id = ?
        """, (food_id,))
        row = c.fetchone()
        avg_rating, count = row[0], row[1]
        
        # Get this user's rating if exists
        c.execute("""
            SELECT rating FROM meal_logs 
            WHERE user_id = ? AND food_id = ?
            ORDER BY logged_at DESC LIMIT 1
        """, (user_id, food_id))
        user_row = c.fetchone()
        
        conn.close()
        
        if user_row:
            # User already rated — use their rating heavily
            return (user_row[0] / 5.0) * 0.8 + ((avg_rating or 3) / 5.0) * 0.2
        
        if avg_rating and count >= 2:
            return avg_rating / 5.0
        
        return 0.5  # neutral prior

    def recommend(self, user_id, meal_type, top_n=5):
        """Main recommendation function"""
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = dict(c.fetchone())
        
        c.execute("SELECT * FROM foods WHERE meal_type = ? OR meal_type = 'snack'", (meal_type,))
        candidates = [dict(r) for r in c.fetchall()]
        conn.close()

        if meal_type != "snack":
            candidates = [f for f in candidates if f["meal_type"] == meal_type]

        scored = []
        for food in candidates:
            content = self.get_content_score(food, user)
            if content == 0:
                continue
            collab = self.get_collaborative_score(food["id"], user_id)
            
            # Hybrid score: 60% content, 40% collaborative
            hybrid = 0.6 * content + 0.4 * collab
            scored.append((hybrid, food))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"score": round(s * 100, 1), "food": f} for s, f in scored[:top_n]]

    def predict_next_meal(self, user_id):
        """
        Predict what the user will likely want to eat next
        based on their recent meal logs (sequence-based)
        """
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        # Get last 10 meals
        c.execute("""
            SELECT ml.meal_type, ml.food_id, ml.rating, f.name, f.category
            FROM meal_logs ml
            JOIN foods f ON f.id = ml.food_id
            WHERE ml.user_id = ?
            ORDER BY ml.logged_at DESC LIMIT 10
        """, (user_id,))
        history = [dict(r) for r in c.fetchall()]
        conn.close()

        if not history:
            # Cold start: recommend balanced lunch
            return self.recommend(user_id, "lunch", top_n=3)

        # Determine likely next meal type from sequence
        meal_order = ["breakfast", "lunch", "snack", "dinner"]
        last_meal = history[0]["meal_type"]
        try:
            next_idx = (meal_order.index(last_meal) + 1) % len(meal_order)
            next_meal_type = meal_order[next_idx]
        except ValueError:
            next_meal_type = "lunch"

        # Get preferred categories from logs
        category_counts = defaultdict(int)
        for log in history:
            if log["rating"] >= 4:
                category_counts[log["category"]] += 2
            elif log["rating"] >= 3:
                category_counts[log["category"]] += 1

        recommendations = self.recommend(user_id, next_meal_type, top_n=5)
        
        # Boost foods in preferred categories
        for rec in recommendations:
            cat = rec["food"]["category"]
            boost = category_counts.get(cat, 0) * 2
            rec["score"] = min(100, rec["score"] + boost)
            rec["next_meal_type"] = next_meal_type

        recommendations.sort(key=lambda x: x["score"], reverse=True)
        return recommendations[:3]


# Singleton
_recommender = None

def get_recommender():
    global _recommender
    if _recommender is None:
        _recommender = NepaliDietRecommender()
        _recommender.load_foods()
    return _recommender
