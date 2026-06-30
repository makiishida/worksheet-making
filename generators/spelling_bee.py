import json
from utils.gemini_client import generate
from generators.prompts import base_instruction


def run(level: str, words: list[str], grammar: str, count: int = 20) -> dict:
    prompt = f"""
{base_instruction(level, words, grammar)}

Create a Spelling Bee word list with {count} words.
For each word include: the word, phonetic pronunciation (simple romaji-style for Japanese learners), Japanese meaning, and a sample sentence.

Return ONLY valid JSON:
{{
  "words": [
    {{
      "word": "beautiful",
      "phonetic": "byuu-ti-ful",
      "japanese": "美しい",
      "sentence": "The sunset is beautiful.",
      "difficulty": "medium"
    }}
  ]
}}
difficulty: easy / medium / hard
"""
    raw = generate(prompt)
    raw = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
    return json.loads(raw)
