#!/bin/sh
# Downloads the Unicode files tools/unicode.py reads into tools/data (about 11 MB,
# not committed). Another version: UNICODE=19.0.0 tools/download.sh
set -eu
cd "$(dirname "$0")"
UNICODE="${UNICODE:-18.0.0}"

mkdir -p data
curl -fsSL -o data/UnicodeData.txt "https://www.unicode.org/Public/$UNICODE/ucd/UnicodeData.txt"
curl -fsSL -o data/Unihan.zip "https://www.unicode.org/Public/$UNICODE/ucd/Unihan.zip"
unzip -o -q data/Unihan.zip Unihan_Readings.txt -d data
echo "$UNICODE" > data/VERSION
