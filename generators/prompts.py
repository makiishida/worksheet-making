"""共通プロンプトヘルパー"""

LEVEL_MAP = {
    "小学生": "elementary school students (ages 6-12), very simple English",
    "中学生": "junior high school students (ages 12-15), basic to intermediate English",
    "高校生": "high school students (ages 15-18), intermediate to advanced English",
    "英検5級": "Eiken Grade 5 (very basic English, simple vocabulary)",
    "英検4級": "Eiken Grade 4 (basic English)",
    "英検3級": "Eiken Grade 3 (elementary English)",
    "英検準2級": "Eiken Grade Pre-2 (lower intermediate English)",
    "英検2級": "Eiken Grade 2 (intermediate English)",
    "英検準1級": "Eiken Grade Pre-1 (upper intermediate English)",
}

GRAMMAR_TOPICS = [
    "なし（自由）",
    "現在形 (Present Simple)",
    "過去形 (Past Simple)",
    "現在進行形 (Present Continuous)",
    "未来形 (Future: will / be going to)",
    "現在完了形 (Present Perfect)",
    "前置詞 (Prepositions)",
    "比較級・最上級 (Comparatives & Superlatives)",
    "不定詞 (Infinitives)",
    "動名詞 (Gerunds)",
    "助動詞 (Modal Verbs)",
    "受動態 (Passive Voice)",
    "関係代名詞 (Relative Pronouns)",
    "仮定法 (Conditionals)",
    "冠詞 (Articles)",
    "名詞の複数形 (Plural Nouns)",
    "疑問詞 (Wh-questions)",
    "接続詞 (Conjunctions)",
]

def level_desc(level: str) -> str:
    return LEVEL_MAP.get(level, "general English learners")

def vocab_section(words: list[str]) -> str:
    if not words:
        return ""
    return f"Focus vocabulary: {', '.join(words)}"

def grammar_section(grammar: str) -> str:
    if not grammar or grammar == "なし（自由）":
        return ""
    return f"Grammar focus: {grammar}"

def base_instruction(level: str, words: list[str], grammar: str) -> str:
    parts = [
        f"Target audience: {level_desc(level)}.",
        vocab_section(words),
        grammar_section(grammar),
        "Use natural, classroom-appropriate English.",
        "Output only the requested content — no extra commentary.",
    ]
    return "\n".join(p for p in parts if p)
