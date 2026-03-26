from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import Align, TableBordersLayout, TableCellFillMode
from fpdf.fonts import FontFace

from invoice_generator.models import Invoice


def render_invoice(invoice: Invoice, output_dir: Path, currency_symbol: str = "£") -> Path:
    """Render an invoice to a PDF file and return the output path."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20)

    cs = currency_symbol

    # --- Header: vendor name ---
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, invoice.vendor_name, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # --- Invoice metadata ---
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 6, f"Invoice: {invoice.invoice_id}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Invoice date: {invoice.invoice_date.isoformat()}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Delivery date: {invoice.delivery_date.isoformat()}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Due date: {invoice.due_date.isoformat()}", new_x="LMARGIN", new_y="NEXT")
    if invoice.payment_terms:
        pdf.cell(0, 6, f"Payment terms: {invoice.payment_terms}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # --- Bill to ---
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Bill To:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 6, invoice.customer_name, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # --- Line items table ---
    pdf.set_font("Helvetica", size=9)

    with pdf.table(
        col_widths=(18, 55, 10, 10, 16, 10, 16),
        borders_layout=TableBordersLayout.ALL,
        cell_fill_mode=TableCellFillMode.ROWS,
        cell_fill_color=(240, 240, 240),
        headings_style=FontFace(emphasis="BOLD"),
        first_row_as_headings=True,
        text_align=Align.L,
        padding=2,
    ) as table:
        # Header row
        header = table.row()
        header.cell("Code")
        header.cell("Description")
        header.cell("Qty")
        header.cell("Unit")
        header.cell("Unit Price")
        header.cell("VAT")
        header.cell("Amount")

        # Data rows
        for item in invoice.items:
            row = table.row()
            row.cell(item.product_code)
            row.cell(item.description)
            row.cell(f"{item.quantity:g}", align=Align.R)
            row.cell(item.unit)
            row.cell(f"{cs}{item.unit_price:.2f}", align=Align.R)
            row.cell(f"{item.tax_rate:.0%}", align=Align.R)
            row.cell(f"{cs}{item.amount:.2f}", align=Align.R)

    pdf.ln(6)

    # --- Totals ---
    # Group VAT by rate for breakdown
    vat_by_rate: dict[float, float] = defaultdict(float)
    for item in invoice.items:
        vat_by_rate[item.tax_rate] += item.tax_amount

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, f"Subtotal (ex VAT): {cs}{invoice.subtotal:.2f}", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", size=10)
    for rate in sorted(vat_by_rate):
        amt = vat_by_rate[rate]
        pdf.cell(0, 6, f"VAT @ {rate:.0%}: {cs}{amt:.2f}", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, f"Total due: {cs}{invoice.invoice_total:.2f}", new_x="LMARGIN", new_y="NEXT")

    # --- Write PDF ---
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = output_dir / f"{invoice.vendor_name} {invoice.invoice_id}.pdf"
    pdf.output(str(pdf_path))
    return pdf_path
