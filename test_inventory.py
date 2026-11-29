import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

import bakery_inventory as inv
import reports


def make_products():
    return [
        {"product_id": "P001", "name": "Chocolate Cake", "category": "Cakes",
         "unit_price": 45.0, "quantity": 10},
        {"product_id": "P002", "name": "Croissant", "category": "Pastries",
         "unit_price": 6.5, "quantity": 25},
        {"product_id": "P003", "name": "Garlic Bread", "category": "Bread",
         "unit_price": 8.0, "quantity": 3},
    ]


def make_sales():
    return [
        {"sale_id": "S001", "product_id": "P001", "quantity": 2,
         "total_amount": 90.0, "sale_date": "2026-11-01"},
        {"sale_id": "S002", "product_id": "P002", "quantity": 10,
         "total_amount": 65.0, "sale_date": "2026-11-02"},
        {"sale_id": "S003", "product_id": "P002", "quantity": 4,
         "total_amount": 26.0, "sale_date": "2026-11-03"},
        {"sale_id": "S004", "product_id": "P003", "quantity": 1,
         "total_amount": 8.0, "sale_date": "2026-11-03"},
    ]


def quiet():
    return contextlib.redirect_stdout(io.StringIO())


PRODUCT_HEADER = "product_id,name,category,unit_price,quantity\n"
SALES_HEADER = "sale_id,product_id,quantity,total_amount,sale_date"


class FindProductTests(unittest.TestCase):

    def test_finds_an_existing_product(self):
        product = inv.find_product(make_products(), "P002")
        if product is None:
            self.fail("P002 was not found")
        self.assertEqual(product["name"], "Croissant")
        self.assertEqual(product["unit_price"], 6.5)

    def test_lookup_ignores_letter_case_and_spaces(self):
        product = inv.find_product(make_products(), "  p003 ")
        if product is None:
            self.fail("P003 was not found")
        self.assertEqual(product["name"], "Garlic Bread")

    def test_unknown_product_returns_none(self):
        self.assertIsNone(inv.find_product(make_products(), "P999"))


class ValidateProductTests(unittest.TestCase):

    def test_valid_product_is_cleaned_and_converted(self):
        product = inv.validate_product(
            " P9 ", " Tart ", " Pastries ", "4.5", "12"
        )
        self.assertEqual(product, {
            "product_id": "P9", "name": "Tart", "category": "Pastries",
            "unit_price": 4.5, "quantity": 12,
        })

    def test_invalid_values_are_rejected(self):
        bad_products = {
            "blank id": ("", "Tart", "Pastries", "4.5", "12"),
            "blank name": ("P9", "  ", "Pastries", "4.5", "12"),
            "blank category": ("P9", "Tart", "", "4.5", "12"),
            "zero price": ("P9", "Tart", "Pastries", "0", "12"),
            "negative price": ("P9", "Tart", "Pastries", "-2", "12"),
            "text price": ("P9", "Tart", "Pastries", "abc", "12"),
            "nan price": ("P9", "Tart", "Pastries", "nan", "12"),
            "negative quantity": ("P9", "Tart", "Pastries", "4.5", "-1"),
            "decimal quantity": ("P9", "Tart", "Pastries", "4.5", "2.5"),
            "text quantity": ("P9", "Tart", "Pastries", "4.5", "abc"),
        }
        for description, values in bad_products.items():
            with self.subTest(description):
                with self.assertRaises(ValueError):
                    inv.validate_product(*values)


class LoadProductsTests(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = os.path.join(self.folder.name, "products.csv")

    def write(self, text):
        with open(self.path, "w", newline="", encoding="utf-8") as file:
            file.write(text)

    def load(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = inv.load_products(self.path)
        return result, output.getvalue()

    def test_valid_file_loads_with_numbers_converted(self):
        self.write(PRODUCT_HEADER +
                   "P001,Cake,Cakes,45.00,10\n"
                   "P002,Croissant,Pastries,6.50,25\n")
        products, _ = self.load()
        if products is None:
            self.fail("The products CSV did not load")
        self.assertEqual(len(products), 2)
        self.assertEqual(products[1]["unit_price"], 6.5)
        self.assertEqual(products[1]["quantity"], 25)

    def test_bad_row_is_reported_with_its_row_number(self):
        self.write(PRODUCT_HEADER +
                   "P001,Cake,Cakes,45.00,10\n"
                   "P002,Croissant,Pastries,6.50,-5\n")
        products, message = self.load()
        self.assertIsNone(products)
        self.assertIn("row 3", message)
        self.assertIn("Quantity cannot be negative", message)

    def test_duplicate_product_ids_are_rejected(self):
        self.write(PRODUCT_HEADER +
                   "P001,Cake,Cakes,45.00,10\n"
                   "p001,Other,Cakes,5.00,1\n")
        products, message = self.load()
        self.assertIsNone(products)
        self.assertIn("Duplicate product ID", message)

    def test_missing_column_is_rejected(self):
        self.write("product_id,name,category,quantity\nP001,Cake,Cakes,10\n")
        products, message = self.load()
        self.assertIsNone(products)
        self.assertIn("missing or incorrect columns", message)

    def test_missing_file_does_not_crash(self):
        products, message = self.load()
        self.assertIsNone(products)
        self.assertIn("not found", message)

    def test_empty_file_does_not_crash(self):
        self.write("")
        products, message = self.load()
        self.assertIsNone(products)
        self.assertIn("empty", message)


class RecordSaleTests(unittest.TestCase):

    def test_successful_sale_reduces_stock_and_records_the_sale(self):
        products = make_products()
        sales = make_sales()
        sale = inv.record_sale(products, sales, "p001", "3",
                               sale_date="2026-11-28")
        self.assertEqual(products[0]["quantity"], 7)
        self.assertEqual(sale["total_amount"], 135.0)
        self.assertEqual(sale["product_id"], "P001")
        self.assertEqual(sale["sale_date"], "2026-11-28")
        self.assertEqual(sale["sale_id"], "S005")
        self.assertEqual(len(sales), 5)
        self.assertIs(sales[-1], sale)

    def test_selling_all_remaining_stock_is_allowed(self):
        products = make_products()
        inv.record_sale(products, make_sales(), "P003", "3")
        self.assertEqual(products[2]["quantity"], 0)

    def test_sale_exceeding_stock_is_rejected_and_changes_nothing(self):
        products = make_products()
        sales = make_sales()
        with self.assertRaisesRegex(ValueError, "Not enough stock"):
            inv.record_sale(products, sales, "P003", "4")
        self.assertEqual(products[2]["quantity"], 3)
        self.assertEqual(len(sales), 4)

    def test_unknown_product_is_rejected(self):
        products = make_products()
        sales = make_sales()
        with self.assertRaisesRegex(ValueError, "Unknown product"):
            inv.record_sale(products, sales, "P999", "1")
        self.assertEqual(len(sales), 4)

    def test_quantities_that_are_not_positive_whole_numbers_are_rejected(self):
        for bad_quantity in ["0", "-1", "abc", "1.5", ""]:
            with self.subTest(bad_quantity):
                products = make_products()
                sales = make_sales()
                with self.assertRaises(ValueError):
                    inv.record_sale(products, sales, "P001", bad_quantity)
                self.assertEqual(products[0]["quantity"], 10)
                self.assertEqual(len(sales), 4)

    def test_sale_ids_are_unique_and_increase(self):
        self.assertEqual(inv.next_sale_id([]), "S001")
        self.assertEqual(inv.next_sale_id(make_sales()), "S005")
        sales = [{"sale_id": "S007"}, {"sale_id": "S002"}]
        self.assertEqual(inv.next_sale_id(sales), "S008")


class SaveAndLoadTests(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.products_path = os.path.join(self.folder.name, "products.csv")
        self.sales_path = os.path.join(self.folder.name, "sales.csv")

    def test_saved_products_load_back_unchanged(self):
        products = make_products()
        with quiet():
            saved = inv.save_products(products, self.products_path)
            loaded = inv.load_products(self.products_path)
        self.assertTrue(saved)
        self.assertEqual(loaded, products)
        self.assertEqual(os.listdir(self.folder.name), ["products.csv"])

    def test_failed_save_keeps_the_old_file_and_leaves_no_temp_file(self):
        with quiet():
            inv.save_products(make_products(), self.products_path)
        with open(self.products_path, encoding="utf-8") as file:
            before = file.read()
        changed = make_products()
        changed[0]["quantity"] = 0
        with quiet(), mock.patch("bakery_inventory.os.replace",
                                 side_effect=OSError("disk error")):
            saved = inv.save_products(changed, self.products_path)
        with open(self.products_path, encoding="utf-8") as file:
            after = file.read()
        self.assertFalse(saved)
        self.assertEqual(before, after)
        self.assertEqual(os.listdir(self.folder.name), ["products.csv"])

    def test_append_sale_creates_the_file_with_a_header(self):
        sale = make_sales()[0]
        self.assertTrue(inv.append_sale(sale, self.sales_path))
        with quiet():
            loaded = inv.load_sales(self.sales_path)
        self.assertEqual(loaded, [sale])

    def test_append_sale_keeps_existing_rows(self):
        sales = make_sales()
        for sale in sales:
            inv.append_sale(sale, self.sales_path)
        with quiet():
            loaded = inv.load_sales(self.sales_path)
        self.assertEqual(loaded, sales)

    def test_append_works_when_the_last_line_has_no_line_break(self):
        with open(self.sales_path, "w", newline="", encoding="utf-8") as file:
            file.write(SALES_HEADER)
        inv.append_sale(make_sales()[0], self.sales_path)
        with quiet():
            loaded = inv.load_sales(self.sales_path)
        self.assertEqual(loaded, [make_sales()[0]])

    def test_missing_or_empty_sales_file_means_no_sales(self):
        with quiet():
            self.assertEqual(inv.load_sales(self.sales_path), [])
            with open(self.sales_path, "w", encoding="utf-8"):
                pass
            self.assertEqual(inv.load_sales(self.sales_path), [])

    def test_invalid_sales_rows_are_rejected(self):
        bad_rows = {
            "bad date": "S001,P001,2,9.00,15/01/2026",
            "zero quantity": "S001,P001,0,0.00,2026-01-15",
            "negative total": "S001,P001,2,-9.00,2026-01-15",
            "duplicate id": "S001,P001,2,9.00,2026-01-15\n"
                            "S001,P002,1,6.50,2026-01-16",
        }
        for description, rows in bad_rows.items():
            with self.subTest(description):
                with open(self.sales_path, "w", newline="", encoding="utf-8") as file:
                    file.write(SALES_HEADER + "\n" + rows + "\n")
                with quiet():
                    self.assertIsNone(inv.load_sales(self.sales_path))


class ReportTests(unittest.TestCase):

    def test_inventory_value_for_each_product_and_in_total(self):
        rows, total = reports.inventory_value(make_products())
        self.assertEqual(rows[0], ("P001", "Chocolate Cake", 10, 45.0, 450.0))
        self.assertEqual(rows[1][4], 162.5)
        self.assertEqual(rows[2][4], 24.0)
        self.assertEqual(total, 636.5)

    def test_total_revenue_adds_every_sale(self):
        self.assertEqual(reports.total_revenue(make_sales()), 189.0)

    def test_total_revenue_is_zero_with_no_sales(self):
        self.assertEqual(reports.total_revenue([]), 0)

    def test_best_sellers_are_ranked_by_units_sold(self):
        ranking = reports.best_selling_products(make_sales(), make_products())
        self.assertEqual(ranking, [
            ("P002", "Croissant", 14),
            ("P001", "Chocolate Cake", 2),
            ("P003", "Garlic Bread", 1),
        ])

    def test_best_sellers_can_be_limited_to_the_top_few(self):
        ranking = reports.best_selling_products(
            make_sales(), make_products(), top_n=1
        )
        self.assertEqual(ranking, [("P002", "Croissant", 14)])

    def test_sales_are_grouped_by_category(self):
        rows = reports.sales_by_category(make_sales(), make_products())
        self.assertEqual(rows, [
            ("Pastries", 14, 91.0),
            ("Cakes", 2, 90.0),
            ("Bread", 1, 8.0),
        ])

    def test_sale_of_a_product_that_no_longer_exists_is_grouped_as_unknown(self):
        sales = [{"sale_id": "S001", "product_id": "P404", "quantity": 2,
                  "total_amount": 10.0, "sale_date": "2026-11-01"}]
        rows = reports.sales_by_category(sales, make_products())
        self.assertEqual(rows, [("Unknown", 2, 10.0)])

    def test_low_stock_uses_the_threshold_and_lists_lowest_first(self):
        products = make_products()
        low = reports.low_stock_products(products, threshold=5)
        self.assertEqual([p["product_id"] for p in low], ["P003"])
        low = reports.low_stock_products(products, threshold=10)
        self.assertEqual([p["product_id"] for p in low], ["P003", "P001"])
        low = reports.low_stock_products(products, threshold=2)
        self.assertEqual(low, [])

    def test_reports_change_after_a_sale_is_recorded(self):
        products = make_products()
        sales = make_sales()
        inv.record_sale(products, sales, "P001", "2")
        self.assertEqual(reports.total_revenue(sales), 279.0)
        self.assertEqual(reports.inventory_value(products)[1], 546.5)


if __name__ == "__main__":
    unittest.main()