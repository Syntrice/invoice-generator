# Invoice Generator

A CLI tool for generating realistic random invoice PDFs. Designed for testing document extraction pipelines (e.g. Azure Document Intelligence).

## Setup

Requires Python 3.14+ and [Poetry](https://python-poetry.org/).

```bash
poetry install
```

## Usage

```bash
# Generate invoices using default config
poetry run invoice-generator generate

# Override count and output directory
poetry run invoice-generator generate --count 100 --output ./my-invoices

# Use a custom config file
poetry run invoice-generator generate --config path/to/config.toml
```

## Configuration

All generation parameters live in `data/config.toml`:

```toml
[generation]
invoice_count = 50
output_dir = "output"
products_dir = "products"          # relative to config file
price_min = 1.50
price_max = 15.00
quantity_min = 1.0
quantity_max = 20.0
units = ["kg", "case", "box", "pack", "tray", "bag", "can", "each", "litre"]
vat_rates = [0.20]
start_date = 2025-01-01
end_date = 2026-01-01
due_date_days_min = 14
due_date_days_max = 60
invoice_total_min = 25.00          # target total range (inc. VAT)
invoice_total_max = 250.00
currency_symbol = "£"

# Optional - omit to exclude from invoices
# payment_terms = ["Net 30", "Net 60", "Due on receipt"]

customers = [
    "Greenfield Caters Ltd",
]
```

Key behaviours:

- **Invoice totals** are uniformly distributed between `invoice_total_min` and `invoice_total_max` (inclusive of VAT). The number of line items per invoice is determined by the budget — items are added until the target total is reached.
- **Dates** are evenly spread across the date range with slight jitter. 12 invoices over 1 year = ~1 per month.
- **Invoice IDs** are scoped per supplier (each supplier has its own `INV-00001`, `INV-00002`, etc.).

## Adding Suppliers

Drop a CSV file in `data/products/` with columns `product_code` and `product_name`. The filename (minus `.csv`) becomes the supplier name on invoices.

```
data/products/Brakes Group.csv
```

```csv
product_code,product_name
BRK001,Atlantic Salmon Fillet 1kg
BRK002,Pork Sausages 2.27kg
BRK003,Jacket Potatoes (4)
```

No config changes needed — new suppliers are discovered automatically.

## Project Structure

```
src/invoice_generator/
    cli.py          # Click CLI entry point
    config.py       # TOML config + CSV product loading
    models.py       # Invoice and LineItem dataclasses
    generator.py    # Random invoice generation
    renderer.py     # PDF rendering (fpdf2)
data/
    config.toml     # Generation parameters
    products/       # One CSV per supplier
```
