import json
from utils.gemini_client import generate
from generators.prompts import base_instruction


def run(level: str, words: list[str], grammar: str, count: int = 4) -> dict:
    prompt = f"""
{base_instruction(level, words, grammar)}

Create {count} role-play scenario cards for classroom use.
Each card has a situation, roles for two students (A and B), useful phrases, and a goal.

Return ONLY valid JSON:
{{
  "scenarios": [
    {{
      "title": "At the Restaurant",
      "situation": "Student A is a customer. Student B is a waiter.",
      "role_a": "Customer — order food and ask for the bill.",
      "role_b": "Waiter — greet, take the order, and bring the bill.",
      "useful_phrases": ["Can I have...", "What would you like?", "How much is it?"],
      "goal": "Practice ordering food in English.",
      "japanese_situation": "レストランで注文する場面です。"
    }}
  ]
}}
"""
    raw = generate(prompt)
    raw = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
    return json.loads(raw)
