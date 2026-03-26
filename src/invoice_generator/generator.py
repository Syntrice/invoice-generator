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

    # Random dates
    date_range = (gen.end_date - gen.start_date).days
    invoice_date = gen.start_date + datetime.timedelta(days=random.randint(0, date_range))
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


def generate_invoices(config: AppConfig) -> list[Invoice]:
    """Generate ``config.generation.invoice_count`` random invoices
    with invoice IDs scoped per supplier."""
    supplier_counters: dict[str, int] = defaultdict(int)
    supplier_names = list(config.suppliers.keys())
    invoices: list[Invoice] = []

    for _ in range(config.generation.invoice_count):
        supplier_name = random.choice(supplier_names)
        supplier_counters[supplier_name] += 1

        invoices.append(
            _generate_invoice(config, supplier_name, supplier_counters[supplier_name])
        )

    return invoices
