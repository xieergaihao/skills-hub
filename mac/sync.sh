#!/bin/bash
# Pull the hub and relink skills for Gemini CLI. Runs weekly via launchd, safe to run by hand.
set -euo pipefail
HUB="${SKILLS_HUB:-$HOME/skills-hub}"
cd "$HUB"
git pull --ff-only --quiet
if command -v gemini >/dev/null; then
  gemini skills link "$HUB/skills" >/dev/null
fi
echo "$(date '+%F %T') synced $(git rev-parse --short HEAD)" >> "$HUB/.sync.log"
