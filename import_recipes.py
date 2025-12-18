import pandas as pd
from coffee_database import CoffeeDataBase
import json

def basic_df_test():
  df = pd.read_excel("recipes.xlsx")

  # show the basics of the dataframe
  print(f"Shape (rows, cols) {df.shape}")
  print(f"Column names: {df.columns}")
  print(f"First 3 rows: \n{df.head(3)}")

  print(f"\n Data Types: \n{df.dtypes}")

  print(f"Recipe names: ")
  print(df['name'].head(5))
  esspresso_drinks = df[df['brew_method'] == 'Espresso machine']
  print(f"\nFound {len(esspresso_drinks)} espresso-based drinks")

  return df

def clean_data(df):
  # clean and prepare the data for import
  df = df.fillna('') # replace all NaN with empty strings

  # standarize column names to match database
  column_mapping = {
    'name': 'name',
    'description': 'description',
    'ingredients': 'ingredients',
    'instructions_to_brew': 'instructions',
    'brew_method': 'brew_method',
    'difficulty': 'difficulty',
    'prep_time_minutes': 'prep_time_minutes',
    'story': 'story'
  }

  df = df.rename(columns=column_mapping)

  return df

def transform_data(df):
  # transform data to match database requirements

  def format_ingredients(ingredient_str):
    if pd.isna(ingredient_str) or ingredient_str == "":
      return json.dumps([])

    # Split by semicolon and clean
    ingredient_list = [item.strip() for item in str(ingredient_str).split(';')]
    return json.dumps(ingredient_list)

  # Apply the function to ingredients column
  df['ingredients'] = df['ingredients'].apply(format_ingredients)

  # Add searchable text for RAG
  df['searchable_text'] = (
    df['name'] + ' ' +
    df['description'] + ' ' +
    df['brew_method'] + ' ' +
    df['difficulty'] + ' ' +
    df['story']
  )

  print("Transformed data for database import")
  return df

def import_to_db(df):
  # import df values to sqlite database
  db = CoffeeDataBase()

  # need to pass in a dictionary with corresponding values
  for index, row in df.iterrows():
    print(f"Processing: {row['name']}")

    # create the recipe dictionary object
    recipe = {
      'name': row['name'],
      'description': row['description'],
      'ingredients': row['ingredients'],
      'instructions': row['instructions'],
      'brew_method': row['brew_method'],
      'difficulty': row['difficulty'],
      'prep_time_minutes': row['prep_time_minutes'],
      'story': row['story']
    }

    db.add_recipe(recipe)

def clear_databases():
  # clear from sqlite database
  db = CoffeeDataBase()
  db.clear_all_recipes()

  # clear from chroma database
  from coffee_rag import CoffeeRAG
  rag = CoffeeRAG()
  rag.chroma_client.delete_collection("coffee_recipes")

if __name__ == "__main__":
  clear_databases()
  df = basic_df_test()
  df_clean = clean_data(df)
  df_transform = transform_data(df_clean)
  import_to_db(df_transform)
