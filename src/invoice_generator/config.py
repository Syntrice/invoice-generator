from __future__ import annotations

import csv
import datetime
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Product:
    code: str
    name: str


@dataclass
class GenerationConfig:
    invoice_count: int
    output_dir: str
    products_dir: str
    price_min: float
    price_max: float
    quantity_min: float
    quantity_max: float
    units: list[str]
    vat_rates: list[float]
    start_date: datetime.date
    end_date: datetime.date
    payment_terms: list[str] | None
    due_date_days_min: int
    due_date_days_max: int
    invoice_total_min: float
    invoice_total_max: float
    currency_symbol: str


@dataclass
class AppConfig:
    generation: GenerationConfig
    suppliers: dict[str, list[Product]]
    customers: list[str]


def _load_products(products_dir: Path) -> dict[str, list[Product]]:
    """Scan a directory of .csv files. Each file is a supplier whose name
    is the filename stem. Expected columns: ``product_code,product_name``."""
    suppliers: dict[str, list[Product]] = {}
    if not products_dir.is_dir():
        raise FileNotFoundError(f"Products directory not found: {products_dir}")

    for path in sorted(products_dir.glob("*.csv")):
        supplier_name = path.stem
        products: list[Product] = []
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                code = row.get("product_code", "").strip()
                name = row.get("product_name", "").strip()
                if code and name:
                    products.append(Product(code=code, name=name))
        if products:
            suppliers[supplier_name] = products

    if not suppliers:
        raise ValueError(f"No supplier product files found in {products_dir}")

    return suppliers


def load_config(config_path: Path) -> AppConfig:
    """Load the TOML config and product directory into an ``AppConfig``."""
    with open(config_path, "rb") as f:
        raw = tomllib.load(f)

    gen = raw.get("generation", {})
    config_dir = config_path.parent

    generation = GenerationConfig(
        invoice_count=gen["invoice_count"],
        output_dir=gen.get("output_dir", "output"),
        products_dir=gen.get("products_dir", "data/products"),
        price_min=gen.get("price_min", 1.50),
        price_max=gen.get("price_max", 25.00),
        quantity_min=gen.get("quantity_min", 1.0),
        quantity_max=gen.get("quantity_max", 50.0),
        units=gen.get("units", ["each"]),
        vat_rates=gen.get("vat_rates", [0.0, 0.20]),
        start_date=gen["start_date"],
        end_date=gen["end_date"],
        payment_terms=gen.get("payment_terms"),
        due_date_days_min=gen.get("due_date_days_min", 14),
        due_date_days_max=gen.get("due_date_days_max", 60),
        invoice_total_min=gen.get("invoice_total_min", 25.0),
        invoice_total_max=gen.get("invoice_total_max", 250.0),
        currency_symbol=gen.get("currency_symbol", "£"),
    )

    # Resolve products_dir relative to the config file's directory
    products_dir = Path(generation.products_dir)
    if not products_dir.is_absolute():
        products_dir = config_dir / products_dir

    suppliers = _load_products(products_dir)
    customers = gen.get("customers", [])

    if not customers:
        raise ValueError("No customers defined in config")

    return AppConfig(
        generation=generation,
        suppliers=suppliers,
        customers=customers,
    )
