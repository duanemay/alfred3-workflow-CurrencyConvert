#!/bin/bash
# Build "Currency Converter.alfredworkflow" in this folder. Double-click it to install.
set -euo pipefail
cd "$(dirname "$0")"
out="Currency Converter.alfredworkflow"
rm -f "$out"
zip -qr "$out" info.plist ./*.png icons currency.py rates.py currencies.json update.sh
echo "Built $out"
