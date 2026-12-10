#!/usr/bin/env bash
# Commit the bot's generated files and push, retrying if someone else pushed meanwhile.
set -u
git config user.name "finance-heartbeat[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A reports data docs
git diff --cached --quiet && { echo "nothing to save"; exit 0; }
git commit -q -m "heartbeat ($1): $(date -u +'%Y-%m-%d %H:%M UTC')"
for i in 1 2 3 4 5; do
  git pull -q --rebase -X theirs --autostash && git push -q && { echo "saved ($1)"; exit 0; }
  git rebase --abort 2>/dev/null || true
  sleep $((i * 10))
done
exit 1
