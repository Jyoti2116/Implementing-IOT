# 🍛 Nepali Diet Advisor — नेपाली आहार सल्लाहकार

A web-based personalized Nepali diet recommendation app with AI/ML-powered meal suggestions, built with Flask + SQLite.

---

## Features

- **Personalized diet plans** based on age, gender, diet preference (veg/non-veg/vegan), health goal, and activity level
- **35+ authentic Nepali foods**: Dal Bhat, Momo, Sel Roti, Thukpa, Gundruk, Chatamari, Kwati, and more
- **ML-powered recommendations**: Hybrid content-based + collaborative filtering model
- **Next meal prediction**: Learns from your meal logs to suggest what you'll want next
- **Nutrition tracking**: Calories, protein, carbs, fat, fiber per meal and daily totals
- **Meal logging with ratings**: Rate meals to improve AI accuracy over time
- **SQLite database**: Stores users, foods, meal logs, and diet plans

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, Flask 3.0 |
| Database | SQLite (via `sqlite3` stdlib) |
| ML Model | Hybrid recommender (content-based + collaborative filtering) |
| Frontend | HTML5, CSS3, Vanilla JS |
| Fonts | DM Serif Display, DM Sans, Tiro Devanagari Nepali |

---

## Setup Instructions

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
python app.py
```

The app will:
1. Initialize the SQLite database (`database/nepali_diet.db`)
2. Seed 35+ Nepali food items
3. Start the Flask server at `http://localhost:5000`

---

## Project Structure

```
nepali-diet-app/
├── app.py                    # Flask app, routes
├── requirements.txt
├── database/
│   ├── init_db.py            # DB schema + seed data
│   └── nepali_diet.db        # SQLite database (auto-created)
├── ml_model/
│   └── recommender.py        # Hybrid ML recommender
└── templates/
    ├── index.html            # Onboarding / profile creation
    └── dashboard.html        # Main app dashboard
```

---

## How the ML Model Works

### Content-Based Filtering (60% weight)
Scores each food based on user profile:
- **Diet type match**: Strict filtering (vegan users never see non-veg)
- **Age range match**: Age-appropriate foods (soft khichadi for elderly, etc.)
- **Health goal match**: Foods tagged with matching goals scored higher
- **Calorie preference**: Weight loss users favor low-cal; muscle builders favor high-protein

### Collaborative Filtering (40% weight)
Learns from meal logs:
- Tracks user ratings (1–5 stars)
- Uses global average ratings from other users
- Boosts foods the current user has rated highly before

### Next Meal Prediction
Predicts what you'll want to eat next:
1. Detects your last logged meal type (breakfast → lunch → snack → dinner)
2. Identifies preferred food categories from recent high-rated logs
3. Boosts recommendations in those categories

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/users` | Create user profile |
| GET | `/api/users/<id>` | Get user details |
| GET | `/api/recommend/<user_id>/<meal_type>` | Get meal recommendations |
| GET | `/api/predict_next/<user_id>` | Predict next meal |
| GET | `/api/daily_plan/<user_id>` | Get full day plan |
| POST | `/api/log_meal` | Log a meal with rating |
| GET | `/api/meal_history/<user_id>` | Get meal history |
| GET | `/api/stats/<user_id>` | Get user stats |
| GET | `/api/foods` | List all foods |

---

## Usage Flow

1. Open `http://localhost:5000`
2. Fill in your profile (name, age, diet preference, health goal)
3. Get redirected to your personalized dashboard
4. Browse meal recommendations by meal type
5. Log meals and rate them (⭐ to ⭐⭐⭐⭐⭐)
6. Watch the AI predictions improve over time!

---

## Screenshots

- **Landing Page**: Beautiful Himalayan-themed hero with profile creation form
- **Dashboard**: Sidebar navigation with overview, daily plan, browse meals, AI predictions, and history
- **Daily Plan**: Full-day meal schedule with nutrition totals
- **Browse Meals**: Meal cards with match scores, nutrition info, and log buttons
- **AI Predictions**: ML prediction banner showing next meal suggestions with match percentages

---

Made with ❤️ for Nepali cuisine 🏔️
