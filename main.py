import requests
import json
import os
from dotenv import load_dotenv

# load env variables
load_dotenv()

def chat(prompt, model = "qwen2.5:7b"):
  url = f"{os.getenv("OLLAMA_URL")}/api/generate"

  data = {
    "model": model,
    "prompt": prompt,
    "stream": False
  }
  # attempt to make the request with error handling
  try:
    response = requests.post(url, json=data) # send data so model can give response
    response.raise_for_status() # raise just incase there is some error
    return response.json()["response"]  # return the llm's response
  except requests.exceptions.RequestException as e:
    return f"Error: {e}"

def stream(prompt, model="qwen2.5:7b"):
  url = f"{os.getenv("OLLAMA_URL")}/api/generate"

  data = {
    "model": model,
    "prompt": prompt,
    "stream": True
  }

  # stream the responses line by line
  try:
    response = requests.post(url, json=data, stream=True)
    response.raise_for_status()

    for line in response.iter_lines():
      if line:
        chunk = json.loads(line)
        if "response" in chunk:
          print(chunk["response"], end="", flush=True)
        if chunk.get("done"):
          print()
          break
  except requests.exceptions.RequestException as e:
    print(f"Error: {e}")

if __name__ == "__main__":
  while True:
    user_input = input("\nJacob: ")
    if user_input.lower() in ['quit', 'exit']:
      break
    print("Qwen: ", end ="")
    stream(user_input)
