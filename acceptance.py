import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import inventory
from inventory_cli import main


class InventoryAcceptance(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory())
        self.catalog = Path(temp) / "stock.csv"
        self.catalog.write_text("sku,quantity\nC,5\nB,0\nA,2\nD,1\n", encoding="utf-8")

    def rows(self, *options):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(io.StringIO()):
            main([str(self.catalog), *options])
        return output.getvalue().splitlines()

    def test_legacy_listing(self):
        self.assertEqual(self.rows(), ["C\t5", "B\t0", "A\t2", "D\t1"])

    def test_excludes_threshold_and_preserves_order(self):
        self.assertEqual(self.rows("--below", "2"), ["B\t0", "D\t1"])

    def test_zero_is_accepted(self):
        self.assertEqual(self.rows("--below", "0"), [])

    def test_negative_or_non_integer_rejected(self):
        for value in ("-1", "1.5"):
            stderr = io.StringIO()
            with self.subTest(value=value), redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as error:
                    main([str(self.catalog), "--below", value])
                self.assertEqual(error.exception.code, 2)
                self.assertIn("argument --below:", stderr.getvalue())

    def test_filter_is_reusable_without_cli(self):
        items = [("C", 5), ("B", 0), ("A", 2)]
        self.assertEqual(list(inventory.select_below(items, 2)), [("B", 0)])
        self.assertEqual(list(inventory.select_below(items)), items)
