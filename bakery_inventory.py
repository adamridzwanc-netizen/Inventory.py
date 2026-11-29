
import csv
import math
import os
import tempfile
from datetime import date, datetime
from pathlib import Path

from tabulate import tabulate

import reports


# ==========================================
# BAKERY INVENTORY SYSTEM
# ==========================================

# CSV file locations (always next to this file, so no absolute paths)
PRODUCT_FILE = str(Path(__file__).resolve().parent / "products.csv")
SALES_FILE = str(Path(__file__).resolve().parent / "sales.csv")

# Column names (tuples, because they never change)
PRODUCT_COLUMNS = ("product_id", "name", "category", "unit_price", "quantity")
SALES_COLUMNS = ("sale_id", "product_id", "quantity", "total_amount",
                 "sale_date")


# ==========================================
# STEP 1: VALIDATION RULES
# ==========================================

def parse_price(value):
    """Convert a value to a positive number, or raise ValueError."""

    try:
        price = float(value)
    except (TypeError, ValueError):
        raise ValueError("Price must be a number.") from None

    if not math.isfinite(price) or price <= 0:
        raise ValueError("Price must be greater than zero.")

    return price


def parse_quantity(value):
    """Convert a value to a whole number that is not negative."""

    try:
        quantity = int(value)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a whole number.") from None

    if quantity < 0:
        raise ValueError("Quantity cannot be negative.")

    return quantity


def validate_product(product_id, name, category, unit_price, quantity):
    """Clean and check one product. Returns a product dictionary.

    Raises ValueError with a readable message if anything is invalid.
    """

    product_id = str(product_id or "").strip()
    name = str(name or "").strip()
    category = str(category or "").strip()

    if not product_id:
        raise ValueError("Product ID cannot be empty.")

    if not name or not category:
        raise ValueError("Product name and category cannot be empty.")

    return {
        "product_id": product_id,
        "name": name,
        "category": category,
        "unit_price": parse_price(unit_price),
        "quantity": parse_quantity(quantity),
    }


def validate_sale(sale_id, product_id, quantity, total_amount, sale_date):
    """Clean and check one sale record. Returns a sale dictionary."""

    sale_id = str(sale_id or "").strip()
    product_id = str(product_id or "").strip()
    sale_date = str(sale_date or "").strip()

    if not sale_id:
        raise ValueError("Sale ID cannot be empty.")

    if not product_id:
        raise ValueError("Product ID cannot be empty.")

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a whole number.") from None

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    try:
        total_amount = float(total_amount)
    except (TypeError, ValueError):
        raise ValueError("Total amount must be a number.") from None

    if not math.isfinite(total_amount) or total_amount < 0:
        raise ValueError("Total amount cannot be negative.")

    try:
        parsed_date = datetime.strptime(sale_date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Sale date must use the format YYYY-MM-DD.") from None

    return {
        "sale_id": sale_id,
        "product_id": product_id,
        "quantity": quantity,
        "total_amount": total_amount,
        "sale_date": parsed_date.date().isoformat(),
    }


# ==========================================
# STEP 2: LOAD AND SAVE FILES
# ==========================================

def load_products(path=None):
    """Read products.csv. Returns a list of products, or None on error."""

    path = path or PRODUCT_FILE
    products = []
    seen_ids = set()

    try:
        with open(path, "r", newline="", encoding="utf-8") as file:

            reader = csv.DictReader(file)

            if reader.fieldnames is None:
                raise ValueError("The file is empty.")

            if not set(PRODUCT_COLUMNS).issubset(reader.fieldnames):
                raise ValueError("CSV file has missing or incorrect columns.")

            # Row 1 is the header, so product data starts on row 2
            for row_number, row in enumerate(reader, start=2):

                try:
                    product = validate_product(
                        row["product_id"],
                        row["name"],
                        row["category"],
                        row["unit_price"],
                        row["quantity"],
                    )

                    # Product IDs are compared without caring about case
                    if product["product_id"].lower() in seen_ids:
                        raise ValueError("Duplicate product ID.")

                except ValueError as error:
                    raise ValueError(
                        f"Invalid data on CSV row {row_number}: {error}"
                    ) from error

                seen_ids.add(product["product_id"].lower())
                products.append(product)

        return products

    except FileNotFoundError:
        print(f"Error: {Path(path).name} file was not found.")

    except PermissionError:
        print(f"Error: Permission denied when accessing {Path(path).name}.")

    except (csv.Error, UnicodeError, ValueError) as error:
        print(f"Error loading products: {error}")

    return None


def load_sales(path=None):
    """Read sales.csv. Returns a list of sales, or None on error.

    A missing or completely empty sales file is not an error: it simply
    means that no sales have been recorded yet.
    """

    path = path or SALES_FILE
    sales = []
    seen_ids = set()

    try:
        with open(path, "r", newline="", encoding="utf-8") as file:

            reader = csv.DictReader(file)

            if reader.fieldnames is None:
                return sales

            if not set(SALES_COLUMNS).issubset(reader.fieldnames):
                raise ValueError("CSV file has missing or incorrect columns.")

            for row_number, row in enumerate(reader, start=2):

                try:
                    sale = validate_sale(
                        row["sale_id"],
                        row["product_id"],
                        row["quantity"],
                        row["total_amount"],
                        row["sale_date"],
                    )

                    if sale["sale_id"].upper() in seen_ids:
                        raise ValueError("Duplicate sale ID.")

                except ValueError as error:
                    raise ValueError(
                        f"Invalid data on sales CSV row {row_number}: {error}"
                    ) from error

                seen_ids.add(sale["sale_id"].upper())
                sales.append(sale)

        return sales

    except FileNotFoundError:
        print(f"Note: {Path(path).name} was not found. "
              "Starting with no sales; it will be created with the first sale.")
        return sales

    except PermissionError:
        print(f"Error: Permission denied when accessing {Path(path).name}.")

    except (csv.Error, UnicodeError, ValueError) as error:
        print(f"Error loading sales: {error}")

    return None


def save_products(products, path=None):
    """Write all products to products.csv. Returns True if it worked.

    The data is written to a temporary file first and only then swapped in,
    so a crash half-way through can never destroy the existing file.
    """

    path = path or PRODUCT_FILE
    temp_path = None

    try:
        folder = os.path.dirname(os.path.abspath(path))

        with tempfile.NamedTemporaryFile(
            "w", newline="", encoding="utf-8",
            dir=folder, suffix=".tmp", delete=False
        ) as temp_file:

            temp_path = temp_file.name

            writer = csv.DictWriter(temp_file, fieldnames=PRODUCT_COLUMNS)
            writer.writeheader()
            writer.writerows(products)

        os.replace(temp_path, path)

        print("\nProducts saved successfully!")
        return True

    except OSError as error:
        print("Error saving products:", error)

        # Remove the unfinished temporary file, if there is one
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

        return False


def append_sale(sale, path=None):
    """Add one sale to the end of sales.csv. Returns True if it worked."""

    path = path or SALES_FILE

    try:
        file_is_new = not os.path.exists(path) or os.path.getsize(path) == 0

        # If the file does not end with a new line, the new row would be
        # glued onto the last line, so check for that first
        needs_line_break = False

        if not file_is_new:
            with open(path, "rb") as existing_file:
                existing_file.seek(-1, os.SEEK_END)
                needs_line_break = existing_file.read(1) not in (b"\n", b"\r")

        with open(path, "a", newline="", encoding="utf-8") as file:

            if needs_line_break:
                file.write("\r\n")

            writer = csv.DictWriter(file, fieldnames=SALES_COLUMNS)

            if file_is_new:
                writer.writeheader()

            # Money is written with 2 decimals, like 9.00, to match the
            # other rows in the file
            row = dict(sale)
            row["total_amount"] = f"{sale['total_amount']:.2f}"

            writer.writerow(row)

        return True

    except OSError as error:
        print("Error saving sale:", error)
        return False


# ==========================================
# STEP 3: DISPLAY PRODUCTS
# ==========================================

def print_product_table(products):
    """Print a list of products as a formatted table using tabulate."""

    headers = ["ID", "PRODUCT", "CATEGORY", "PRICE", "STOCK"]

    # Build one row (list) for each product dictionary
    rows = [
        [
            product["product_id"],
            product["name"],
            product["category"],
            f"RM {product['unit_price']:.2f}",
            product["quantity"],
        ]
        for product in products
    ]

    print(
        tabulate(
            rows,
            headers=headers,
            tablefmt="grid",
            colalign=("left", "left", "left", "right", "right"),
        )
    )


def display_products(products):

    if not products:
        print("\nNo bakery products available.")
        return

    print("\n" + "=" * 60)
    print("BAKERY INVENTORY SYSTEM".center(60))
    print("=" * 60)

    print("\nPRODUCT INVENTORY\n")

    print_product_table(products)

    print(f"\nTotal Products: {len(products)}")


# ==========================================
# STEP 4: INVENTORY AND SALE LOGIC
# (no input() or print(), so they can be tested)
# ==========================================

def find_product(products, product_id):
    """Return the product with this ID (any letter case), or None."""

    product_id = str(product_id).strip().lower()

    for product in products:
        if product["product_id"].lower() == product_id:
            return product

    return None


def search_products(products, keyword):
    """Return products whose name or category contains the keyword."""

    keyword = keyword.strip().lower()

    return [
        product for product in products
        if keyword in product["name"].lower()
        or keyword in product["category"].lower()
    ]


def next_sale_id(sales):
    """Create the next unique sale ID, such as S001, S002, S003."""

    highest = 0

    for sale in sales:
        sale_id = sale["sale_id"].upper()

        if sale_id.startswith("S") and sale_id[1:].isdigit():
            highest = max(highest, int(sale_id[1:]))

    return f"S{highest + 1:03d}"


def record_sale(products, sales, product_id, quantity, sale_date=None):
    """Check a sale, then reduce stock and add it to the sales list.

    Stock is only changed after every check has passed.
    Raises ValueError with a readable message if the sale is not allowed.
    Returns the new sale dictionary.
    """

    product = find_product(products, product_id)

    if product is None:
        raise ValueError("Unknown product ID.")

    try:
        quantity = int(str(quantity).strip())
    except ValueError:
        raise ValueError("Quantity must be a positive whole number.") from None

    if quantity <= 0:
        raise ValueError("Quantity must be a positive whole number.")

    if quantity > product["quantity"]:
        raise ValueError(
            f"Not enough stock. Only {product['quantity']} available."
        )

    # All checks passed, so it is now safe to change the data
    sale = {
        "sale_id": next_sale_id(sales),
        "product_id": product["product_id"],
        "quantity": quantity,
        "total_amount": round(product["unit_price"] * quantity, 2),
        "sale_date": sale_date or date.today().isoformat(),
    }

    product["quantity"] -= quantity
    sales.append(sale)

    return sale


# ==========================================
# STEP 5: MENU SCREENS (ask the user, print the answer)
# ==========================================

def search_product(products):

    print("\n========== SEARCH PRODUCT ==========")

    keyword = input("Enter product name or category: ").strip()

    if not keyword:
        print("Search cannot be empty.")
        return

    results = search_products(products, keyword)

    if results:
        print("\nSearch Results:\n")
        print_product_table(results)
        print(f"\nProducts Found: {len(results)}")
    else:
        print("No matching products found.")


def add_product(products):

    print("\n========== ADD NEW PRODUCT ==========")

    product_id = input("Enter Product ID: ").strip().upper()

    if not product_id:
        print("Product ID cannot be empty.")
        return

    # Check whether the product ID already exists
    if find_product(products, product_id):
        print("Error: Product ID already exists!")
        return

    name = input("Enter Product Name: ")
    category = input("Enter Category: ")
    unit_price = input("Enter Unit Price: RM ")
    quantity = input("Enter Quantity: ")

    try:
        new_product = validate_product(
            product_id, name, category, unit_price, quantity
        )
    except ValueError as error:
        print(f"Cannot add product: {error}")
        return

    products.append(new_product)

    if save_products(products):
        print(f"\n{new_product['name']} added successfully!")
    else:
        products.remove(new_product)
        print("The product was not added because the file could not be saved.")


def update_product(products):

    print("\n========== UPDATE PRODUCT ==========")

    product_id = input("Enter Product ID to update: ").strip()

    product = find_product(products, product_id)

    if product is None:
        print("Product not found!")
        return

    print("\nProduct Found:", product["name"])
    print("1. Update Price")
    print("2. Update Stock Quantity")

    choice = input("Choose an option: ").strip()

    try:
        if choice == "1":
            field = "unit_price"
            label = "price"
            new_value = parse_price(input("Enter new price: RM "))

        elif choice == "2":
            field = "quantity"
            label = "stock quantity"
            new_value = parse_quantity(input("Enter new stock quantity: "))

        else:
            print("Invalid option!")
            return

    except ValueError as error:
        print(f"Cannot update product: {error}")
        return

    old_value = product[field]
    product[field] = new_value

    if save_products(products):
        print(f"Product {label} updated successfully!")
    else:
        product[field] = old_value
        print("The change was cancelled because the file could not be saved.")


def record_sale_menu(products, sales):

    print("\n========== RECORD SALE ==========")

    product_id = input("Enter Product ID: ").strip()

    product = find_product(products, product_id)

    if product is None:
        print("Sale rejected: Unknown product ID.")
        return

    print(f"\n{product['name']} - RM {product['unit_price']:.2f} "
          f"- {product['quantity']} in stock")

    raw_quantity = input("Enter quantity to sell: ")

    try:
        sale = record_sale(products, sales, product_id, raw_quantity)
    except ValueError as error:
        print(f"Sale rejected: {error}")
        return

    # Save both files. If something fails, undo the change in memory so
    # the program and the files never disagree.
    if not save_products(products):
        undo_sale(product, sales, sale)
        print("Sale cancelled because the stock file could not be saved.")
        return

    if not append_sale(sale):
        undo_sale(product, sales, sale)
        save_products(products)
        print("Sale cancelled because the sales file could not be saved.")
        return

    print(f"\nSale {sale['sale_id']} recorded: "
          f"{sale['quantity']} x {product['name']} "
          f"= RM {sale['total_amount']:.2f}")
    print(f"Remaining stock: {product['quantity']}")


def undo_sale(product, sales, sale):
    """Put stock back and remove the sale from memory."""

    product["quantity"] += sale["quantity"]
    sales.remove(sale)


# ==========================================
# STEP 6: MAIN PROGRAM
# ==========================================

def main():

    # Load both CSV files
    products = load_products()

    if products is None:
        return

    sales = load_sales()

    if sales is None:
        return

    while True:
        print("\n========== BAKERY INVENTORY MENU ==========")
        print("1. View inventory")
        print("2. Search products")
        print("3. Add a product")
        print("4. Update a product")
        print("5. Record a sale")
        print("6. View reports")
        print("7. Save and exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            display_products(products)
        elif choice == "2":
            search_product(products)
        elif choice == "3":
            add_product(products)
        elif choice == "4":
            update_product(products)
        elif choice == "5":
            record_sale_menu(products, sales)
        elif choice == "6":
            reports.reports_menu(products, sales)
        elif choice == "7":
            if save_products(products):
                print("\nGoodbye!")
                break

            answer = input("Exit without saving? (y/n): ").strip().lower()

            if answer == "y":
                break
        else:
            print("Invalid option! Please choose 1-7.")


# Run the main function
if __name__ == "__main__":
    main()