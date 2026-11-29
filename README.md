# Bakery Inventory and Sales Management System

## 1. Introduction

The Bakery Inventory and Sales Management System is a command-line application developed using Python to help a small bakery manage its products, monitor stock levels, record sales transactions, and generate business reports.

The system stores product and sales information in CSV files, allowing data to remain available after the program is closed. It also includes validation mechanisms to prevent incorrect product information, invalid sales transactions, and insufficient-stock sales.

The main purpose of this system is to make bakery inventory and sales management more organised, accurate, and efficient.

## 2. Project Objectives

The objectives of this project are:

1. To manage bakery product information, including product ID, name, category, price, and stock quantity.
2. To allow users to search, add, and update products.
3. To record sales transactions and automatically update product stock.
4. To prevent invalid transactions, such as selling more products than are available.
5. To generate reports that help users understand inventory value, revenue, best-selling products, sales by category, and low-stock products.
6. To store information permanently using CSV files.
7. To improve data accuracy through input validation and automated testing.

## 3. Technologies and Tools Used

| Technology         | Purpose                                  |
| ------------------ | ---------------------------------------- |
| Python 3.10+       | Main programming language                |
| CSV                | Stores product and sales information     |
| Tabulate           | Displays information in organised tables |
| Unittest           | Tests program functions automatically    |
| MySQL              | Not used in this project                 |
| Visual Studio Code | Development environment                  |

The program uses Python's built-in libraries, including `csv`, `os`, `datetime`, `pathlib`, `tempfile`, and `unittest`.

The `tabulate` library is an external dependency used to display information in readable tables.

## 4. System Structure and Modules

The program is divided into several files, with each file responsible for a specific task.

### 4.1 main.py

This file acts as the program's entry point. It imports the `main()` function from `bakery_inventory.py` and executes it when the program is started.

### 4.2 bakery_inventory.py

This is the main module responsible for inventory management and sales operations.

Its responsibilities include:

- Loading product and sales information from CSV files.
- Validating product and sales information.
- Displaying all available products.
- Searching for products by name or category.
- Adding new products.
- Updating product prices and stock quantities.
- Recording sales transactions.
- Reducing stock automatically after a successful sale.
- Undoing a sale in memory when saving the sales record fails.
- Managing the main menu.

### 4.3 reports.py

This module handles the calculation and display of business reports.

It separates report calculations from report presentation, making the functions easier to test and reuse.

The reports include:

- Inventory Value Report
- Total Revenue Report
- Best-Selling Products Report
- Sales by Category Report
- Low-Stock Report

### 4.4 test_inventory.py

This module contains automated tests using Python's `unittest` framework.

It checks whether the main inventory functions, sales operations, file handling, and report calculations work as expected.

## 5. Data Storage and CSV Files

The system uses two CSV files to store information.

### 5.1 products.csv

This file stores the bakery's product information.

| Field      | Description                   |
| ---------- | ----------------------------- |
| product_id | Unique product identification |
| name       | Product name                  |
| category   | Product category              |
| unit_price | Price per unit                |
| quantity   | Available stock quantity      |

### 5.2 sales.csv

This file stores the bakery's sales transactions.

| Field        | Description                     |
| ------------ | ------------------------------- |
| sale_id      | Unique sales transaction ID     |
| product_id   | ID of the product sold          |
| quantity     | Number of units sold            |
| total_amount | Total amount of the transaction |
| sale_date    | Date of the transaction         |

The system uses CSV files because they are simple to manage and can be accessed without requiring a separate database server.

## 6. Main System Features

### 6.1 Load and Validate Data

The system loads product and sales information from their respective CSV files.

Before accepting the information, it checks:

- Whether the required CSV columns exist.
- Whether product IDs and other required fields are provided.
- Whether prices are valid positive numbers.
- Whether stock quantities are whole numbers and not negative.
- Whether sales quantities are positive whole numbers.
- Whether sales dates follow the YYYY-MM-DD format.
- Whether duplicate product IDs or sale IDs exist.

If an invalid row is detected, the system displays an error message identifying the affected row.

This helps users identify and correct problems in their CSV files.

### 6.2 View All Products

Users can view all available bakery products in a formatted table.

The table displays product ID, product name, category, unit price, and available stock.

Prices are displayed using Malaysian Ringgit (RM), making the information easier to understand.

### 6.3 Search Products

Users can search for products using their name or category.

The search function is case-insensitive and supports partial matches.

For example, searching for "cake" can display products with names containing that word.

### 6.4 Add New Products

Users can add new products by entering the product ID, name, category, unit price, and quantity.

The system validates the information before saving it.

It prevents blank required fields, invalid prices, and negative stock quantities.

### 6.5 Update Product Information

Users can update the price or stock quantity of an existing product.

The system checks the new values before applying the changes.

If saving the updated information fails, the program restores the previous values in memory.

### 6.6 Record Sales

The sales function allows users to record a transaction by entering a product ID and quantity.

The system performs several checks before completing the transaction:

1. Checks whether the product exists.
2. Ensures that the quantity is a positive whole number.
3. Checks whether sufficient stock is available.
4. Calculates the total amount.
5. Generates the next sale ID.
6. Records the current sale date.
7. Reduces the product's stock quantity.
8. Saves the updated product information and appends the sales record.

For example, if a customer purchases three cakes at RM45 each:

**Total Amount = 3 × RM45 = RM135**

The system records the RM135 transaction and reduces the available stock by three units.

If the requested quantity exceeds the available stock, the transaction is rejected without changing the stock or sales records.

### 6.7 Undo Sale

The system includes an undo mechanism for handling a failed sales-file operation.

If the sales record cannot be appended successfully after the stock has been saved, the system attempts to reverse the sale in memory and save the restored stock quantity.

This helps reduce inconsistencies between the product and sales files.

## 7. Business Reporting Features

The `reports.py` module provides five reports to help bakery staff monitor business performance.

### 7.1 Inventory Value Report

Calculates the total value of available stock for each product.

**Formula:**

Stock Value = Unit Price × Stock Quantity

It also calculates the total inventory value across all products.

### 7.2 Total Revenue Report

Calculates the total revenue from all recorded sales transactions.

**Formula:**

Total Revenue = Sum of All Sales Amounts

The report also displays the total number of recorded sales.

### 7.3 Best-Selling Products Report

Identifies products with the highest number of units sold.

The products are arranged from the highest number of units sold to the lowest.

The function also supports displaying only a selected number of top-selling products.

### 7.4 Sales by Category Report

Groups sales according to product categories.

It displays the total units sold and total revenue for each category.

This helps bakery staff identify which product categories generate the most revenue.

If a sales record refers to a product that is no longer available in the product list, the report groups it under "Unknown".

### 7.5 Low-Stock Report

Identifies products that have reached or fallen below a specified stock quantity.

The default threshold is five units.

Users can also enter a different threshold. If they press Enter without entering a value, the system uses the default threshold.

The report displays products from the lowest stock quantity to the highest, helping staff identify products that may need restocking.

## 8. Programming Concepts and Data Structures

Several Python programming concepts and data structures are used throughout the system.

| Concept                | How It Is Used                                     |
| ---------------------- | -------------------------------------------------- |
| Functions              | Organise operations into smaller reusable sections |
| Lists                  | Store multiple product and sales records           |
| Dictionaries           | Store individual product and sales information     |
| Tuples                 | Store fixed report rows and CSV column names       |
| Sets                   | Detect duplicate product and sale IDs              |
| Counter                | Count the number of units sold for each product    |
| defaultdict            | Group sales quantities and revenue by category     |
| Loops                  | Process records and repeatedly display menus       |
| Conditional statements | Validate inputs and control program operations     |
| Exception handling     | Handle invalid inputs and file-related errors      |
| File handling          | Read and write CSV files                           |
| Classes                | Organise automated test cases using unittest       |

The system uses a list of dictionaries to store product and sales information in memory.

For example, a product is represented using fields such as `product_id`, `name`, `category`, `unit_price`, and `quantity`.

This structure makes it easier to access and update individual product details.

## 9. Data Validation and Error Handling

Data validation is an important part of the system because it prevents incorrect information from affecting inventory and sales records.

Examples of validation include:

- Rejecting empty product IDs, names, and categories.
- Rejecting zero or negative product prices.
- Rejecting negative or decimal stock quantities.
- Rejecting sales with zero or negative quantities.
- Rejecting sales when stock is insufficient.
- Rejecting invalid sales dates.
- Detecting duplicate IDs.
- Handling missing, empty, or incorrectly formatted CSV files.
- Handling file access and saving errors.

The system uses `try-except` statements to handle errors without immediately terminating the program.

It also uses a temporary file when saving product information. After the temporary file is successfully written, `os.replace()` replaces the original file.

This reduces the risk of leaving the original product file partially written if a saving operation fails.

## 10. Automated Testing

The `test_inventory.py` module uses Python's built-in `unittest` framework to check the reliability of the system.

It contains 33 automated test cases organised into six test classes.

| Test Class           | Main Purpose                                                                         |
| -------------------- | ------------------------------------------------------------------------------------ |
| FindProductTests     | Tests product searching and product ID matching                                      |
| ValidateProductTests | Tests valid and invalid product information                                          |
| LoadProductsTests    | Tests CSV loading, duplicate IDs, missing columns, and invalid rows                  |
| RecordSaleTests      | Tests successful sales, stock reduction, and invalid transactions                    |
| SaveAndLoadTests     | Tests saving, loading, appending sales, and file errors                              |
| ReportTests          | Tests inventory value, revenue, best sellers, categories, and low-stock calculations |

The tests also use temporary directories and mock operations to check file handling without changing the actual project data.

To execute the automated tests, run:

`python -m unittest -v`

The test output will show which test cases pass or fail.

## 11. How to Run the Program

Follow these steps to run the system:

1. Install Python 3.10 or later.

2. Open the project folder in Visual Studio Code.

3. Install the required dependency using:

   `pip install -r requirements.txt`

4. Ensure that the required project files are in the same project folder.

5. Run the program using:

   `python main.py`

6. Follow the command-line menu to manage products, record sales, and generate reports.

The system uses CSV files located alongside the Python source files. The product file must contain the required product columns. The sales file can be missing or empty when there are no sales yet.

## 12. Design Decisions and Limitations

### Design Decisions

Several design decisions were made during development:

- **CSV storage:** CSV files provide a simple way to store product and sales information without requiring a database server.
- **Lists of dictionaries:** These allow product and sales information to be accessed and updated easily.
- **Separate modules:** Inventory management, reporting, and testing are separated to improve organisation and maintainability.
- **Temporary-file saving:** Product data is written to a temporary file before replacing the original file.
- **Append-only sales records:** New sales are appended to the sales file instead of rewriting all previous sales.
- **Input validation:** Invalid information is rejected before it can affect the system.

### Current Limitations

Although the system provides the main inventory and sales functions, it has several limitations:

1. It is designed for one user at a time.
2. It does not include a graphical user interface or web-based interface.
3. It does not provide sales cancellation or refund functionality.
4. It does not include date-based sales filtering.
5. Prices are stored using Python floating-point numbers.
6. Manual changes to CSV files while the program is running are not automatically detected.
7. A system interruption during separate product and sales file operations could still cause the two files to become inconsistent.

### Future Improvements

Possible improvements include:

- Developing a graphical user interface.
- Connecting the system to a database.
- Adding user login and access control.
- Supporting multiple users.
- Adding sales cancellation and refund functions.
- Introducing date-based sales reports.
- Adding automatic low-stock notifications.

## 14. Conclusion

In conclusion, the Bakery Inventory and Sales Management System provides a practical solution for managing a small bakery's inventory and sales activities through a command-line application.

The system allows users to manage products, update stock quantities, record sales transactions, and generate useful business reports. It also includes data validation, error handling, CSV file storage, and automated testing to improve reliability.

By separating inventory operations, report generation, and testing into different modules, the project demonstrates the use of Python programming concepts, structured programming, file handling, and software testing.

Overall, the project meets its main objective of providing an organised and efficient way to manage bakery inventory and sales information.


# Function Guide

This guide explains every function in the Bakery Inventory and Sales
Management System in simple words. For each function it says **what it does**,
**how it works**, and **why it is written that way**.

## How the program fits together

- `main.py` starts the program.
- `bakery_inventory.py` does the main work: checking data, reading and saving
  the CSV files, finding products, recording sales, and the menu screens.
- `reports.py` works out the reports and prints them as tables.
- `test_inventory.py` checks that the important parts work.

One rule I follow in the code: the functions that **make decisions**
(`validate_product`, `find_product`, `record_sale` and the report calculations)
do not use `input()` or `print()`. They either return an answer or raise a
`ValueError` with a message. The **menu functions** are the ones that ask
questions and print messages. This makes the decision functions easy to test.

Data structures used and why:

| Structure | Where | Why |
|---|---|---|
| List of dictionaries | `products`, `sales` | Each product or sale is one dictionary with named fields, and the list keeps them in order. |
| Tuple | `PRODUCT_COLUMNS`, `SALES_COLUMNS`, report rows | A tuple cannot change, so it suits fixed things like column names. |
| Set | `seen_ids` in the load functions | A set is fast for asking "have I seen this ID already?" to catch duplicates. |
| Dictionary | `product_lookup` in `reports.py` | It finds a product by its ID quickly, without looping through the whole list. |
| `Counter` and `defaultdict` | `reports.py` | They add up units and money per product or category without checking if the key exists first. |

---

## main.py

It has no function of its own. It imports `main` from `bakery_inventory.py`
and calls it, but only when the file is run directly
(`if __name__ == "__main__":`). That is why the program is started with
`python main.py`.

---

## bakery_inventory.py

### Validation functions

**`parse_price(value)`**
Turns a value into a price and makes sure it is allowed. It tries
`float(value)`. If that fails (for example the text `abc`), it raises
`ValueError("Price must be a number.")`. It also rejects `nan`, `inf`, zero and
negative numbers, because a price must be greater than zero. It returns the
price as a float. Other functions call it so the price rule is written only
once.

**`parse_quantity(value)`**
Turns a value into a whole number for stock. It uses `int(value)`, so `2.5` or
`abc` fail with "Quantity must be a whole number." A negative number is
rejected, but `0` is allowed because a product can be sold out. It returns the
integer.

**`validate_product(product_id, name, category, unit_price, quantity)`**
Checks every field of one product and returns a clean product dictionary.
First it removes extra spaces with `.strip()`. The `or ""` part stops a crash
if a CSV cell is empty. It rejects a blank ID, name or category, then uses
`parse_price` and `parse_quantity` for the numbers. It is used when loading the
file and when adding a product, so both follow the same rules.

**`validate_sale(sale_id, product_id, quantity, total_amount, sale_date)`**
Does the same job for one row of `sales.csv`. The sale ID and product ID must
not be blank, the quantity must be a whole number above zero, and the total
must be a number that is not negative. The date is checked with
`datetime.strptime(sale_date, "%Y-%m-%d")`, so only dates like `2026-11-28`
are accepted. It returns a clean sale dictionary.

### Loading and saving functions

**`load_products(path=None)`**
Reads `products.csv` and returns a list of product dictionaries. If no path is
given it uses `PRODUCT_FILE`. It uses `csv.DictReader`, so each row becomes a
dictionary. It stops with an error if the file is empty or a required column is
missing. Then it checks each row with `validate_product`. A set of lowercase
IDs catches duplicate product IDs. If a row is bad, the error message includes
the row number (it counts from 2 because row 1 is the header). Missing file,
permission and bad-data errors are caught, a message is printed, and the
function returns `None` so the program can stop without crashing. Bad rows are
never skipped silently.

**`load_sales(path=None)`**
Reads `sales.csv` in the same way, using `validate_sale` and a set to catch
duplicate sale IDs. The difference is that a missing file or an empty file is
not an error. It just means no sales yet, so it returns an empty list. If a row
is invalid it prints the row number and returns `None`.

**`save_products(products, path=None)`**
Writes all products to `products.csv` and returns `True` if it worked. It does
not write straight into the real file. It writes to a temporary file in the
same folder first, and only then uses `os.replace` to swap it in. If something
goes wrong half-way, the old file is still safe, so data is not lost. In the
error case it prints a message, deletes the temporary file, and returns
`False`.

**`append_sale(sale, path=None)`**
Adds one sale to the end of `sales.csv` and returns `True` or `False`. It opens
the file in append mode (`"a"`), so the old sales stay. If the file is new or
empty, it writes the header row first. It also checks whether the last
character of the file is a line break, because if not, the new row would stick
to the end of the last line. The total is written with two decimals
(like `13.00`) so it matches the other rows.

### Display functions

**`print_product_table(products)`**
Prints a list of products as a table using the `tabulate` package. It builds
one row for each product with a list comprehension, writes the price as
`RM 45.00`, and chooses the `grid` style. The price and stock columns are
right-aligned so the numbers line up. It is used by the view, search and
low-stock screens, so every table looks the same.

**`display_products(products)`**
The "View inventory" screen. If the list is empty it prints a message and
returns. Otherwise it prints a title, the table from `print_product_table`, and
the total number of products.

### Inventory and sale logic

**`find_product(products, product_id)`**
Looks for a product by its ID and returns the product dictionary, or `None` if
there is no match. It strips spaces and compares in lowercase, so `p001`
finds `P001`. It uses a simple loop through the list.

**`search_products(products, keyword)`**
Returns every product whose name or category contains the keyword. Both sides
are made lowercase so capital letters do not matter. It uses a list
comprehension and returns a list (empty if nothing matches).

**`next_sale_id(sales)`**
Makes the next unique sale ID. It looks at every existing ID that starts with
`S` followed by digits, finds the highest number, and adds 1. The result is
written with three digits, such as `S008`. If there are no sales, it returns
`S001`.

**`record_sale(products, sales, product_id, quantity, sale_date=None)`**
The main sale rule. It does all the checks before it changes anything:

1. The product must exist, or it raises "Unknown product ID."
2. The quantity must be a whole number above zero.
3. The quantity must not be more than the stock, or it raises
   "Not enough stock. Only N available."

Only after every check passes does it build the sale dictionary (new ID, total
= price x quantity rounded to 2 decimals, today's date unless a date is
given), reduce the product's stock, add the sale to the `sales` list, and
return the sale. This order means a rejected sale never changes the stock. It
only changes the lists in memory. Saving to the files is done by the menu
function.

### Menu screens (these ask the user and print messages)

**`search_product(products)`**
The "Search products" screen. It asks for a keyword, rejects an empty one,
calls `search_products`, and prints the matching table and the number found, or
"No matching products found."

**`add_product(products)`**
The "Add a product" screen. It asks for the ID (changed to capital letters)
and stops if it is blank or already exists. Then it asks for the name,
category, price and quantity and checks them all with `validate_product`. If
the data is valid, the product is added to the list and saved. If saving
fails, the product is removed from the list again so memory and file stay the
same.

**`update_product(products)`**
The "Update a product" screen. It finds the product, then lets the user choose
to change the price or the stock. The new value is checked with `parse_price`
or `parse_quantity`. The old value is kept, the new one is set, and the file is
saved. If saving fails, the old value is put back.

**`record_sale_menu(products, sales)`**
The "Record a sale" screen. It asks for a product ID, shows the name, price and
stock, and asks for the quantity. It calls `record_sale`, and if that raises a
`ValueError` it prints "Sale rejected: ..." and stops. If the sale is valid, it
saves `products.csv` and then appends the sale to `sales.csv`. If either save
fails, it calls `undo_sale` so the program and the files do not disagree. On
success it prints the sale ID, the total, and the remaining stock.

**`undo_sale(product, sales, sale)`**
Cancels a sale in memory. It adds the sold quantity back to the product's stock
and removes the sale from the `sales` list. It is only used when saving fails.

**`main()`**
The start of the program. It loads the products and the sales, and stops if
either load returns `None`. Then a `while True` loop shows the 7-option menu,
reads the choice, and calls the matching function. Option 6 opens the reports
menu. Option 7 saves and exits. If that final save fails, it asks whether to
exit anyway, so the user does not lose the chance to try again. An invalid
choice prints a message and the menu is shown again, so the program does not
crash.

---

## reports.py

The calculation functions return plain data and do not print. The `print_`
functions show that data as tables.

**`money(amount)`**
Formats a number as money, like `RM 1,250.50`, with commas and two decimals.

**`product_lookup(products)`**
Builds a dictionary where each lowercase product ID points to its product. The
report functions use it to find a product's name or category quickly.

**`inventory_value(products)`**
For each product it works out `unit_price * quantity` (the value of the stock
on the shelf). It returns two things: a list of tuples
`(product_id, name, quantity, unit_price, value)` and the total of all values.

**`total_revenue(sales)`**
Adds up the `total_amount` of every sale and rounds the result to 2 decimals.
With no sales it returns 0.

**`best_selling_products(sales, products, top_n=None)`**
Ranks products by how many units were sold. A `Counter` adds up the quantity
for each product ID. Then the product name is found with `product_lookup` (if
the product no longer exists it shows "Unknown product"). The list is sorted
with the highest units first, and by name when units are equal. If `top_n` is
given, only that many are returned.

**`sales_by_category(sales, products)`**
Groups sales by the category of the product. Two `defaultdict`s add up the
units and the revenue per category. A sale whose product cannot be found goes
under "Unknown". It returns tuples `(category, units, revenue)`, with the
highest revenue first.

**`low_stock_products(products, threshold=5)`**
Returns the products whose quantity is at or below the threshold, with the
lowest stock first. The threshold can be changed, so it is configurable.

**`print_inventory_value_report(products)`**
Prints the inventory value table (ID, product, stock, unit price, stock value)
and the total inventory value. If there are no products it says so.

**`print_revenue_report(sales)`**
Prints the number of sales and the total revenue, or "No sales recorded yet."

**`print_best_sellers_report(sales, products)`**
Prints the ranking table with rank, ID, product and units sold.

**`print_category_report(sales, products)`**
Prints the table of sales by category with units sold and revenue.

**`print_low_stock_report(products, threshold=5)`**
Prints the low-stock table and a warning with the number of products that need
restocking, or a message that none are low.

**`ask_threshold()`**
Asks the user for a stock threshold. Pressing Enter gives the default of 5. If
the text is not a whole number or is negative, it prints a message and returns
`None`, so the report is not run with a bad value.

**`reports_menu(products, sales)`**
Shows the reports menu in a loop (inventory value, total revenue, best sellers,
sales by category, low stock, back). It calls the right `print_` function. For
low stock it calls `ask_threshold` first. Option 6 uses `break` to go back to
the main menu, and an invalid choice just shows the menu again.

---

## test_inventory.py

It uses Python's `unittest` module. Run it with `python -m unittest -v`.

**`make_products()` and `make_sales()`**
Return a fresh small set of sample data for each test. A fresh copy every time
means one test cannot change the data that another test uses.

**`quiet()`**
Hides the `print()` output while a test runs, so the test results are easy to
read.

The test classes check these things:

- `FindProductTests`: a product is found (also with different letter case), and
  an unknown ID gives `None`.
- `ValidateProductTests`: good data is cleaned and converted, and ten kinds of
  bad data (blank fields, zero or negative price, text, decimal quantity) are
  rejected.
- `LoadProductsTests`: a good file loads, and a bad row, duplicate ID, missing
  column, missing file and empty file are all reported without crashing.
- `RecordSaleTests`: a successful sale reduces stock and records the sale, a
  sale larger than the stock is rejected and nothing changes, and unknown
  products and bad quantities are rejected.
- `SaveAndLoadTests`: saved data loads back the same, a failed save keeps the
  old file, and sales are appended correctly.
- `ReportTests`: inventory value, total revenue, best sellers, sales by
  category and low stock give the correct numbers.
