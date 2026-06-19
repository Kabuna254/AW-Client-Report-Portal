"""SACS (cashflow) and TCC (net worth) PDF report generators."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

REPORTS_DIR = Path(__file__).parent / "reports"
REPORTS_DIR.mkdir(exist_ok=True)


def _money(value: float) -> str:
    return f"${value:,.0f}"


def _draw_bubble(c, x, y, w, h, label, amount, fill):
    c.setFillColor(fill)
    c.setStrokeColor(colors.HexColor("#1e293b"))
    c.setLineWidth(1.5)
    c.ellipse(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(x, y + 8, label)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(x, y - 12, _money(amount))


def _draw_arrow(c, x1, y1, x2, y2):
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.setLineWidth(2)
    c.line(x1, y1, x2, y2)
    c.line(x2, y2, x2 - 6, y2 + 4)
    c.line(x2, y2, x2 - 6, y2 - 4)


def generate_sacs_pdf(client_name: str, calc: dict) -> str:
    """Cashflow diagram: Inflow → Outflow → Private Reserve."""
    filename = REPORTS_DIR / f"{client_name.replace(' ', '_')}_SACS.pdf"
    c = canvas.Canvas(str(filename), pagesize=letter)
    width, height = letter

    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(0, 0, width, height, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(width / 2, height - 50, "SACS — Cashflow Summary")
    c.setFont("Helvetica", 12)
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.drawCentredString(width / 2, height - 72, client_name)

    inflow = calc["inflow"]
    outflow = calc["outflow"]
    excess = calc["excess"]

    y = height / 2 + 20
    _draw_bubble(c, 130, y, 150, 80, "Inflow", inflow, colors.HexColor("#059669"))
    _draw_bubble(c, width / 2, y, 150, 80, "Outflow", outflow, colors.HexColor("#dc2626"))
    _draw_bubble(c, width - 130, y, 170, 80, "Private Reserve", excess, colors.HexColor("#4f46e5"))

    _draw_arrow(c, 205, y, width / 2 - 75, y)
    _draw_arrow(c, width / 2 + 75, y, width - 215, y)

    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setFont("Helvetica", 11)
    c.drawCentredString(width / 2, 120, f"Inflow − Outflow = Excess to Private Reserve  ({_money(excess)})")

    c.showPage()
    c.save()
    return filename.name


def generate_tcc_pdf(client_name: str, calc: dict) -> str:
    """Net worth circle chart: retirement, non-retirement, trust, liabilities."""
    filename = REPORTS_DIR / f"{client_name.replace(' ', '_')}_TCC.pdf"
    c = canvas.Canvas(str(filename), pagesize=letter)
    width, height = letter

    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(0, 0, width, height, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(width / 2, height - 50, "TCC — Net Worth Summary")
    c.setFont("Helvetica", 12)
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.drawCentredString(width / 2, height - 72, client_name)

    cx, cy = width / 2, height / 2 - 10
    outer_r = 130

    retirement = calc["retirement_total"]
    non_retirement = calc["non_retirement_total"]
    trust = calc["trust_total"]
    liabilities = calc["liabilities_total"]
    net_worth = calc["net_worth"]

    c.setStrokeColor(colors.HexColor("#334155"))
    c.setLineWidth(2)
    c.setFillColor(colors.HexColor("#1e3a5f"))
    c.circle(cx, cy, outer_r, fill=1, stroke=1)

    c.setFillColor(colors.HexColor("#2563eb"))
    c.circle(cx, cy + 35, 55, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(cx, cy + 48, "Retirement")
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(cx, cy + 30, _money(retirement))

    c.setFillColor(colors.HexColor("#0891b2"))
    c.circle(cx, cy - 35, 55, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(cx, cy - 22, "Non-Retirement")
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(cx, cy - 40, _money(non_retirement))

    c.setFillColor(colors.HexColor("#7c3aed"))
    c.circle(cx, cy, 38, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(cx, cy + 8, "Trust")
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(cx, cy - 10, _money(trust))

    c.setFillColor(colors.HexColor("#475569"))
    c.roundRect(60, 100, 180, 70, 8, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(75, 145, "Liabilities")
    c.setFont("Helvetica-Bold", 14)
    c.drawString(75, 120, _money(liabilities))

    c.setFillColor(colors.HexColor("#065f46"))
    c.roundRect(width - 240, 100, 180, 70, 8, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(width - 225, 145, "Net Worth")
    c.setFont("Helvetica-Bold", 14)
    c.drawString(width - 225, 120, _money(net_worth))

    if calc.get("spouse1_retirement") or calc.get("spouse2_retirement"):
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.setFont("Helvetica", 9)
        c.drawCentredString(
            width / 2,
            55,
            f"Retirement by spouse: {_money(calc.get('spouse1_retirement', 0))} / "
            f"{_money(calc.get('spouse2_retirement', 0))}",
        )

    c.showPage()
    c.save()
    return filename.name
