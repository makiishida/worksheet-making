import json, random
from utils.gemini_client import generate
from generators.prompts import base_instruction


def run(level: str, words: list[str], grammar: str) -> dict:
    prompt = f"""
{base_instruction(level, words, grammar)}

Generate exactly 24 short English words or phrases suitable for a 5x5 Bingo card (center is FREE space).
Words should be related to the vocabulary and grammar focus. Keep each item short (1-3 words max).

Return ONLY valid JSON:
{{
  "words": ["apple", "run", "happy", ...]
}}
Exactly 24 items.
"""
    raw = generate(prompt)
    raw = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
    data = json.loads(raw)
    word_list = data["words"][:24]
    random.shuffle(word_list)

    # Build 5x5 grid with FREE in center
    grid = []
    idx = 0
    for row in range(5):
        r = []
        for col in range(5):
            if row == 2 and col == 2:
                r.append("⭐ FREE")
            else:
                r.append(word_list[idx] if idx < len(word_list) else "")
                idx += 1
        grid.append(r)

    return {"grid": grid, "all_words": word_list}
