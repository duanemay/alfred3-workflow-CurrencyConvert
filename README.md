# Currency Converter for Alfred

Converts between about 150 regular currencies and the cryptocurrencies Coinbase lists. No API key or account is needed.

This is a fork of [jin5354/alfred3-workflow-CurrencyConvert](https://github.com/jin5354/alfred3-workflow-CurrencyConvert).

## Use

| Type | To |
|---|---|
| `cy` | See what one unit of your base currency is worth |
| `cy 12.5 btc`, `cy 100 yen`, `cy $20` | Convert an amount. Press Enter to copy the result. |
| `cy-add japan` | Add a currency to your list, by symbol or name |
| `cy-remove` | Remove a currency from your list |
| `cy-base` | Change the base currency |

An exact symbol match is always listed first. Currencies already in your list still show up in `cy-add`, marked as such.

## Install

Needs Alfred with the Powerpack, and `/usr/bin/python3`, which comes with Apple's Command Line Tools (`xcode-select --install`).

```bash
./build.sh
open "Currency Converter.alfredworkflow"
```

## Rates

Rates come from Coinbase's public exchange rates endpoint. They are kept for five minutes. With no connection, the last rates are used, and each result shows when its rates were fetched.

To pick up newly listed currencies, run `python3 update_currencies.py` and rebuild.

## Test

```bash
python3 -m unittest
```

## Changes in 3.0

- Uses Coinbase instead of CryptoCompare, which now requires an API key.
- Drops the thousands of small coins that Coinbase has no rate for.
- Searches names as well as symbols, and puts exact matches first.
- Accepts decimal amounts, such as `12.5 btc`.
- Saves your currency list in Alfred's workflow data folder, so updates no longer reset it.
- Runs on Python instead of Ruby.

## License

MIT

## Updates

The workflow updates itself. Once a day, when you use it, it checks this repo's latest GitHub release. If there is a newer version it downloads it and Alfred asks whether to update; your hotkeys and settings are kept. To turn this off, add a workflow variable `AUTO_UPDATE` set to `0`.

Every change pushed to `master` is released automatically as the next patch version (Actions > Release). Run that workflow by hand for a minor or major version.
