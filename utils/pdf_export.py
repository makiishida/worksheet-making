import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

# 日本語フォント登録（macOS標準フォント）
_FONT_REGISTERED = False

def _register_fonts():
    global _FONT_REGISTERED
    if _FONT_REGISTERED:
        return
    font_paths = [
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode MS.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont("JpFont", path))
                _FONT_REGISTERED = True
                return
            except Exception:
                continue
    # フォールバック: Helvetica (日本語非対応だが動作は保証)
    _FONT_REGISTERED = True

def _get_font():
    _register_fonts()
    return "JpFont" if _FONT_REGISTERED and "JpFont" in pdfmetrics.getRegisteredFontNames() else "Helvetica"

def build_pdf(title: str, content_blocks: list[dict]) -> bytes:
    """
    content_blocks: list of dicts with keys:
        {"type": "heading", "text": "..."}
        {"type": "body", "text": "..."}
        {"type": "table", "data": [[...], ...], "col_widths": [...]}
        {"type": "spacer", "height": 10}
        {"type": "divider"}
        {"type": "page_break"}
    """
    buffer = io.BytesIO()
    font = _get_font()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15*mm,
        leftMargin=15*mm,
        topMargin=15*mm,
        bottomMargin=15*mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title", fontName=font, fontSize=18, leading=24,
        spaceAfter=6, textColor=colors.HexColor("#1a1a2e"), alignment=1
    )
    heading_style = ParagraphStyle(
        "Heading", fontName=font, fontSize=13, leading=18,
        spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#16213e"),
        borderPad=4,
    )
    body_style = ParagraphStyle(
        "Body", fontName=font, fontSize=10, leading=16,
        spaceAfter=3, textColor=colors.HexColor("#333333")
    )
    small_style = ParagraphStyle(
        "Small", fontName=font, fontSize=8, leading=12,
        textColor=colors.HexColor("#666666")
    )

    story = [
        Paragraph(title, title_style),
        HRFlowable(width="100%", thickness=2, color=colors.HexColor("#4a90d9")),
        Spacer(1, 6*mm),
    ]

    for block in content_blocks:
        btype = block.get("type", "body")
        if btype == "heading":
            story.append(Paragraph(block["text"], heading_style))
        elif btype == "body":
            story.append(Paragraph(block["text"], body_style))
        elif btype == "small":
            story.append(Paragraph(block["text"], small_style))
        elif btype == "spacer":
            story.append(Spacer(1, block.get("height", 8)*mm))
        elif btype == "divider":
            story.append(Spacer(1, 3*mm))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc")))
            story.append(Spacer(1, 3*mm))
        elif btype == "page_break":
            story.append(PageBreak())
        elif btype == "table":
            data = block["data"]
            col_widths = block.get("col_widths")
            tbl = Table(data, colWidths=col_widths)
            tbl_style = TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), font),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4a90d9")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4ff")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ])
            tbl.setStyle(tbl_style)
            story.append(tbl)
            story.append(Spacer(1, 4*mm))

    doc.build(story)
    return buffer.getvalue()
