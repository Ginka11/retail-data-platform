#!/usr/bin/env bash
# Use a local MySQL credentials file or let the client prompt for a password.
set -eu
umask 077
dest="retail_$(date -u +%Y%m%dT%H%M%SZ).sql"
tmp=$(mktemp ./retail.XXXXXX)
trap 'rm -f "$tmp"' EXIT
mysqldump --single-transaction --no-tablespaces \
    -h "${MYSQL_HOST:-localhost}" -P "${MYSQL_PORT:-3306}" \
    -u "${MYSQL_USER:-etl_user}" -p retail_demo sales_data > "$tmp"
mv "$tmp" "$dest"
printf 'Saved %s\n' "$dest"
