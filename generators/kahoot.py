import json
from utils.gemini_client import generate
from generators.prompts import base_instruction


def run(level: str, words: list[str], grammar: str, count: int = 10) -> dict:
    prompt = f"""
{base_instruction(level, words, grammar)}

Create {count} Kahoot-style quiz questions. Each has a question, 4 answer options, the correct answer index (0-3), and a time limit suggestion.

Return ONLY valid JSON:
{{
  "questions": [
    {{
      "question": "Which sentence is correct?",
      "options": [
        "She go to school.",
        "She goes to school.",
        "She going to school.",
        "She gone to school."
      ],
      "correct": 1,
      "time_seconds": 20,
      "explanation": "三人称単数の現在形は動詞に -s/-es を付けます。"
    }}
  ]
}}
"""
    raw = generate(prompt)
    raw = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
    return json.loads(raw)
