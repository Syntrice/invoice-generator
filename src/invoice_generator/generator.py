from __future__ import annotations

import datetime
import random
from collections import defaultdict

from invoice_generator.config import AppConfig
from invoice_generator.models import Invoice, LineItem


def _generate_invoice(
    config: AppConfig,
    supplier_name: str,
    invoice_number: int,
    invoice_date: datetime.date,
) -> Invoice:
    """Generate a single random invoice for a specific supplier."""
    gen = config.generation
    catalog = config.suppliers[supplier_name]

    # Pick a target invoice total (inc-VAT) uniformly in the configured range
    target_total = random.uniform(gen.invoice_total_min, gen.invoice_total_max)
    remaining = target_total

    # Add items until budget is consumed
    items: list[LineItem] = []
    while remaining > 0:
        product = random.choice(catalog)
        unit_price = round(random.uniform(gen.price_min, gen.price_max), 2)
        vat_rate = random.choice(gen.vat_rates)
        unit = random.choice(gen.units)

        cost_per_qty = unit_price * (1 + vat_rate)

        # Can't fit even the minimum quantity — done
        max_affordable_qty = remaining / cost_per_qty
        if max_affordable_qty < gen.quantity_min:
            break

        qty_hi = min(gen.quantity_max, max_affordable_qty)
        qty = round(random.uniform(gen.quantity_min, qty_hi), 1)

        items.append(
            LineItem(
                product_code=product.code,
                description=product.name,
                quantity=qty,
                unit=unit,
                unit_price=unit_price,
                tax_rate=vat_rate,
            )
        )
        remaining -= qty * cost_per_qty

        if remaining <= 0:
            break

    # Derive delivery and due dates from the invoice date
    delivery_date = invoice_date - datetime.timedelta(days=random.randint(0, 3))
    due_date_offset = random.randint(gen.due_date_days_min, gen.due_date_days_max)
    due_date = invoice_date + datetime.timedelta(days=due_date_offset)

    return Invoice(
        invoice_id=f"INV-{invoice_number:05d}",
        vendor_name=supplier_name,
        customer_name=random.choice(config.customers),
        invoice_date=invoice_date,
        delivery_date=delivery_date,
        due_date=due_date,
        payment_terms=random.choice(gen.payment_terms) if gen.payment_terms else None,
        items=items,
    )


def _generate_invoice_dates(config: AppConfig) -> list[datetime.date]:
    """Generate evenly spaced invoice dates across the configured range,
    with a small random jitter so they aren't perfectly uniform."""
    gen = config.generation
    count = gen.invoice_count
    total_days = (gen.end_date - gen.start_date).days

    if count <= 1:
        return [gen.start_date]

    spacing = total_days / count
    # Jitter up to half the spacing in either direction
    max_jitter = max(1, int(spacing // 2))

    dates: list[datetime.date] = []
    for i in range(count):
        base_day = int(i * spacing)
        jitter = random.randint(-max_jitter, max_jitter)
        day = max(0, min(total_days, base_day + jitter))
        dates.append(gen.start_date + datetime.timedelta(days=day))

    dates.sort()
    return dates


def generate_invoices(config: AppConfig) -> list[Invoice]:
    """Generate ``config.generation.invoice_count`` random invoices
    with invoice IDs scoped per supplier and evenly distributed dates."""
    supplier_counters: dict[str, int] = defaultdict(int)
    supplier_names = list(config.suppliers.keys())
    dates = _generate_invoice_dates(config)
    invoices: list[Invoice] = []

    for invoice_date in dates:
        supplier_name = random.choice(supplier_names)
        supplier_counters[supplier_name] += 1

        invoices.append(
            _generate_invoice(
                config, supplier_name, supplier_counters[supplier_name], invoice_date
            )
        )

    return invoices
