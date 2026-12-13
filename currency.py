#!/usr/bin/python3
"""Currency Converter for Alfred.

    currency.py convert [text]       Script Filter: "12.5 btc", "100 yen", "eth"
    currency.py list-add [text]      Script Filter: currencies to add
    currency.py list-remove [text]   Script Filter: currencies shown now
    currency.py list-base [text]     Script Filter: every currency
    currency.py add|remove|base SYMBOL
"""

import json
import os
import re
import sys
import time
import unicodedata
from pathlib import Path

from rates import usd_rates

HERE = Path(__file__).parent
DEFAULTS = {
    "base": "USD",
    "units": ["USD", "JPY", "EUR", "BTC", "ETH", "CAD", "KRW", "LTC", "XRP", "SHIB", "DOGE"],
}
SIGNS = {"$": "usd", "¥": "jpy", "￥": "jpy", "£": "gbp", "€": "eur", "₩": "krw", "₿": "btc"}
MAX_RESULTS = 50


def fold(text):
    """Lower-case and strip accents, so "krona" finds "Króna"."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold().strip()


def load_currencies():
    return json.loads((HERE / "currencies.json").read_text(encoding="utf-8"))


def settings_file():
    return Path(os.environ["alfred_workflow_data"]) / "settings.json"


def load_settings():
    path = settings_file()
    if not path.is_file():
        return dict(DEFAULTS, units=list(DEFAULTS["units"]))
    return json.loads(path.read_text(encoding="utf-8"))


def save_settings(settings):
    path = settings_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(settings, indent=1), encoding="utf-8")
    temp.replace(path)


def match_rank(currency, query):
    """How well a currency matches: lower is better, None is no match."""
    symbol, name = fold(currency["symbol"]), fold(currency["name"])
    if query == symbol:
        return 0
    if query == name:
        return 1
    if symbol.startswith(query):
        return 2
    if re.search(r"(?<!\w)" + re.escape(query), name):
        return 3
    if query in symbol or query in name:
        return 4
    words = query.split()
    if len(words) > 1 and all(word in symbol + " " + name for word in words):
        return 5
    return None


def search(currencies, text, units):
    """Matching currencies, best first. Ties put the ones in your list first,
    then keep the order of currencies.json (major money, other money, crypto)."""
    query = fold(text)
    if not query:
        return list(currencies)
    ranked = [
        (match_rank(c, query), c["symbol"] not in units, position, c)
        for position, c in enumerate(currencies)
    ]
    ranked = [entry for entry in ranked if entry[0] is not None]
    return [entry[3] for entry in sorted(ranked, key=lambda entry: entry[:3])]


def parse(text):
    """Split "12.5 btc", "$1,000" or "btc 2" into (amount, currency text)."""
    for sign, symbol in SIGNS.items():
        text = text.replace(sign, " %s " % symbol)
    number = re.search(r"(?<![\w.])(\d[\d,]*\.?\d*|\.\d+)", text)
    if not number:
        return 1.0, text.strip()
    rest = text[:number.start()] + " " + text[number.end():]
    return float(number.group().replace(",", "")), " ".join(rest.split())


def format_amount(value, currency):
    """Cents for regular money; enough digits to be useful for crypto."""
    if currency["type"] == "fiat" and abs(value) >= 0.01:
        return "{:,.2f}".format(value)
    return format_rate(value)


def format_rate(value):
    """About five significant digits, and never an exponent."""
    if abs(value) >= 1000:
        return "{:,.2f}".format(value)
    if value == 0:
        return "0"
    digits = max(4, 4 - int("{:e}".format(value).split("e")[1]))  # 5 significant digits
    return "{:,.{}f}".format(value, digits).rstrip("0").rstrip(".")


def icon(symbol):
    path = "icons/%s.png" % symbol
    return {"path": path if (HERE / path).is_file() else "icon.png"}


def message(title, subtitle=""):
    return [{"title": title, "subtitle": subtitle, "valid": False}]


def list_items(currencies, already_added=()):
    items = []
    for currency in currencies[:MAX_RESULTS]:
        symbol = currency["symbol"]
        item = {"title": currency["name"], "subtitle": symbol, "arg": symbol, "icon": icon(symbol)}
        if symbol in already_added:
            item.update(subtitle=symbol + "  ·  already in your list", valid=False)
        items.append(item)
    return items or message("No matching currency")


def convert(text):
    currencies = load_currencies()
    by_symbol = {c["symbol"]: c for c in currencies}
    settings = load_settings()
    amount, wanted = parse(text)
    if wanted:
        matches = search(currencies, wanted, settings["units"])
        if not matches:
            return message('No currency matches "%s"' % wanted, "Try a symbol or a name, such as JPY or Japan")
        base = matches[0]
    else:
        base = by_symbol[settings["base"]]

    try:
        rates, fetched_at = usd_rates()
    except (OSError, ValueError, KeyError):
        return message("Couldn't get rates from Coinbase", "Check your internet connection")

    if base["symbol"] not in rates:
        return message("No rate for %s right now" % base["name"])
    as_of = time.strftime("%b %d %H:%M", time.localtime(fetched_at))
    items = []
    for symbol in settings["units"]:
        target = by_symbol.get(symbol)
        if symbol == base["symbol"] or not target or symbol not in rates:
            continue
        rate = rates[symbol] / rates[base["symbol"]]
        result = format_amount(amount * rate, target)
        items.append({
            "title": "%s %s" % (result, symbol),
            "subtitle": "%s %s (%s)  ·  1 %s = %s %s  ·  %s" % (
                "{:,.10g}".format(amount), base["symbol"], base["name"],
                symbol, format_rate(1 / rate), base["symbol"], as_of),
            "arg": result.replace(",", ""),
            "icon": icon(symbol),
        })
    return items or message("Nothing to convert to", "Use cy-add to add currencies")


def main():
    command = sys.argv[1]
    text = " ".join(sys.argv[2:]).strip()

    if command in ("add", "remove", "base"):
        if text not in {c["symbol"] for c in load_currencies()}:
            sys.exit("Unknown currency: " + text)
        settings = load_settings()
        if command == "base":
            settings["base"] = text
        else:
            settings["units"] = [u for u in settings["units"] if u != text]
            if command == "add":
                settings["units"].append(text)
        save_settings(settings)
        return

    if command == "convert":
        items = convert(text)
    else:
        units = load_settings()["units"]
        currencies = load_currencies()
        already_added = ()
        if command == "list-add":
            already_added = units
            if not text:  # nothing typed: only offer what can be added
                currencies = [c for c in currencies if c["symbol"] not in units]
        elif command == "list-remove":
            currencies = [c for c in currencies if c["symbol"] in units]
        elif command != "list-base":
            sys.exit("Unknown command: " + command)
        items = list_items(search(currencies, text, units), already_added)
    print(json.dumps({"items": items}))


if __name__ == "__main__":
    main()
