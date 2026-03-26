from __future__ import annotations

import datetime
from dataclasses import dataclass


@dataclass
class LineItem:
    product_code: str
    description: str
    quantity: float
    unit: str
    unit_price: float
    tax_rate: float

    @property
    def amount(self) -> float:
        return round(self.quantity * self.unit_price, 2)

    @property
    def tax_amount(self) -> float:
        return round(self.amount * self.tax_rate, 2)


@dataclass
class Invoice:
    invoice_id: str
    vendor_name: str
    customer_name: str
    invoice_date: datetime.date
    delivery_date: datetime.date
    due_date: datetime.date
    payment_terms: str | None
    items: list[LineItem]

    @property
    def subtotal(self) -> float:
        return round(sum(item.amount for item in self.items), 2)

    @property
    def total_tax(self) -> float:
        return round(sum(item.tax_amount for item in self.items), 2)

    @property
    def invoice_total(self) -> float:
        return round(self.subtotal + self.total_tax, 2)
