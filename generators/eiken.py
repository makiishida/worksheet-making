import json
from utils.gemini_client import generate
from generators.prompts import base_instruction


def run(level: str, words: list[str], grammar: str, count: int = 5) -> dict:
    prompt = f"""
{base_instruction(level, words, grammar)}

Create {count} Eiken-style multiple-choice questions. Each question is a sentence with a blank, and 4 choices (A-D) where only one is correct.

Return ONLY valid JSON in this exact format:
{{
  "questions": [
    {{
      "sentence": "Tom is good ( ) playing soccer.",
      "choices": {{"A": "at", "B": "in", "C": "on", "D": "for"}},
      "answer": "A",
      "explanation": "be good at ～ で「～が得意」という意味。"
    }}
  ]
}}
"""
    raw = generate(prompt)
    raw = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
    return json.loads(raw)
