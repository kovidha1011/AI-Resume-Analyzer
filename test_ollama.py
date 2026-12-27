
from ollama_client import ask_ai

prompt = """
You are an expert resume reviewer.
Explain in simple English what makes a good Python developer resume.
Give me 5 important points.
"""

print("Connecting to Gemma 3...")
print("AI is thinking. Please wait...\n")

answer = ask_ai(prompt)

print("========== AI RESPONSE ==========")
print(answer)
print("=================================")
