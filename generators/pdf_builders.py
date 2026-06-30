"""各ワークシートタイプのPDFブロック変換"""
from reportlab.lib.units import mm


def fill_blank_blocks(data: dict, show_answers: bool) -> list[dict]:
    blocks = [{"type": "heading", "text": "Fill in the Blank　穴埋め問題"}]
    for i, q in enumerate(data["questions"], 1):
        blocks.append({"type": "body", "text": f"{i}. {q['sentence']}"})
        if q.get("hint"):
            blocks.append({"type": "small", "text": f"   ヒント: {q['hint']}"})
        if show_answers:
            blocks.append({"type": "small", "text": f"   ✓ {q['answer']}　—　{q.get('explanation', '')}"})
        blocks.append({"type": "spacer", "height": 2})
    return blocks


def word_order_blocks(data: dict, show_answers: bool) -> list[dict]:
    blocks = [{"type": "heading", "text": "Word Order　並べ替え問題"}]
    for i, q in enumerate(data["questions"], 1):
        shuffled = "  /  ".join(q["shuffled"])
        blocks.append({"type": "body", "text": f"{i}.  [ {shuffled} ]"})
        blocks.append({"type": "body", "text": "    → _________________________________________________"})
        if show_answers:
            blocks.append({"type": "small", "text": f"   ✓ {q['answer']}　—　{q.get('explanation', '')}"})
        blocks.append({"type": "spacer", "height": 2})
    return blocks


def eiken_blocks(data: dict, show_answers: bool) -> list[dict]:
    blocks = [{"type": "heading", "text": "英検形式　Multiple Choice"}]
    for i, q in enumerate(data["questions"], 1):
        blocks.append({"type": "body", "text": f"{i}. {q['sentence']}"})
        for key, val in q["choices"].items():
            blocks.append({"type": "body", "text": f"   ({key})  {val}"})
        if show_answers:
            blocks.append({"type": "small", "text": f"   ✓ ({q['answer']})　—　{q.get('explanation', '')}"})
        blocks.append({"type": "spacer", "height": 3})
    return blocks


def bingo_blocks(data: dict, show_answers: bool) -> list[dict]:
    blocks = [{"type": "heading", "text": "Bingo Card　ビンゴカード"}]
    header = ["B", "I", "N", "G", "O"]
    table_data = [header] + data["grid"]
    col_w = [30*mm] * 5
    blocks.append({"type": "table", "data": table_data, "col_widths": col_w})
    return blocks


def conversation_blocks(data: dict, show_answers: bool) -> list[dict]:
    blocks = [{"type": "heading", "text": "Conversation Cards　会話カード"}]
    for i, card in enumerate(data["cards"], 1):
        blocks.append({"type": "body", "text": f"Card {i}：{card.get('topic', '')}"})
        blocks.append({"type": "body", "text": f"  A: {card['question']}"})
        if card.get("japanese_hint"):
            blocks.append({"type": "small", "text": f"     ({card['japanese_hint']})"})
        blocks.append({"type": "body", "text": f"  B: ___________________________________________"})
        if show_answers:
            blocks.append({"type": "small", "text": f"   Sample: {card['sample_answer']}"})
        if card.get("follow_up"):
            blocks.append({"type": "small", "text": f"   Follow-up: {card['follow_up']}"})
        blocks.append({"type": "divider"})
    return blocks


def roleplay_blocks(data: dict, show_answers: bool) -> list[dict]:
    blocks = [{"type": "heading", "text": "Role Play Cards　ロールプレイカード"}]
    for sc in data["scenarios"]:
        blocks.append({"type": "body", "text": f"■ {sc['title']}"})
        blocks.append({"type": "body", "text": sc.get("japanese_situation", sc["situation"])})
        blocks.append({"type": "body", "text": f"Student A: {sc['role_a']}"})
        blocks.append({"type": "body", "text": f"Student B: {sc['role_b']}"})
        phrases = "  /  ".join(sc.get("useful_phrases", []))
        if phrases:
            blocks.append({"type": "small", "text": f"Useful phrases: {phrases}"})
        blocks.append({"type": "divider"})
    return blocks


def spelling_bee_blocks(data: dict, show_answers: bool) -> list[dict]:
    blocks = [{"type": "heading", "text": "Spelling Bee List"}]
    header = ["#", "Word", "Phonetic", "Japanese", "Sentence"]
    rows = [header]
    for i, w in enumerate(data["words"], 1):
        rows.append([
            str(i),
            w["word"],
            w.get("phonetic", ""),
            w.get("japanese", ""),
            w.get("sentence", ""),
        ])
    col_w = [8*mm, 28*mm, 28*mm, 28*mm, 68*mm]
    blocks.append({"type": "table", "data": rows, "col_widths": col_w})
    return blocks


def kahoot_blocks(data: dict, show_answers: bool) -> list[dict]:
    blocks = [{"type": "heading", "text": "Kahoot! Quiz Questions"}]
    for i, q in enumerate(data["questions"], 1):
        blocks.append({"type": "body", "text": f"Q{i}: {q['question']}"})
        labels = ["①", "②", "③", "④"]
        for j, opt in enumerate(q["options"]):
            blocks.append({"type": "body", "text": f"   {labels[j]} {opt}"})
        blocks.append({"type": "small", "text": f"   Time: {q.get('time_seconds', 20)}s"})
        if show_answers:
            correct_label = labels[q["correct"]]
            blocks.append({"type": "small", "text": f"   ✓ {correct_label}　—　{q.get('explanation', '')}"})
        blocks.append({"type": "spacer", "height": 3})
    return blocks


BUILDER_MAP = {
    "穴埋め問題": fill_blank_blocks,
    "並べ替え問題": word_order_blocks,
    "英検形式問題": eiken_blocks,
    "ビンゴ": bingo_blocks,
    "会話カード": conversation_blocks,
    "ロールプレイカード": roleplay_blocks,
    "Spelling Bee": spelling_bee_blocks,
    "Kahoot クイズ": kahoot_blocks,
}
