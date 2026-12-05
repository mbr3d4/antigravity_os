#!/bin/bash
# Crontab: 0 8 * * 1 cd /path && bash .agent/jobs/weekly_maintenance.sh
set -e
WORKSPACE="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$WORKSPACE"

echo "=== [$(date)] Antigravity Weekly Maintenance ==="
python3 .agent/hooks/index_postmortems.py
python3 .agent/scripts/ki_freshness_check.py
python3 .agent/scripts/sre_housekeeping.py
python3 .agent/scripts/watchdog.py .
python3 .agent/scripts/migrate_schema.py
echo "=== Done ==="
