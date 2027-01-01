#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
{
    printf '%s\n' 'https://www.davlgd.fr/'
    find src -type f -name '*.html' ! -name 'index.html' ! -name 'index.template.html' \
        | LC_ALL=C sort | sed 's|^src/|https://www.davlgd.fr/|'
} > src/sitemap.txt
