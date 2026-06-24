import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

# Try to register a Unicode font that supports the ₹ glyph.
# Falls back to "INR" prefix if no suitable font file is present.
_RUPEE = "INR "
try:
    import os
    # Common paths where NotoSans / DejaVuSans may live
    _font_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    for _fp in _font_candidates:
        if os.path.exists(_fp):
            pdfmetrics.registerFont(TTFont("UniFont", _fp))
            _RUPEE = "₹"  # ₹
            break
except Exception:
    pass  # use "INR " prefix as fallback


def _fmt(amount: float) -> str:
    return f"{_RUPEE}{amount:,.0f}"


_TABLE_HEADER = [
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d3748")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 10),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f7fafc"), colors.white]),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 6),
]


def generate_tax_report_pdf(user, transactions, tax_data, audit_data, tds_data, health_data):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle(
        "ReportTitle", parent=styles["Title"],
        fontSize=20, textColor=colors.HexColor("#1a1a2e"), spaceAfter=6,
    )
    fy = tax_data.get("financial_year", "FY 2025-26")
    story.append(Paragraph("TaxFlow AI — Tax Summary Report", title_style))
    story.append(Paragraph(
        f"{fy} | {user.get('name', 'User')} | ITR Form: {user.get('itr_form', 'ITR-3')}",
        styles["Normal"],
    ))
    story.append(Spacer(1, 0.5 * cm))

    # ── 1. Income Summary ──────────────────────────────────────────────────────
    story.append(Paragraph("1. Income Summary", styles["Heading2"]))
    income_data = [
        ["Metric", "Amount"],
        ["Total Income", _fmt(tax_data.get("total_income", 0))],
        ["Total Business Expenses", _fmt(tax_data.get("total_expenses", 0))],
        ["80C Deductions (effective)", _fmt(tax_data.get("deduction_80c", 0))],
        ["80D Deductions (effective)", _fmt(tax_data.get("deduction_80d", 0))],
        ["TDS Already Deducted", _fmt(tds_data.get("total", 0))],
    ]
    t1 = Table(income_data, colWidths=[10 * cm, 6 * cm])
    t1.setStyle(TableStyle(_TABLE_HEADER))
    story.append(t1)
    story.append(Spacer(1, 0.5 * cm))

    # ── 2. Tax Optimization ────────────────────────────────────────────────────
    story.append(Paragraph("2. Tax Optimization — ITR-3 vs ITR-4", styles["Heading2"]))
    itr3 = tax_data.get("itr3", {})
    itr4 = tax_data.get("itr4", {})
    rec = tax_data.get("recommendation", "")
    savings = tax_data.get("savings", 0)
    tax_opt_data = [
        ["", "ITR-4 (Presumptive 50%)", "ITR-3 (Actual expenses)"],
        ["Taxable Income", _fmt(itr4.get("taxable_income", 0)), _fmt(itr3.get("taxable_income", 0))],
        ["Tax (incl. 4% cess)", _fmt(itr4.get("tax", 0)), _fmt(itr3.get("tax", 0))],
        ["Recommendation", "", f"{rec} — saves {_fmt(savings)}"],
    ]
    t2 = Table(tax_opt_data, colWidths=[5 * cm, 6 * cm, 5 * cm])
    t2.setStyle(TableStyle(_TABLE_HEADER))
    story.append(t2)
    story.append(Spacer(1, 0.5 * cm))

    # ── 3. Audit Risk ──────────────────────────────────────────────────────────
    story.append(Paragraph("3. Audit Risk Report", styles["Heading2"]))
    zone = audit_data.get("zone", "green").upper()
    score = audit_data.get("score", 0)
    zone_color = {"GREEN": "#276749", "ORANGE": "#c05621", "RED": "#c53030"}.get(zone, "#276749")
    story.append(Paragraph(
        f'Audit Risk Score: <font color="{zone_color}"><b>{score}/100 — {zone}</b></font>',
        styles["Normal"],
    ))
    story.append(Spacer(1, 0.3 * cm))
    flagged = audit_data.get("flagged_items", [])
    if flagged:
        story.append(Paragraph("Flagged items:", styles["Heading3"]))
        for item in flagged:
            story.append(Paragraph(f"• {item}", styles["Normal"]))
    story.append(Spacer(1, 0.5 * cm))

    # ── 4. Health Score ────────────────────────────────────────────────────────
    story.append(Paragraph("4. Financial Health Score", styles["Heading2"]))
    h_score = health_data.get("score", 0)
    h_zone = health_data.get("zone", "").upper()
    story.append(Paragraph(f"Score: {h_score}/100 — {h_zone}", styles["Normal"]))
    story.append(Paragraph(f"Tip: {health_data.get('tip', '')}", styles["Normal"]))
    story.append(Spacer(1, 0.5 * cm))

    # ── 5. Transaction Summary (first 20) ──────────────────────────────────────
    story.append(Paragraph("5. Transaction Summary (first 20)", styles["Heading2"]))
    txn_data = [["Date", "Narration", "Amount", "Category", "Deductible"]]
    for txn in transactions[:20]:
        amt = txn.get("amount", 0)
        txn_data.append([
            str(txn.get("date", "")),
            str(txn.get("narration", ""))[:40],
            _fmt(amt),
            str(txn.get("category", "")),
            "Yes" if txn.get("deductible") else "No",
        ])
    t3 = Table(txn_data, colWidths=[2.5 * cm, 6 * cm, 2.5 * cm, 3 * cm, 2 * cm])
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d3748")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f7fafc"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t3)

    doc.build(story)
    buffer.seek(0)
    return buffer
