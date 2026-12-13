# alfred3-workflow-CurrencyConvert

This alfred3 workflow can convert prices of fiat and crypto currencies conveniently.

## features

1. Support 30+ fiat currency units
2. Support 8600+ of cryptocurrencies

## screenshots

Tap 'cy' to see the latest exchange rate of your base unit. Enter to send the exchange rate to the clipboard.

![screenshots1](screenshots/ss1.png)

Tap 'cy', 'cy ccc',  or 'cy Xccc' where X is an amount and ccc is a currency code.
e.g. 'cy BTC' or 'cy 12BTC' to see the value of Xccc in other currencies. 
Press Enter ↵  to copy the amount to the clipboard.

![screenshots2](screenshots/ss2.png)

Tap 'cy-add' or 'cy-remove' to customize displayed currency units. You can also search for a currency to add by typing part of the name after 'cy-add'. e.g. 'cy-add mx'.

![screenshots3](screenshots/ss3.png)

Tap 'cy-base' to set base unit.

## todo

1. ~~add support for crypto and non-crypto currencies.~~
2. ~~support different base, with no value (assume 1)~~
3. Use fixer.io for fiat to fiat; and use cryptocompare.com for crypto to crypto and fiat to crypto
4. Use short lived local cache for subsequent same currency pair conversions.
4. Add command to update supported currency info and images.

## license

MIT