#!/usr/bin/env bash
# Downloads Swift's address gauntlet into data/external/ (git-ignored).
# Swift's licence says downloading means accepting it, so read it first:
#   https://github.com/Swift-SC/iso20022-address-structuring-resources/blob/main/LICENSE.txt
# then run: ACCEPT_SWIFT_LICENSE=1 scripts/fetch-gauntlet.sh
set -euo pipefail
if [[ "${ACCEPT_SWIFT_LICENSE:-}" != "1" ]]; then
  echo "Read the Swift resource licence, then rerun with ACCEPT_SWIFT_LICENSE=1" >&2
  exit 1
fi
cd "$(dirname "$0")/.."
mkdir -p data/external
base=https://raw.githubusercontent.com/Swift-SC/iso20022-address-structuring-resources/main
curl -fsSL "$base/input/addresses_gauntlet.csv" -o data/external/addresses_gauntlet.csv
curl -fsSL "$base/LICENSE.txt" -o data/external/SWIFT-LICENSE.txt
wc -l data/external/addresses_gauntlet.csv
