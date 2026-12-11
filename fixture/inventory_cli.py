import argparse
import csv
from pathlib import Path

from inventory import format_rows


def main(argv=None):
    parser = argparse.ArgumentParser(description="List inventory")
    parser.add_argument("catalog", type=Path)
    args = parser.parse_args(argv)
    with args.catalog.open(newline="", encoding="utf-8") as catalog:
        items = [(row["sku"], int(row["quantity"])) for row in csv.DictReader(catalog)]
    for row in format_rows(items):
        print(row)


if __name__ == "__main__":
    main()
