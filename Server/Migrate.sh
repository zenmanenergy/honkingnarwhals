#!/usr/bin/env bash
# Brings the database up to date. deploy.sh calls this. Runs as root, which logs in to MySQL without a password.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

DB="$(sed -n 's/^DATABASE_NAME=//p' .env | tail -n 1 | tr -d "\"' \r")"
if [[ ! "$DB" =~ ^[A-Za-z0-9_]+$ ]]; then
	echo "DATABASE_NAME is missing or odd in Server/.env." >&2
	exit 1
fi

mysql "$DB" < schema.sql
mysql "$DB" -e "CREATE TABLE IF NOT EXISTS schemaMigrations (name VARCHAR(200) NOT NULL PRIMARY KEY, appliedAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()))"

shopt -s nullglob
for file in migrations/*.sql; do
	name="$(basename "$file")"
	if [[ ! "$name" =~ ^[A-Za-z0-9_.-]+$ ]]; then
		echo "Bad migration file name: $name" >&2
		exit 1
	fi
	done_before="$(mysql -N "$DB" -e "SELECT COUNT(*) FROM schemaMigrations WHERE name = '$name'")"
	if [ "$done_before" = "0" ]; then
		echo "Applying $name"
		mysql "$DB" < "$file"
		mysql "$DB" -e "INSERT INTO schemaMigrations (name) VALUES ('$name')"
	fi
done
