#!/usr/bin/python3
"""Rebuild currencies.json from Coinbase's public lists (no API key needed).

Run this when a currency you want is missing.
"""

import json
from pathlib import Path

from rates import fetch

FIAT_URL = "https://api.coinbase.com/v2/currencies"
CRYPTO_URL = "https://api.coinbase.com/v2/currencies/crypto"
# Listed first, so "pound" finds the British one before the Egyptian one.
MAJOR = ["USD", "EUR", "JPY", "GBP", "CNY", "CAD", "AUD", "CHF"]
RATES_URL = "https://api.coinbase.com/v2/exchange-rates?currency=USD"


def main():
    rated = fetch(RATES_URL)["rates"]
    currencies = {}
    # Coinbase lists crypto in order of importance; keep that order.
    for coin in sorted(fetch(CRYPTO_URL), key=lambda c: c["sort_index"]):
        currencies[coin["code"]] = {"symbol": coin["code"], "name": coin["name"], "type": "crypto"}
    for money in fetch(FIAT_URL):
        currencies[money["id"]] = {"symbol": money["id"], "name": money["name"], "type": "fiat"}
    known = [c for symbol, c in currencies.items() if symbol in rated]
    # Major money, other money, then crypto. The sort is stable.
    known.sort(key=lambda c: MAJOR.index(c["symbol"]) if c["symbol"] in MAJOR
               else len(MAJOR) + (c["type"] == "crypto"))
    unnamed = sorted(set(rated) - set(currencies))
    Path(__file__).with_name("currencies.json").write_text(
        json.dumps(known, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Wrote %d currencies. Rated but unnamed, so left out: %s" % (len(known), " ".join(unnamed)))


if __name__ == "__main__":
    main()
