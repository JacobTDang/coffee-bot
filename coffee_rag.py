import chromadb
from sentence_transformers import SentenceTransformer
from coffee_database import CoffeeDataBase
import json
import os

class CoffeeRAG:
  def __init__(self):
    self.db = CoffeeDataBase()

    # model cache configurations
    model_path = "./models/sentence-transformer"
    # check if local model exists
    if os.path.exists(model_path):
      print("Loading cached all-MiniLM-L6-v2 model")
      self.embedding_model = SentenceTransformer(model_path)
    else:
      # if the local model doesn't exist, then...
      print("Downloading 'all-MiniLM-L6-v2' model...")
      self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
      os.makedirs("./models", exist_ok=True)
      self.embedding_model.save(model_path)

    # chromadb setup
    self.chroma_client = chromadb.Client()
    self.collection = self.chroma_client.get_or_create_collection("coffee_recipes")

    # sync database to chroma
    self.update_chroma()

  def update_chroma(self):
    # this will convert all of the recipes in the vectors and store them in chroma that dont exist yet in our collection
    recipes = self.db.get_all_recipes()

    for recipe in recipes:
      # get id for comparission
      recipe_id = recipe[0]

      try:
        existing = self.collection.get(ids=[f"recipe_{recipe_id}"])
        if existing['ids']: # if the ids list is not empty
          continue
      except:
        pass

      self.add_vector(recipe)


  def add_vector(self, recipe):
    recipe_id, name, description, ingredients, instructions, brew_method, difficulty, prep_time, created_at, story = recipe

    # create searchable text (what the user could ask about)
    searchable_text = f"{name} {description} {ingredients} {brew_method} {difficulty} {story}"
    # convert to a vector
    embedding = self.embedding_model.encode(searchable_text)

    # store data to collection in chroma
    self.collection.add(
    documents=[searchable_text],
    embeddings=[embedding.tolist()],
    metadatas=[{
      "recipe_id": recipe_id,
      "name": name,
      "brew_method": brew_method,
      "difficulty": difficulty
      }],
    ids=[f'recipe_{recipe_id}']
    )

  def search_recipes(self, query, n_results = 2):
    # searches for recipes in semantic similarity

    #convert the user's query to an vector
    query_embedding = self.embedding_model.encode(query)

    # search chroma for n_results similar vectors
    results = self.collection.query(
      query_embeddings=[query_embedding.tolist()],
      n_results=n_results
    )

    # get the full recipe
    found_recipes = []
    if results["metadatas"] and results["metadatas"][0]:
      for recipe_id in [meta["recipe_id"] for meta in results["metadatas"][0]]:
        recipe = self.db.get_recipe_by_id(recipe_id)
        found_recipes.append(recipe)
    else:
      print("No matching recipes found")
    return found_recipes

  def format_recipe(self, recipe):
    recipe_id, name, description, ingredients, instructions, brew_method, difficulty, prep_time, created_at, story = recipe
    ingredients_list = json.loads(ingredients)

    return f"""
    Recipe: {name}
    Description: {description}
    Brew Method: {brew_method}
    Difficulty: {difficulty}
    Prep Time: {prep_time} minutes

    Ingredients:
    {chr(10).join(f"- {ingredient}" for ingredient in ingredients_list)}

    Instructions:
    {instructions}

    Why choose this: {story}
  """

if __name__ == "__main__":
  # rag pipeline flow
  # user question -> vector search -> retrieve recipes -> augment prompt ->  AI response
  rag = CoffeeRAG()
  recipes = rag.search_recipes("espresso")
  print(rag.format_recipe(recipes[0]))
