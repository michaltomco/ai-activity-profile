#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export GIT_TERMINAL_PROMPT=0

# DNS may still be coming up after boot or resume.
retry_git() {
    local delay
    for delay in 10 30; do
        git "$@" && return 0
        echo "git $1 failed, retrying in ${delay}s" >&2
        sleep "$delay"
    done
    git "$@"
}

# Only publish from the dashboard's main branch.
test "$(git branch --show-current)" = main
retry_git pull --ff-only origin main
git diff --quiet HEAD -- usage.json
git diff --cached --quiet

snapshot=$(mktemp)
trap 'rm -f "$snapshot"' EXIT
python3 collect.py --remote contabo > "$snapshot"
python3 - "$snapshot" <<'PY'
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text())
if not data["daily"] or data["sources"] != ["desktop", "contabo"]:
    raise SystemExit("Incomplete activity snapshot")
PY
cp "$snapshot" usage.json
git add -- usage.json
git commit -m "Refresh daily AI activity" -- usage.json
retry_git push origin main
