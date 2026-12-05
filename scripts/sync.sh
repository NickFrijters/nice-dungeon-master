#!/usr/bin/env bash
# sync.sh — bring this computer fully up to date: the code AND the game /dm:dnd runs.
#
#   bash scripts/sync.sh
#
# Pulling the code alone is not enough: /dm:dnd runs the installed plugin, a copy
# in Claude Code's plugin cache (~/.claude/plugins), which a git pull does not
# touch. A playtest (5 December 2026) was played on an old version that way.
# So this script:
#   1. pulls the latest main into this working copy (fast-forward only);
#   2. refreshes the marketplace and updates the installed plugin
#      (claude plugin marketplace update / claude plugin update);
#   3. compares the installed version with this working copy and says plainly
#      whether they match.
# Restart Claude Code (or type /reload-plugins) afterwards so the new version loads.

REPO="$(cd "$(dirname "$0")/.." && pwd)"
MARKET="nice-dungeon-master"
PLUGIN="dm@$MARKET"
cd "$REPO" || exit 1

echo "1/3  Pulling the latest code..."
if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
  echo "     This copy has local changes; not pulling. (Commit or stash them first.)"
else
  git pull --ff-only origin main || echo "     The pull failed; continuing with the plugin update."
fi
WANT="$(tr -d '[:space:]' < VERSION)"

echo "2/3  Updating the installed game (plugin $PLUGIN)..."
if ! command -v claude >/dev/null 2>&1; then
  echo "     The 'claude' command was not found, so the plugin was NOT updated."
  echo "     In Claude Code type:  /plugin update $PLUGIN   and then  /reload-plugins"
  exit 1
fi
claude plugin marketplace update "$MARKET" || echo "     (could not refresh the marketplace; trying the update anyway)"
claude plugin update "$PLUGIN"

echo "3/3  Checking the installed version..."
# The installed copy lives in the plugin cache; its newest VERSION file is the one in use.
CACHE="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/cache/$MARKET/dm"
HAVE=""
if [[ -d "$CACHE" ]]; then
  for f in "$CACHE"/*/VERSION; do
    [[ -f "$f" ]] || continue
    v="$(tr -d '[:space:]' < "$f")"
    if [[ -z "$HAVE" ]] || [[ "$(printf '%s\n%s\n' "$HAVE" "$v" | sort -V | tail -1)" == "$v" ]]; then HAVE="$v"; fi
  done
fi
if [[ -z "$HAVE" ]]; then
  echo "     Could not find the installed copy to check; the start screen will warn if it is old."
elif [[ "$HAVE" == "$WANT" ]]; then
  echo "     Up to date: the game is version $HAVE. Restart Claude Code (or /reload-plugins) to load it."
else
  echo "     WARNING: the installed game is version $HAVE, this copy is $WANT."
  echo "     Merged changes reach the plugin once they are on GitHub main; run this again after that."
  exit 1
fi
