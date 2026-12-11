#!/usr/bin/env bash
# Commit the bot's generated files and push, retrying if someone else pushed meanwhile.
# Usage: save.sh <label> [paths to commit...]   (default: reports data docs)
set -u
git config user.name "finance-heartbeat[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
label=$1; shift
[ $# -eq 0 ] && set -- reports data docs
git add -A -- "$@"
git diff --cached --quiet && { echo "nothing to save"; exit 0; }
# [CI Skip]: these commits only hold bot state and reports, so Cloudflare Pages must not build (500 builds/month on the free plan)
git commit -q -m "heartbeat ($label): $(date -u +'%Y-%m-%d %H:%M UTC') [CI Skip]"
# drop everything that wasn't committed (e.g. the AI run's unpublished numbers) so the rebase below can't trip on it
git reset -q --hard && git clean -fdq -- reports docs data
for i in 1 2 3 4 5; do
  git pull -q --rebase -X theirs --autostash && git push -q && { echo "saved ($label)"; exit 0; }
  git rebase --abort 2>/dev/null || true
  sleep $((i * 10))
done
exit 1
