"""Two-page PDF report builder using ReportLab."""
from datetime import datetime
from io import BytesIO
from typing import Any, Dict

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepInFrame,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# Editorial research-note palette (navy + graphite + accents)
NAVY = colors.HexColor("#0B2545")
GRAPHITE = colors.HexColor("#2B2D42")
MUTED = colors.HexColor("#5C6B7A")
HAIR = colors.HexColor("#D6DBE0")
CANVAS = colors.HexColor("#FAFAF7")
EMERALD = colors.HexColor("#0F766E")
AMBER = colors.HexColor("#B45309")
CRIMSON = colors.HexColor("#B91C1C")


def _sentiment_color(label: str):
    l = (label or "").strip().lower()
    if l == "positive":
        return EMERALD
    if l == "negative":
        return CRIMSON
    return AMBER


def _styles():
    s = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title", parent=s["Title"], fontName="Times-Bold",
            fontSize=20, leading=24, textColor=NAVY, alignment=TA_LEFT, spaceAfter=2,
        ),
        "sub": ParagraphStyle(
            "sub", parent=s["Normal"], fontName="Helvetica",
            fontSize=8.5, leading=11, textColor=MUTED, alignment=TA_LEFT,
        ),
        "h2": ParagraphStyle(
            "h2", parent=s["Heading2"], fontName="Times-Bold",
            fontSize=11, leading=13, textColor=NAVY, spaceBefore=6, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body", parent=s["Normal"], fontName="Helvetica",
            fontSize=8.8, leading=11.5, textColor=GRAPHITE, alignment=TA_LEFT,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=s["Normal"], fontName="Helvetica",
            fontSize=8.8, leading=11.5, textColor=GRAPHITE,
            leftIndent=10, bulletIndent=0, spaceAfter=1,
        ),
        "metric_label": ParagraphStyle(
            "ml", parent=s["Normal"], fontName="Helvetica-Bold",
            fontSize=7.5, leading=9, textColor=MUTED,
        ),
        "metric_val": ParagraphStyle(
            "mv", parent=s["Normal"], fontName="Times-Bold",
            fontSize=9.5, leading=11, textColor=NAVY,
        ),
        "footer": ParagraphStyle(
            "footer", parent=s["Normal"], fontName="Helvetica-Oblique",
            fontSize=7, leading=9, textColor=MUTED, alignment=TA_LEFT,
        ),
    }


def _bullets(items, style):
    return [Paragraph(f"•&nbsp;&nbsp;{item}", style) for item in items if item]


def _header_flowables(report: Dict[str, Any], meta: Dict[str, str], st):
    sentiment = (report.get("management_sentiment") or {}).get("label", "Neutral")
    sent_color = _sentiment_color(sentiment)

    title_txt = meta.get("company") or "Earnings Call Insights"
    ticker = meta.get("ticker") or ""
    quarter = meta.get("quarter") or ""
    subline = " · ".join([x for x in [ticker, quarter, datetime.now().strftime("%b %d, %Y")] if x])

    sentiment_cell = Table(
        [[Paragraph(f"<font color='white'><b>{sentiment.upper()}</b></font>", st["metric_label"])]],
        colWidths=[38 * mm], rowHeights=[10 * mm],
    )
    sentiment_cell.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), sent_color),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (-1, -1), 0, sent_color),
    ]))

    header_tbl = Table(
        [[
            [Paragraph(title_txt, st["title"]), Paragraph(subline, st["sub"])],
            sentiment_cell,
        ]],
        colWidths=[125 * mm, 45 * mm],
    )
    header_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.6, NAVY),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return header_tbl


def _metric_grid(fin: Dict[str, str], st):
    labels = [
        ("REVENUE", fin.get("revenue", "Not disclosed")),
        ("PROFIT", fin.get("profit", "Not disclosed")),
        ("MARGINS", fin.get("margins", "Not disclosed")),
        ("GROWTH", fin.get("growth", "Not disclosed")),
        ("GUIDANCE", fin.get("guidance", "Not disclosed")),
    ]
    cells = []
    row = []
    for lbl, val in labels:
        cell = [Paragraph(lbl, st["metric_label"]), Spacer(1, 2), Paragraph(val or "Not disclosed", st["metric_val"])]
        row.append(cell)
    cells.append(row)
    tbl = Table(cells, colWidths=[34 * mm] * 5, rowHeights=[16 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CANVAS),
        ("BOX", (0, 0), (-1, -1), 0.4, HAIR),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, HAIR),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return tbl


def build_pdf(report: Dict[str, Any], meta: Dict[str, str]) -> bytes:
    """Render the report into a 2-page A4 PDF and return bytes."""
    buf = BytesIO()
    st = _styles()

    doc = BaseDocTemplate(
        buf, pagesize=A4,
        leftMargin=15 * mm, rightMargin=15 * mm,
        topMargin=13 * mm, bottomMargin=13 * mm,
        title="Earnings Call Insights",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="F", showBoundary=0)
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame])])

    fin = report.get("financial_performance") or {}
    sentiment_obj = report.get("management_sentiment") or {}

    story = []

    # ---------- PAGE 1 ----------
    story.append(_header_flowables(report, meta, st))
    story.append(Spacer(1, 5))

    story.append(Paragraph("EXECUTIVE SUMMARY", st["h2"]))
    story.append(Paragraph(report.get("executive_summary", "Not available."), st["body"]))

    story.append(Paragraph("KEY HIGHLIGHTS", st["h2"]))
    story.extend(_bullets(report.get("key_highlights", []), st["bullet"]))

    story.append(Paragraph("FINANCIAL PERFORMANCE", st["h2"]))
    story.append(_metric_grid(fin, st))
    if fin.get("notes"):
        story.append(Spacer(1, 3))
        story.append(Paragraph(fin["notes"], st["body"]))

    story.append(Paragraph("MANAGEMENT SENTIMENT", st["h2"]))
    story.append(Paragraph(
        f"<b><font color='{_sentiment_color(sentiment_obj.get('label','Neutral')).hexval()}'>"
        f"{sentiment_obj.get('label','Neutral')}</font></b> — {sentiment_obj.get('rationale','')}",
        st["body"],
    ))

    # Wrap page 1 content so it stays on page 1
    page1 = KeepInFrame(doc.width, doc.height - 6 * mm, story, mode="shrink")

    # ---------- PAGE 2 ----------
    from reportlab.platypus import PageBreak
    page2 = []

    page2.append(Paragraph("BUSINESS EXPANSION & STRATEGY", st["h2"]))
    page2.extend(_bullets(report.get("business_expansion", []), st["bullet"]))

    page2.append(Paragraph("RISKS & CONCERNS", st["h2"]))
    page2.extend(_bullets(report.get("risks_and_concerns", []), st["bullet"]))

    page2.append(Paragraph("INVESTORS SHOULD NOT MISS", st["h2"]))
    page2.extend(_bullets(report.get("must_not_miss", []), st["bullet"]))

    page2.append(Paragraph("KEY TAKEAWAYS", st["h2"]))
    page2.extend(_bullets(report.get("key_takeaways", []), st["bullet"]))

    page2.append(Spacer(1, 6))
    page2.append(Paragraph(
        "Generated by Earnings Call Insights · This report is auto-generated for informational purposes only "
        "and does not constitute investment advice.",
        st["footer"],
    ))

    page2_wrapped = KeepInFrame(doc.width, doc.height - 6 * mm, page2, mode="shrink")

    doc.build([page1, PageBreak(), page2_wrapped])
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes
