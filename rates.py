"""Exchange rates from Coinbase's public API. No account or API key needed."""

import json
import os
import time
import urllib.request
from pathlib import Path

RATES_URL = os.environ.get(
    "RATES_URL", "https://api.coinbase.com/v2/exchange-rates?currency=USD")
MAX_AGE_SECONDS = 300


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "alfred-currency-converter"})
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.load(response)["data"]


def usd_rates():
    """Return (rates, fetched_at), where rates[x] is how much x one US dollar buys.

    One download covers every pair, so it is cached for five minutes. If
    Coinbase can't be reached, the last download is used, however old it is.
    """
    cache = Path(os.environ["alfred_workflow_cache"]) / "rates.json"
    saved = None
    try:
        saved = json.loads(cache.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    if saved and 0 <= time.time() - saved["fetched_at"] < MAX_AGE_SECONDS:
        return saved["rates"], saved["fetched_at"]
    try:
        raw = fetch(RATES_URL)["rates"]
    except (OSError, ValueError, KeyError):
        if saved:
            return saved["rates"], saved["fetched_at"]
        raise
    rates = {symbol: float(value) for symbol, value in raw.items() if float(value) > 0}
    fetched_at = time.time()
    cache.parent.mkdir(parents=True, exist_ok=True)
    temp = cache.with_suffix(".%d.tmp" % os.getpid())
    temp.write_text(json.dumps({"fetched_at": fetched_at, "rates": rates}), encoding="utf-8")
    temp.replace(cache)
    return rates, fetched_at
