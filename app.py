import streamlit as st
import json
import random
from datetime import date

from generators.prompts import GRAMMAR_TOPICS, LEVEL_MAP
from generators import fill_blank, word_order, eiken, bingo, conversation, roleplay, spelling_bee, kahoot
from generators.pdf_builders import BUILDER_MAP
from utils.pdf_export import build_pdf

# ──────────────────────────────────────────────
# Page config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI ワークシート自動生成",
    page_icon="📝",
    layout="wide",
)

st.markdown("""
<style>
    .main-title { font-size: 2rem; font-weight: 700; color: #1a1a2e; }
    .sub-title  { color: #555; margin-bottom: 1rem; }
    .card {
        background: #f8faff;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        border: 1px solid #d8e4f0;
        margin-bottom: 1rem;
    }
    .tag {
        display: inline-block;
        background: #4a90d9;
        color: white;
        border-radius: 6px;
        padding: 2px 10px;
        font-size: 0.8rem;
        margin-right: 4px;
    }
    .answer-box {
        background: #e8f5e9;
        border-left: 4px solid #43a047;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        margin-top: 0.3rem;
    }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/edit-file.png", width=64)
    st.markdown("## ⚙️ 設定")

    worksheet_type = st.selectbox(
        "ワークシートの種類",
        list(BUILDER_MAP.keys()),
        help="作成したい教材の種類を選んでください",
    )

    level = st.selectbox(
        "レベル",
        list(LEVEL_MAP.keys()),
        index=1,
    )

    grammar = st.selectbox(
        "文法トピック",
        GRAMMAR_TOPICS,
    )

    st.markdown("### 単語リスト")
    vocab_input = st.text_area(
        "単語を入力（1行1語、またはカンマ区切り）",
        placeholder="例:\napple\nrun\nhappy\n\nまたは: apple, run, happy",
        height=130,
    )

    st.markdown("### オプション")
    count = st.slider("問題数", min_value=3, max_value=20, value=8,
                      help="ビンゴとロールプレイカードは数が固定です")
    show_answers = st.checkbox("解答・解説を含める", value=False)

    st.divider()
    generate_btn = st.button("🚀 生成する", use_container_width=True, type="primary")

# ──────────────────────────────────────────────
# Helper
# ──────────────────────────────────────────────
def parse_words(text: str) -> list[str]:
    if not text.strip():
        return []
    words = []
    for line in text.replace(",", "\n").splitlines():
        w = line.strip()
        if w:
            words.append(w)
    return words

GENERATOR_MAP = {
    "穴埋め問題":       lambda w, g, c: fill_blank.run(level, w, g, c),
    "並べ替え問題":     lambda w, g, c: word_order.run(level, w, g, c),
    "英検形式問題":     lambda w, g, c: eiken.run(level, w, g, c),
    "ビンゴ":           lambda w, g, c: bingo.run(level, w, g),
    "会話カード":       lambda w, g, c: conversation.run(level, w, g, c),
    "ロールプレイカード": lambda w, g, c: roleplay.run(level, w, g, 4),
    "Spelling Bee":     lambda w, g, c: spelling_bee.run(level, w, g, c),
    "Kahoot クイズ":    lambda w, g, c: kahoot.run(level, w, g, c),
}

# ──────────────────────────────────────────────
# Preview renderers
# ──────────────────────────────────────────────
def render_fill_blank(data, show_ans):
    for i, q in enumerate(data["questions"], 1):
        with st.container():
            st.markdown(f"**{i}.** {q['sentence']}")
            if q.get("hint"):
                st.caption(f"ヒント: {q['hint']}")
            if show_ans:
                st.markdown(f'<div class="answer-box">✅ <b>{q["answer"]}</b>　{q.get("explanation","")}</div>', unsafe_allow_html=True)
            st.divider()

def render_word_order(data, show_ans):
    for i, q in enumerate(data["questions"], 1):
        chips = "  /  ".join(q["shuffled"])
        st.markdown(f"**{i}.** `{chips}`")
        st.markdown("→ ___________________________________________")
        if show_ans:
            st.markdown(f'<div class="answer-box">✅ <b>{q["answer"]}</b>　{q.get("explanation","")}</div>', unsafe_allow_html=True)
        st.divider()

def render_eiken(data, show_ans):
    for i, q in enumerate(data["questions"], 1):
        st.markdown(f"**{i}.** {q['sentence']}")
        cols = st.columns(4)
        for j, (k, v) in enumerate(q["choices"].items()):
            cols[j].markdown(f"({k}) {v}")
        if show_ans:
            st.markdown(f'<div class="answer-box">✅ <b>({q["answer"]})</b>　{q.get("explanation","")}</div>', unsafe_allow_html=True)
        st.divider()

def render_bingo(data, show_ans):
    header = ["B", "I", "N", "G", "O"]
    cols = st.columns(5)
    for j, h in enumerate(header):
        cols[j].markdown(f"<div style='text-align:center;font-weight:700;font-size:1.2rem;color:#4a90d9'>{h}</div>", unsafe_allow_html=True)
    for row in data["grid"]:
        cols = st.columns(5)
        for j, cell in enumerate(row):
            style = "background:#fffde7;" if cell == "⭐ FREE" else "background:#f8faff;"
            cols[j].markdown(
                f"<div style='text-align:center;padding:8px;border:1px solid #ccc;border-radius:6px;{style}'>{cell}</div>",
                unsafe_allow_html=True,
            )
    st.caption(f"ランダム生成済み — 再生成すると配置が変わります")

def render_conversation(data, show_ans):
    for i, card in enumerate(data["cards"], 1):
        with st.expander(f"Card {i}：{card.get('topic', '')}"):
            st.markdown(f"**A:** {card['question']}")
            if card.get("japanese_hint"):
                st.caption(card["japanese_hint"])
            st.markdown("**B:** ___________________________________________")
            if show_ans:
                st.markdown(f'<div class="answer-box">Sample: {card["sample_answer"]}</div>', unsafe_allow_html=True)
            if card.get("follow_up"):
                st.caption(f"Follow-up: {card['follow_up']}")

def render_roleplay(data, show_ans):
    for sc in data["scenarios"]:
        with st.expander(f"■ {sc['title']}"):
            st.markdown(sc.get("japanese_situation", sc["situation"]))
            st.markdown(f"**Student A:** {sc['role_a']}")
            st.markdown(f"**Student B:** {sc['role_b']}")
            if sc.get("useful_phrases"):
                st.markdown("**Useful phrases:** " + " / ".join(sc["useful_phrases"]))
            st.caption(f"Goal: {sc.get('goal','')}")

def render_spelling_bee(data, show_ans):
    cols = st.columns([1, 2, 2, 2, 4])
    headers = ["#", "Word", "Phonetic", "Japanese", "Sentence"]
    for col, h in zip(cols, headers):
        col.markdown(f"**{h}**")
    st.divider()
    for i, w in enumerate(data["words"], 1):
        cols = st.columns([1, 2, 2, 2, 4])
        cols[0].write(str(i))
        cols[1].write(w["word"])
        cols[2].write(w.get("phonetic", ""))
        cols[3].write(w.get("japanese", ""))
        cols[4].write(w.get("sentence", ""))

def render_kahoot(data, show_ans):
    labels = ["①", "②", "③", "④"]
    for i, q in enumerate(data["questions"], 1):
        st.markdown(f"**Q{i}:** {q['question']}")
        cols = st.columns(2)
        for j, opt in enumerate(q["options"]):
            cols[j % 2].markdown(f"{labels[j]} {opt}")
        st.caption(f"⏱ {q.get('time_seconds', 20)}秒")
        if show_ans:
            correct_label = labels[q["correct"]]
            st.markdown(f'<div class="answer-box">✅ <b>{correct_label}</b>　{q.get("explanation","")}</div>', unsafe_allow_html=True)
        st.divider()

RENDERER_MAP = {
    "穴埋め問題":       render_fill_blank,
    "並べ替え問題":     render_word_order,
    "英検形式問題":     render_eiken,
    "ビンゴ":           render_bingo,
    "会話カード":       render_conversation,
    "ロールプレイカード": render_roleplay,
    "Spelling Bee":     render_spelling_bee,
    "Kahoot クイズ":    render_kahoot,
}

# ──────────────────────────────────────────────
# Main area
# ──────────────────────────────────────────────
st.markdown('<p class="main-title">📝 AI ワークシート自動生成ツール</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">単語・文法を入力するだけで、印刷用教材を自動作成します。</p>', unsafe_allow_html=True)

if not generate_btn:
    st.info("👈 左のサイドバーで種類・レベル・単語を設定して「生成する」を押してください。")
    st.markdown("""
| 教材タイプ | 説明 |
|---|---|
| 穴埋め問題 | 空欄に正しい単語を入れる |
| 並べ替え問題 | バラバラの単語を正しい順に並べる |
| 英検形式問題 | 4択選択式（英検スタイル） |
| ビンゴ | 5×5 ビンゴカード |
| 会話カード | ペアワーク用会話練習カード |
| ロールプレイカード | 役割設定＋便利フレーズ付きシナリオ |
| Spelling Bee | 単語リスト（発音・意味・例文付き） |
| Kahoot クイズ | Kahoot 入力用クイズ問題 |
""")
    st.stop()

# ── Generate ──
words = parse_words(vocab_input)
with st.spinner(f"✨ {worksheet_type} を生成中..."):
    try:
        result = GENERATOR_MAP[worksheet_type](words, grammar, count)
    except Exception as e:
        st.error(f"生成エラー: {e}")
        st.stop()

st.success(f"✅ {worksheet_type} が生成されました！")

# ── Header info ──
tag_html = (
    f'<span class="tag">{worksheet_type}</span>'
    f'<span class="tag">{level}</span>'
    + (f'<span class="tag">{grammar}</span>' if grammar != "なし（自由）" else "")
    + (f'<span class="tag">{len(words)} 語</span>' if words else "")
)
st.markdown(tag_html, unsafe_allow_html=True)
st.markdown("")

# ── Preview ──
RENDERER_MAP[worksheet_type](result, show_answers)

# ── Download buttons ──
st.divider()
col1, col2, col3 = st.columns(3)

# JSON download
json_bytes = json.dumps(result, ensure_ascii=False, indent=2).encode("utf-8")
col1.download_button(
    "⬇️ JSON ダウンロード",
    data=json_bytes,
    file_name=f"worksheet_{worksheet_type}_{date.today()}.json",
    mime="application/json",
    use_container_width=True,
)

# PDF (student sheet)
with col2:
    try:
        builder = BUILDER_MAP[worksheet_type]
        blocks_student = builder(result, False)
        pdf_title = f"{worksheet_type}　{level}　{date.today()}"
        pdf_bytes = build_pdf(pdf_title, blocks_student)
        st.download_button(
            "📄 PDF（生徒用）",
            data=pdf_bytes,
            file_name=f"worksheet_{worksheet_type}_{date.today()}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    except Exception as e:
        st.warning(f"PDF生成エラー: {e}")

# PDF (answer sheet)
with col3:
    try:
        blocks_answer = builder(result, True)
        pdf_ans_title = f"{worksheet_type}　解答・解説　{date.today()}"
        pdf_ans_bytes = build_pdf(pdf_ans_title, blocks_answer)
        st.download_button(
            "📄 PDF（解答付き）",
            data=pdf_ans_bytes,
            file_name=f"answer_{worksheet_type}_{date.today()}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    except Exception as e:
        st.warning(f"解答PDF生成エラー: {e}")
