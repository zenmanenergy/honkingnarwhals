#!/usr/bin/env bash
# Run on the server:  ./deploy.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

# Pull first, then start over so that a newly pulled copy of this script is the one that runs.
if [ -z "${PULLED:-}" ]; then
	echo "== Pull =="
	# npm install can rewrite the lock file here, which would block the pull.
	git checkout --quiet -- Client/package-lock.json 2>/dev/null || true
	git pull --ff-only
	PULLED=1 exec bash "$PWD/$(basename "$0")" "$@"
fi

if [ ! -f Server/.env ]; then
	echo "Server/.env is missing. See docs/SETUP.md." >&2
	exit 1
fi

# The folder name is the service name: honkingnarwhals is live, honkingnarwhals-dev is dev.
SERVICE="$(basename "$PWD")"

echo "== Server =="
[ -d Server/venv ] || python3 -m venv Server/venv
Server/venv/bin/pip install --quiet -r Server/requirements.txt

echo "== Client =="
cd Client
npm install --no-audit --no-fund
npm run build
cd ..

echo "== Database =="
bash Server/Migrate.sh

# Chat photos need a bigger upload limit than the first nginx set up allowed.
SITE="$(grep -l "root $PWD/Client/build" /etc/nginx/sites-enabled/* 2>/dev/null | head -n 1 || true)"
if [ -n "$SITE" ]; then
	SITE="$(readlink -f "$SITE")"
	if grep -q 'client_max_body_size 64k;' "$SITE"; then
		echo "== nginx =="
		sed -i 's/client_max_body_size 64k;/client_max_body_size 1m;/' "$SITE"
		nginx -t && systemctl reload nginx
	fi
fi

echo "== Restart =="
if ! systemctl cat "$SERVICE" >/dev/null 2>&1; then
	echo "Built, but the $SERVICE service is not installed. See docs/DEV-SETUP.md (dev) or docs/SETUP.md (live)." >&2
	exit 1
fi
systemctl restart "$SERVICE"
sleep 2
systemctl is-active --quiet "$SERVICE" || { journalctl -u "$SERVICE" -n 30 --no-pager; exit 1; }
echo "Deployed $SERVICE."
