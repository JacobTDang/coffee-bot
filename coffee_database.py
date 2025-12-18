import sqlite3
import json

class CoffeeDataBase:
  def __init__(self, db_path="coffee_recipes.db"):
    self.db_path = db_path
    self.create_tables()
    self.populate_sample_data()

  def create_tables(self):
    # create the reipe table structure

    conn = sqlite3.connect(self.db_path) # connect to the database
    cursor = conn.cursor() # cursor to exectue commands

    # sql command
    cursor.execute('''
      CREATE TABLE IF NOT EXISTS recipes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        ingredients TEXT,
        instructions TEXT,
        brew_method TEXT,
        difficulty TEXT,
        prep_time_minutes INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        story TEXT
      )
    ''')
    table_exists = cursor.fetchone() is None

    conn.commit()
    conn.close()
    if not table_exists:
      print("Database created")
    else:
      print("Connected to existing database")

  def populate_sample_data(self):
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()

    # check to see if data exist
    cursor.execute("SELECT COUNT(*) FROM recipes")
    if cursor.fetchone()[0] > 0:
      conn.close()
      return

    # Sample coffee recipes
    sample_recipes = [
        {
            "name": "Classic Espresso",
            "description": "Strong, concentrated coffee shot with rich crema",
            "ingredients": json.dumps([
                "18g freshly ground coffee (fine grind)",
                "36g hot water (200°F)"
            ]),
            "instructions": "1. Preheat portafilter\n2. Grind 18g coffee finely\n3. Distribute and tamp evenly\n4. Extract for 25-30 seconds\n5. Should yield 36g liquid with golden crema",
            "brew_method": "espresso_machine",
            "difficulty": "medium",
            "prep_time_minutes": 3
        },
        {
            "name": "Cappuccino",
            "description": "Espresso with steamed milk and thick microfoam",
            "ingredients": json.dumps([
                "1 shot espresso (18g coffee)",
                "150ml whole milk",
                "Optional: cocoa powder for dusting"
            ]),
            "instructions": "1. Prepare espresso shot\n2. Steam milk to 150°F creating microfoam\n3. Pour steamed milk into espresso\n4. Spoon thick foam on top\n5. Optional: dust with cocoa",
            "brew_method": "espresso_machine",
            "difficulty": "medium",
            "prep_time_minutes": 5
        },
        {
            "name": "Pour Over V60",
            "description": "Clean, bright coffee with excellent clarity of flavors",
            "ingredients": json.dumps([
                "22g medium-fine ground coffee",
                "350g hot water (205°F)",
                "V60 paper filter"
            ]),
            "instructions": "1. Rinse filter and preheat V60\n2. Add coffee, create well in center\n3. Bloom with 44g water for 30 seconds\n4. Pour in circular motions, finish by 2:30\n5. Total brew time: 3-4 minutes",
            "brew_method": "pour_over",
            "difficulty": "hard",
            "prep_time_minutes": 6
        },
        {
            "name": "French Press",
            "description": "Full-bodied coffee with rich oils and sediment",
            "ingredients": json.dumps([
                "30g coarse ground coffee",
                "500ml hot water (200°F)"
            ]),
            "instructions": "1. Add coarse ground coffee to press\n2. Pour hot water, stir gently\n3. Place lid, don't press yet\n4. Steep for 4 minutes\n5. Press down slowly and serve immediately",
            "brew_method": "immersion",
            "difficulty": "easy",
            "prep_time_minutes": 8
        }
    ]

    # Insert the recipes
    for recipe in sample_recipes:
        cursor.execute('''
            INSERT INTO recipes (name, description, ingredients, instructions, brew_method, difficulty, prep_time_minutes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            recipe["name"],
            recipe["description"],
            recipe["ingredients"],
            recipe["instructions"],
            recipe["brew_method"],
            recipe["difficulty"],
            recipe["prep_time_minutes"]
        ))

    conn.commit()
    conn.close()
    print(f"Added {len(sample_recipes)} sample recipes")

  def get_all_recipes(self):
    """Retrieve all recipes from database"""
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM recipes")
    recipes = cursor.fetchall()

    conn.close()
    return recipes

  def search_by_brew_method(self, brew_method):
    """Find recipes by brewing method"""
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM recipes WHERE brew_method = ?", (brew_method,))
    recipes = cursor.fetchall()

    conn.close()
    return recipes

  def get_recipe_by_id(self, recipe_id):
    """Get a specific recipe by ID"""
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,))
    recipe = cursor.fetchone()

    conn.close()
    return recipe

  def add_recipe(self, recipe):
    # add a single recipe into the database
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO recipes (name, description, ingredients, instructions, brew_method, difficulty, prep_time_minutes, story)
    VALUES(?, ?, ?, ?, ?, ?, ?, ?)
    """,(
            recipe["name"],
            recipe["description"],
            recipe["ingredients"],
            recipe["instructions"],
            recipe["brew_method"],
            recipe["difficulty"],
            recipe["prep_time_minutes"],
            recipe['story']
        )
    )
    conn.commit()
    conn.close()

  def clear_all_recipes(self):
    # pretty much drops all values in the table
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM recipes")
    conn.commit()
    conn.close()

if __name__ == "__main__":
  # Test the database
  pass
