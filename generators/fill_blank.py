import json
from utils.gemini_client import generate
from generators.prompts import base_instruction


def run(level: str, words: list[str], grammar: str, count: int = 10) -> dict:
    prompt = f"""
{base_instruction(level, words, grammar)}

Create {count} fill-in-the-blank sentences. Each sentence should have exactly ONE blank marked as _____.

Return ONLY valid JSON in this exact format:
{{
  "questions": [
    {{
      "sentence": "She ___ to school every day.",
      "answer": "walks",
      "hint": "動詞の現在形",
      "explanation": "主語が三人称単数なので動詞に s を付けます。"
    }}
  ]
}}
"""
    raw = generate(prompt)
    raw = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
    return json.loads(raw)
