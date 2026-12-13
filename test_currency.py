"""Run with: python3 -m unittest. Uses made-up rates, not the network."""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).parent
RATES = {"USD": "1", "JPY": "160", "EUR": "0.9", "GBP": "0.8", "BTC": "0.00002",
         "ETH": "0.0005", "SHIB": "300000", "JPYC": "0"}


class CurrencyTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.source = root / "source.json"
        self.source.write_text(json.dumps({"data": {"rates": RATES}}))
        self.cache = root / "new cache"
        self.env = dict(os.environ, RATES_URL=self.source.as_uri(),
                        alfred_workflow_cache=str(self.cache),
                        alfred_workflow_data=str(root / "new data"))

    def run_command(self, *args, check=True):
        return subprocess.run([sys.executable, "currency.py", *args], cwd=HERE, env=self.env, check=check,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")

    def items(self, *args):
        return json.loads(self.run_command(*args).stdout)["items"]

    def symbols(self, *args):
        return [item["subtitle"].split()[0] for item in self.items(*args)]

    def converted(self, text):
        return {i["title"].split()[1]: i["arg"] for i in self.items("convert", text)}

    def test_exact_symbol_is_first_even_when_already_added(self):
        for symbol in ("BTC", "JPY", "jpy", "ETH"):
            first = self.items("list-add", symbol)[0]
            self.assertEqual(first["subtitle"], symbol.upper() + "  ·  already in your list")
            self.assertFalse(first["valid"])

    def test_name_search(self):
        self.assertEqual(self.symbols("list-add", "Japan")[0], "JPY")
        self.assertEqual(self.symbols("list-add", "japanese yen")[0], "JPY")
        self.assertEqual(self.symbols("list-add", "pound")[0], "GBP")
        self.assertEqual(self.symbols("list-base", "bitcoin")[0], "BTC")

    def test_no_match(self):
        self.assertEqual(self.items("list-add", "zzzzzz")[0]["title"], "No matching currency")
        self.assertIn("zzzzzz", self.items("convert", "5 zzzzzz")[0]["title"])

    def test_every_symbol_finds_itself_first(self):
        sys.path.insert(0, str(HERE))
        import currency
        currencies = currency.load_currencies()
        for c in currencies:
            self.assertEqual(currency.search(currencies, c["symbol"], [])[0], c)

    def test_convert_amounts(self):
        self.assertEqual(self.converted("2.5 usd")["JPY"], "400.00")
        self.assertEqual(self.converted("$1,000")["JPY"], "160000.00")
        self.assertEqual(self.converted("2btc")["USD"], "100000.00")
        self.assertEqual(self.converted("btc 2")["USD"], "100000.00")
        self.assertEqual(self.converted("320 yen")["USD"], "2.00")
        self.assertEqual(self.converted("1 usd")["BTC"], "0.00002")
        self.assertEqual(self.converted("1 shib")["USD"], "0.0000033333")

    def test_empty_uses_base_currency(self):
        self.assertEqual(self.converted("")["JPY"], "160.00")
        self.run_command("base", "EUR")
        self.assertEqual(self.converted("")["USD"], "1.11")

    def test_add_and_remove(self):
        self.assertNotIn("GBP", self.converted("1 usd"))
        self.run_command("add", "GBP")
        self.run_command("add", "GBP")
        self.assertEqual(self.symbols("list-remove").count("GBP"), 1)
        self.assertEqual(self.converted("1 usd")["GBP"], "0.80")
        self.run_command("remove", "GBP")
        self.assertNotIn("GBP", self.converted("1 usd"))
        self.assertNotEqual(self.run_command("add", "NOPE", check=False).returncode, 0)

    def test_offline_uses_last_rates(self):
        self.assertEqual(self.converted("1 usd")["JPY"], "160.00")
        cache = self.cache / "rates.json"
        saved = json.loads(cache.read_text())
        saved["fetched_at"] = time.time() - 86400
        cache.write_text(json.dumps(saved))
        self.source.unlink()
        self.assertEqual(self.converted("1 usd")["JPY"], "160.00")

    def test_offline_with_no_saved_rates(self):
        self.source.unlink()
        self.assertEqual(self.items("convert", "1 usd")[0]["title"], "Couldn't get rates from Coinbase")


if __name__ == "__main__":
    unittest.main()
