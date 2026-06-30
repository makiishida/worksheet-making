import json
from utils.gemini_client import generate
from generators.prompts import base_instruction


def run(level: str, words: list[str], grammar: str, count: int = 6) -> dict:
    prompt = f"""
{base_instruction(level, words, grammar)}

Create {count} conversation card pairs for pair-work speaking practice.
Each card has a Question (Student A asks) and a suggested Answer (Student B replies), plus a follow-up prompt.

Return ONLY valid JSON:
{{
  "cards": [
    {{
      "topic": "Daily Routine",
      "question": "What time do you wake up?",
      "sample_answer": "I wake up at 7 o'clock.",
      "follow_up": "What do you do after that?",
      "japanese_hint": "何時に起きますか？"
    }}
  ]
}}
"""
    raw = generate(prompt)
    raw = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
    return json.loads(raw)
