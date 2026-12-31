#!/usr/bin/env bash
# Downloads the final release of anime-offline-database (4 July 2026) and checks it is the same file.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw
curl -fsSL -o data/raw/anime.jsonl.zst https://github.com/manami-project/anime-offline-database/releases/download/2026-27/anime-offline-database.jsonl.zst
echo "9ed7e3fd8f0f47b63d977e915a555b7f6e552a7a25a465773451dbccd9cb8e03  data/raw/anime.jsonl.zst" | sha256sum -c
