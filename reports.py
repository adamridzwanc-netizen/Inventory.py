"""Reports calculated from the loaded products and sales.

The calculation functions return plain data (lists, tuples, numbers) and do
not print anything, so they can be tested. The print_* functions show that
data as tables.
"""

from collections import Counter, defaultdict

from tabulate import tabulate


# A product is "low stock" when its quantity is at or below this number
DEFAULT_LOW_STOCK_THRESHOLD = 5


def money(amount):
    """Format a number as money, for example RM 1,250.50."""

    return f"RM {amount:,.2f}"


def product_lookup(products):
    """Dictionary keyed by lower-case product ID, for fast lookup."""

    return {product["product_id"].lower(): product for product in products}


# ==========================================
# CALCULATIONS
# ==========================================

def inventory_value(products):
    """Value of the stock of every product, and the grand total.

    Returns (rows, total). Each row is the tuple
    (product_id, name, quantity, unit_price, value).
    """

    rows = []
    total = 0.0

    for product in products:
        value = product["unit_price"] * product["quantity"]

        rows.append((
            product["product_id"],
            product["name"],
            product["quantity"],
            product["unit_price"],
            round(value, 2),
        ))

        total += value

    return rows, round(total, 2)


def total_revenue(sales):
    """Add up the total_amount of every recorded sale."""

    return round(sum(sale["total_amount"] for sale in sales), 2)


def best_selling_products(sales, products, top_n=None):
    """Products ranked by units sold, highest first.

    Returns a list of tuples (product_id, name, units_sold). Ties are sorted
    by product name. Use top_n to keep only the first few.
    """

    lookup = product_lookup(products)
    units_sold = Counter()

    for sale in sales:
        units_sold[sale["product_id"].lower()] += sale["quantity"]

    ranking = []

    for key, units in units_sold.items():
        product = lookup.get(key)

        if product is None:
            ranking.append((key.upper(), "Unknown product", units))
        else:
            ranking.append((product["product_id"], product["name"], units))

    ranking.sort(key=lambda item: (-item[2], item[1]))

    return ranking[:top_n] if top_n else ranking


def sales_by_category(sales, products):
    """Units sold and revenue for each category, highest revenue first.

    Returns a list of tuples (category, units_sold, revenue).
    """

    lookup = product_lookup(products)
    units = defaultdict(int)
    revenue = defaultdict(float)

    for sale in sales:
        product = lookup.get(sale["product_id"].lower())
        category = product["category"] if product else "Unknown"

        units[category] += sale["quantity"]
        revenue[category] += sale["total_amount"]

    rows = [
        (category, units[category], round(revenue[category], 2))
        for category in units
    ]

    rows.sort(key=lambda row: (-row[2], row[0]))

    return rows


def low_stock_products(products, threshold=DEFAULT_LOW_STOCK_THRESHOLD):
    """Products with quantity at or below the threshold, lowest stock first."""

    low = [p for p in products if p["quantity"] <= threshold]

    low.sort(key=lambda product: (product["quantity"], product["product_id"]))

    return low


# ==========================================
# PRINTING
# ==========================================

def print_inventory_value_report(products):

    print("\n========== INVENTORY VALUE REPORT ==========\n")

    if not products:
        print("No products available.")
        return

    rows, total = inventory_value(products)

    table = [
        [product_id, name, quantity, money(price), money(value)]
        for product_id, name, quantity, price, value in rows
    ]

    print(tabulate(
        table,
        headers=["ID", "PRODUCT", "STOCK", "UNIT PRICE", "STOCK VALUE"],
        tablefmt="grid",
        colalign=("left", "left", "right", "right", "right"),
    ))

    print(f"\nTotal inventory value: {money(total)}")


def print_revenue_report(sales):

    print("\n========== TOTAL REVENUE REPORT ==========\n")

    if not sales:
        print("No sales recorded yet.")
        return

    print(f"Number of sales : {len(sales)}")
    print(f"Total revenue   : {money(total_revenue(sales))}")


def print_best_sellers_report(sales, products):

    print("\n========== BEST-SELLING PRODUCTS ==========\n")

    if not sales:
        print("No sales recorded yet.")
        return

    table = [
        [rank, product_id, name, units]
        for rank, (product_id, name, units)
        in enumerate(best_selling_products(sales, products), start=1)
    ]

    print(tabulate(
        table,
        headers=["RANK", "ID", "PRODUCT", "UNITS SOLD"],
        tablefmt="grid",
        colalign=("right", "left", "left", "right"),
    ))


def print_category_report(sales, products):

    print("\n========== SALES BY CATEGORY ==========\n")

    if not sales:
        print("No sales recorded yet.")
        return

    table = [
        [category, units, money(revenue)]
        for category, units, revenue in sales_by_category(sales, products)
    ]

    print(tabulate(
        table,
        headers=["CATEGORY", "UNITS SOLD", "REVENUE"],
        tablefmt="grid",
        colalign=("left", "right", "right"),
    ))


def print_low_stock_report(products, threshold=DEFAULT_LOW_STOCK_THRESHOLD):

    print("\n========== LOW STOCK REPORT ==========\n")

    low = low_stock_products(products, threshold)

    if not low:
        print(f"No products have {threshold} or fewer in stock.")
        return

    table = [
        [p["product_id"], p["name"], p["category"], p["quantity"]]
        for p in low
    ]

    print(tabulate(
        table,
        headers=["ID", "PRODUCT", "CATEGORY", "STOCK"],
        tablefmt="grid",
        colalign=("left", "left", "left", "right"),
    ))

    print(f"\nWarning: {len(low)} product(s) need restocking "
          f"(stock of {threshold} or less)!")


def ask_threshold():
    """Ask for a low-stock threshold. Returns None if the input is invalid."""

    answer = input(
        f"Stock threshold (press Enter for {DEFAULT_LOW_STOCK_THRESHOLD}): "
    ).strip()

    if not answer:
        return DEFAULT_LOW_STOCK_THRESHOLD

    try:
        threshold = int(answer)
    except ValueError:
        print("The threshold must be a whole number.")
        return None

    if threshold < 0:
        print("The threshold cannot be negative.")
        return None

    return threshold


# ==========================================
# REPORTS MENU
# ==========================================

def reports_menu(products, sales):
    """Show the reports menu until the user goes back."""

    while True:
        print("\n========== REPORTS ==========")
        print("1. Inventory value")
        print("2. Total revenue")
        print("3. Best-selling products")
        print("4. Sales by category")
        print("5. Low-stock products")
        print("6. Back to main menu")

        choice = input("Choose a report: ").strip()

        if choice == "1":
            print_inventory_value_report(products)
        elif choice == "2":
            print_revenue_report(sales)
        elif choice == "3":
            print_best_sellers_report(sales, products)
        elif choice == "4":
            print_category_report(sales, products)
        elif choice == "5":
            threshold = ask_threshold()

            if threshold is not None:
                print_low_stock_report(products, threshold)
        elif choice == "6":
            break
        else:
            print("Invalid option! Please choose 1-6.")