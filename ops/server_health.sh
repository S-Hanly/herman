#!/usr/bin/env bash
# Daily server check. No sudo, no model. Prints short lines and writes them to a file.
# Usage: server_health.sh [output-file]   (default: $HOME/notes/server-health.md)
set -u
OUT="${1:-$HOME/notes/server-health.md}"
mkdir -p "$(dirname "$OUT")"
{
  echo "# Server health: $(date -u '+%Y-%m-%d %H:%M UTC')"

  echo "## Disk"
  df -h / | tail -1
  use=$(df / | awk 'NR==2 {gsub("%","",$5); print $5}')
  if [ "${use:-0}" -gt 80 ]; then
    echo "Disk over 80%. Largest folders in home (hidden ones included):"
    du -sh "$HOME"/* "$HOME"/.[!.]* 2>/dev/null | sort -h | tail -5
  fi

  echo "## Memory"
  free -m | awk 'NR==2 {print "available_mb: " $7}'
  avail=$(free -m | awk 'NR==2 {print $7}')
  if [ "${avail:-0}" -lt 1000 ]; then
    echo "Warning: available memory under 1000 MB."
  fi

  echo "## Kiro Crew doctor"
  if command -v kirocrew >/dev/null 2>&1; then
    kirocrew doctor 2>&1 | tail -n 8
  else
    echo "kirocrew not on PATH; skipped."
  fi

  echo "## Updates (weekly on Mondays, count only)"
  if [ "$(date -u +%u)" = "1" ] && command -v apt >/dev/null 2>&1; then
    echo "upgradable: $(apt list --upgradable 2>/dev/null | grep -c upgradable)"
    [ -f /var/run/reboot-required ] && echo "reboot required"
  else
    echo "skipped today"
  fi
} > "$OUT"
cat "$OUT"
