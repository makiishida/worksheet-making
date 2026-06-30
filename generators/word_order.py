import json
from utils.gemini_client import generate
from generators.prompts import base_instruction


def run(level: str, words: list[str], grammar: str, count: int = 8) -> dict:
    prompt = f"""
{base_instruction(level, words, grammar)}

Create {count} sentence-ordering exercises. Each item gives shuffled words that students must rearrange into a correct sentence.

Return ONLY valid JSON in this exact format:
{{
  "questions": [
    {{
      "shuffled": ["school", "every", "goes", "she", "to", "day"],
      "answer": "She goes to school every day.",
      "explanation": "主語＋動詞＋場所＋時間の語順です。"
    }}
  ]
}}
"""
    raw = generate(prompt)
    raw = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
    return json.loads(raw)
