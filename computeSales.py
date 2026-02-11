# pylint: disable=invalid-name
"""
Compute total sales from JSON catalogue and sales records.

This program reads a product price catalogue and sales records,
then calculates the total cost of all sales.
"""

import json
import sys
import time

OUTPUT_FILE = 'SalesResults.txt'


def load_json_file(filename):
    """Load and parse a JSON file."""
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            return json.load(file), None
    except FileNotFoundError:
        return None, f"Error: File '{filename}' not found."
    except json.JSONDecodeError as err:
        return None, f"Error: Invalid JSON in '{filename}': {err}"
    except IOError as err:
        return None, f"Error reading '{filename}': {err}"


def build_price_catalogue(products):
    """Build a dictionary mapping product titles to prices."""
    catalogue = {}
    for item in products:
        if 'title' in item and 'price' in item:
            catalogue[item['title']] = item['price']
    return catalogue


def compute_total_sales(sales, catalogue):
    """Compute total sales cost from sales records and price catalogue."""
    total = 0.0
    errors = []

    for sale in sales:
        product = sale.get('Product')
        quantity = sale.get('Quantity', 0)

        if product is None:
            errors.append("Warning: Sale record missing 'Product' field")
            continue

        if product not in catalogue:
            errors.append(f"Error: Product '{product}' not in catalogue")
            continue

        try:
            qty = float(quantity)
            price = float(catalogue[product])
            total += price * qty
        except (ValueError, TypeError) as err:
            errors.append(f"Error: Invalid data for '{product}': {err}")

    return total, errors


def format_output(total, elapsed):
    """Format the results for output."""
    lines = [
        "=" * 50,
        "SALES RESULTS",
        "=" * 50,
        f"Total Sales: ${total:,.2f}",
        "-" * 50,
        f"Elapsed Time: {elapsed:.6f} seconds",
        "=" * 50
    ]
    return lines


def main():
    """Main function to compute and display sales totals."""
    if len(sys.argv) != 3:
        print("Usage: python computeSales.py priceCatalogue.json "
              "salesRecord.json")
        return

    catalogue_file = sys.argv[1]
    sales_file = sys.argv[2]

    start_time = time.time()

    # Load price catalogue
    products, error = load_json_file(catalogue_file)
    if error:
        print(error)
        return

    # Load sales records
    sales, error = load_json_file(sales_file)
    if error:
        print(error)
        return

    # Build price lookup dictionary
    catalogue = build_price_catalogue(products)

    if not catalogue:
        print("Error: No valid products in catalogue.")
        return

    # Compute total sales
    total, errors = compute_total_sales(sales, catalogue)

    # Print any errors encountered
    for err in errors:
        print(err)

    elapsed = time.time() - start_time

    # Format and display results
    output = format_output(total, elapsed)

    for line in output:
        print(line)

    # Write to file
    try:
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as file:
            for line in output:
                file.write(line + '\n')
    except IOError as err:
        print(f"Error writing results file: {err}")


if __name__ == "__main__":
    main()
