from __future__ import annotations

from pathlib import Path

import click

from invoice_generator.config import load_config
from invoice_generator.generator import generate_invoices
from invoice_generator.renderer import render_invoice


@click.group()
def cli() -> None:
    """Invoice generator CLI."""


@cli.command()
@click.option(
    "--config",
    "config_path",
    type=click.Path(exists=True, path_type=Path),
    default="data/config.toml",
    help="Path to the TOML config file.",
)
@click.option(
    "--count",
    type=int,
    default=None,
    help="Override the number of invoices to generate.",
)
@click.option(
    "--output",
    "output_dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Override the output directory.",
)
def generate(config_path: Path, count: int | None, output_dir: Path | None) -> None:
    """Generate random invoice PDFs."""
    config = load_config(config_path)

    if count is not None:
        config.generation.invoice_count = count
    if output_dir is not None:
        config.generation.output_dir = str(output_dir)

    invoices = generate_invoices(config)

    out = Path(config.generation.output_dir)
    for invoice in invoices:
        pdf_path = render_invoice(invoice, out, config.generation.currency_symbol)
        click.echo(f"Created {pdf_path}")

    click.echo(f"Done — generated {len(invoices)} invoices in {out}/")
