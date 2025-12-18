import requests
import os
from dotenv import load_dotenv
from coffee_rag import CoffeeRAG
import json

class ai_barista:
  def __init__(self):
    load_dotenv() # load in .env variables
    self.ollama_url = os.getenv("OLLAMA_URL")
    self.rag = CoffeeRAG()

    self.system_prompt = """You are a friendly barista. Give short, conversational answers about coffee. No emojis or special characters. Be helpful but brief, like talking to a customer at your coffee shop."""
    self.warm_up_model()

  def warm_up_model(self):
    print("Warming up model...")
    # Simple non-streaming warm-up
    url = f"{self.ollama_url}/api/generate"
    data = {"model": "qwen3:4b", "prompt": "Hi", "stream": False}
    try:
        requests.post(url, json=data)
        print("qwen3:4b Ready!")
    except:
        print("Warm-up failed, continuing...")

  def chat(self, user_query, model="qwen3:4b"):
    relevant_recipes = self.rag.search_recipes(user_query, n_results=1)

    context = ""
    if relevant_recipes:
      recipe = relevant_recipes[0]
      # Short context - just name, description, and method
      context = f"Relevant: {recipe[1]} - {recipe[2]} ({recipe[5]} method)"

    prompt = f"""{self.system_prompt}

{context}

Customer: {user_query}
Barista:"""

    return self.send_message(prompt, model)

  def send_message(self, prompt, model):
    url = f"{self.ollama_url}/api/generate"

    data = {
      "model": model,
      "prompt": prompt,
      "stream": True
    }

    try:
      response = requests.post(url, json=data, stream=True)
      response.raise_for_status()

      full_response = ""

      for line in response.iter_lines():
        if line:
          chunk = json.loads(line)
          if "response" in chunk:
            text = chunk['response']
            print(text, end="", flush=True)
            full_response += text

          if chunk.get('done'):
            print()
            break
      return full_response
    except requests.exceptions.RequestException as e:
      print(f"Error connecting to Ollama: {e}")

if __name__ == "__main__":
  barista = ai_barista()
  while True:
    user_input = input("\nYou: ")

    if user_input.lower() in ['quit', 'exit']:
      break
    print("Qwen: ", end="", flush=True)
    barista.chat(user_input)  # Don't capture response - it streams directly
