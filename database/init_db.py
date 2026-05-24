import sqlite3
import json

DB_PATH = "database/nepali_diet.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        age INTEGER NOT NULL,
        gender TEXT NOT NULL,
        diet_preference TEXT NOT NULL,
        health_goal TEXT NOT NULL,
        activity_level TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS foods (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        nepali_name TEXT,
        category TEXT NOT NULL,
        meal_type TEXT NOT NULL,
        diet_type TEXT NOT NULL,
        calories INTEGER,
        protein REAL,
        carbs REAL,
        fat REAL,
        fiber REAL,
        age_min INTEGER DEFAULT 0,
        age_max INTEGER DEFAULT 120,
        health_goals TEXT,
        ingredients TEXT,
        description TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS meal_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        food_id INTEGER NOT NULL,
        meal_type TEXT NOT NULL,
        rating INTEGER DEFAULT 3,
        logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (food_id) REFERENCES foods(id)
    )''')

    conn.commit()
    seed_foods(c)
    conn.commit()
    conn.close()
    print("Database initialized.")

def seed_foods(c):
    c.execute("SELECT COUNT(*) FROM foods")
    if c.fetchone()[0] > 0:
        return

    foods = [
        ("Sel Roti", "सेल रोटी", "bread", "breakfast", "vegetarian", 280, 5, 55, 6, 1, 5, 120, '["weight_gain","muscle_build"]', "Rice flour, sugar, oil", "Traditional ring-shaped rice bread, crispy outside and soft inside"),
        ("Chiura with Dahi", "चिउरा दही", "grain", "breakfast", "vegetarian", 220, 8, 42, 3, 1, 5, 80, '["weight_loss","balanced"]', "Beaten rice, yogurt", "Light beaten rice with creamy yogurt, a classic Nepali breakfast"),
        ("Aloo Paratha", "आलु परौठा", "bread", "breakfast", "vegetarian", 310, 7, 48, 10, 3, 8, 120, '["balanced","weight_gain"]', "Wheat flour, potato, spices", "Stuffed flatbread with spiced mashed potatoes"),
        ("Dhido with Gundruk", "ढिडो र गुन्द्रुक", "grain", "breakfast", "vegetarian", 260, 6, 52, 2, 4, 10, 80, '["weight_loss","balanced"]', "Buckwheat flour, fermented leafy greens", "Traditional Nepali thick porridge with fermented greens"),
        ("Kwati Soup", "क्वाटी", "soup", "breakfast", "vegan", 180, 12, 28, 2, 8, 18, 120, '["weight_loss","muscle_build","balanced"]', "Mixed sprouted beans, spices", "Protein-rich sprouted bean soup"),
        ("Beaten Rice Snack", "भटमास सँग चिउरा", "snack", "breakfast", "vegan", 200, 9, 35, 5, 3, 5, 120, '["balanced","weight_loss"]', "Beaten rice, roasted soybeans, chili", "Crunchy beaten rice with roasted soybeans"),
        ("Egg Bhurji", "अण्डा भुर्जी", "egg", "breakfast", "non-vegetarian", 220, 14, 8, 15, 1, 5, 120, '["muscle_build","weight_loss"]', "Eggs, onion, tomato, spices", "Scrambled eggs with Nepali spices and vegetables"),
        ("Milk Tea with Roti", "चिया रोटी", "beverage", "breakfast", "vegetarian", 190, 5, 38, 4, 2, 5, 120, '["balanced"]', "Wheat flour flatbread, milk tea", "Simple Nepali morning combination"),
        ("Dal Bhat Tarkari", "दाल भात तरकारी", "main", "lunch", "vegetarian", 450, 18, 78, 6, 8, 5, 120, '["balanced","weight_loss","muscle_build"]', "Lentils, rice, seasonal vegetables", "The quintessential Nepali meal - lentil soup, rice, and vegetables"),
        ("Thukpa", "थुक्पा", "noodle", "lunch", "non-vegetarian", 380, 20, 52, 8, 5, 5, 120, '["balanced","weight_gain"]', "Wheat noodles, chicken, vegetables", "Tibetan-influenced noodle soup popular in hilly regions"),
        ("Momo", "मम:", "dumpling", "lunch", "non-vegetarian", 350, 16, 42, 12, 2, 8, 120, '["balanced","weight_gain"]', "Wheat dough, minced meat, spices", "Beloved steamed dumplings"),
        ("Vegetable Momo", "तरकारी मम:", "dumpling", "lunch", "vegetarian", 280, 10, 44, 7, 4, 8, 120, '["balanced","weight_loss"]', "Wheat dough, mixed vegetables, tofu", "Steamed vegetable dumplings"),
        ("Gundruk Soup", "गुन्द्रुक झोल", "soup", "lunch", "vegan", 120, 5, 18, 1, 6, 5, 120, '["weight_loss","balanced"]', "Fermented leafy greens, spices", "Tangy fermented greens soup, rich in probiotics"),
        ("Chatamari", "चतांमरि", "bread", "lunch", "non-vegetarian", 320, 14, 38, 12, 2, 5, 120, '["balanced"]', "Rice flour crepe, minced meat, egg", "Newari rice crepe topped with meat and egg"),
        ("Samay Baji", "समय बाजी", "platter", "lunch", "non-vegetarian", 420, 22, 55, 14, 4, 18, 120, '["muscle_build","balanced"]', "Beaten rice, dried meat, soybeans, egg, ginger", "Traditional Newari ceremonial platter"),
        ("Aloo Tama", "आलु तामा", "curry", "lunch", "vegan", 230, 6, 42, 4, 7, 5, 120, '["weight_loss","balanced"]', "Potato, bamboo shoots, black-eyed peas", "Tangy potato and fermented bamboo shoot curry"),
        ("Yak Meat Curry", "च्याङ्ग्रा मासु", "curry", "lunch", "non-vegetarian", 380, 28, 15, 22, 2, 18, 120, '["muscle_build","weight_gain"]', "Yak meat, Himalayan spices, ginger garlic", "High-altitude Himalayan yak meat delicacy"),
        ("Buckwheat Pancake", "फापर रोटी", "bread", "lunch", "vegan", 240, 7, 45, 3, 5, 5, 120, '["weight_loss","balanced"]', "Buckwheat flour, water, salt", "Gluten-free mountain pancake"),
        ("Light Dal Bhat", "हल्का दाल भात", "main", "dinner", "vegetarian", 360, 14, 65, 3, 6, 5, 120, '["weight_loss","balanced"]', "Lentils, rice, green vegetable", "Lighter evening version of dal bhat"),
        ("Khichadi", "खिचडी", "main", "dinner", "vegetarian", 310, 12, 58, 4, 5, 5, 120, '["weight_loss","balanced","elderly"]', "Rice, moong lentils, ghee, spices", "Comforting one-pot rice and lentil dish"),
        ("Sukuti with Salad", "सुकुटी", "main", "dinner", "non-vegetarian", 290, 32, 8, 14, 3, 18, 120, '["weight_loss","muscle_build"]', "Dried buffalo meat, onion, tomato, mustard", "Smoked dried meat with fresh salad"),
        ("Vegetable Curry with Roti", "तरकारी र रोटी", "main", "dinner", "vegan", 320, 9, 52, 7, 8, 5, 120, '["weight_loss","balanced"]', "Seasonal vegetables, wheat roti", "Simple wholesome vegetable curry"),
        ("Mushroom Tarkari", "च्याउ तरकारी", "curry", "dinner", "vegan", 180, 8, 22, 5, 6, 5, 120, '["weight_loss","balanced"]', "Wild mushrooms, garlic, turmeric, coriander", "Earthy Himalayan mushroom curry"),
        ("Chhoila", "छोयला", "side", "dinner", "non-vegetarian", 260, 24, 6, 16, 1, 18, 120, '["muscle_build","weight_loss"]', "Grilled buffalo meat, mustard oil, spices", "Spiced chargrilled Newari meat dish"),
        ("Sisnu Saag", "सिस्नु साग", "vegetable", "dinner", "vegan", 90, 5, 14, 1, 5, 5, 120, '["weight_loss","balanced","elderly"]', "Stinging nettle, garlic, mustard oil", "Nutritious wild nettle greens stir-fry"),
        ("Roasted Corn", "भुटेको मकै", "snack", "snack", "vegan", 140, 4, 28, 2, 3, 5, 120, '["weight_loss","balanced"]', "Corn, salt, chili", "Simple roasted corn snack"),
        ("Nimki", "निम्की", "snack", "snack", "vegetarian", 180, 3, 24, 8, 1, 5, 120, '["balanced"]', "Flour, ajwain, oil", "Crispy savory biscuits"),
        ("Fara", "फरा", "snack", "snack", "vegetarian", 200, 8, 36, 3, 3, 5, 120, '["balanced","weight_loss"]', "Rice flour, lentil, ginger", "Steamed rice flour dumplings"),
        ("Lapsi Candy", "लप्सी", "fruit", "snack", "vegan", 80, 1, 20, 0, 2, 5, 120, '["balanced","weight_loss"]', "Lapsi hog plum, salt, chili", "Tangy Nepali hog plum snack"),
        ("Yomari", "योमरी", "sweet", "snack", "vegetarian", 250, 5, 48, 5, 2, 5, 120, '["balanced","weight_gain"]', "Rice flour, molasses, sesame", "Sweet steamed rice dumplings filled with molasses"),
        ("Sweet Chiura", "मीठो चिउरा", "grain", "breakfast", "vegetarian", 200, 4, 42, 3, 1, 5, 12, '["balanced"]', "Beaten rice, sugar, ghee", "Sweet beaten rice for children"),
        ("Milk Kheer", "खिर", "dessert", "dinner", "vegetarian", 280, 7, 52, 6, 1, 2, 12, '["weight_gain","balanced"]', "Rice, milk, sugar, cardamom", "Creamy rice pudding"),
        ("Soft Khichadi", "नरम खिचडी", "main", "dinner", "vegetarian", 280, 10, 52, 4, 4, 60, 120, '["balanced","elderly"]', "Rice, lentils, ghee, cumin", "Soft easy-to-digest rice-lentil porridge"),
        ("Yogurt Rice", "दही भात", "main", "lunch", "vegetarian", 290, 9, 56, 3, 1, 60, 120, '["balanced","weight_loss","elderly"]', "Rice, yogurt, curry leaves, mustard seeds", "Cooling probiotic rice dish"),
    ]

    c.executemany('''INSERT INTO foods 
        (name, nepali_name, category, meal_type, diet_type, calories, protein, carbs, fat, fiber,
         age_min, age_max, health_goals, ingredients, description)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', foods)
    print(f"Seeded {len(foods)} food items.")

if __name__ == "__main__":
    init_db()
