#!/usr/bin/env bash
# Publish generated site files to the `live` branch, which the site serves through functions/_middleware.js.
# The branch is always ONE commit (replaced each time, no history), so the repo doesn't grow and no Pages build runs.
# Each run starts from the branch's current files and replaces only the paths it was given, so the data and AI
# workflows can't overwrite each other; --force-with-lease + retry handles two runs publishing at once.
# Usage: publish-live.sh <label> <paths relative to docs/...>
set -u
label=$1; shift
# git add fails for ALL paths if one is missing, so leave out files this run didn't produce
keep=(); for f in "$@"; do [ -e "docs/$f" ] && keep+=("$f") || echo "live: $f not there, skipped"; done; set -- "${keep[@]}"
if [ -n "${GITHUB_ACTIONS:-}" ]; then
  git config user.name "finance-heartbeat[bot]"
  git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
fi
GITDIR=$(git rev-parse --absolute-git-dir)
for i in 1 2 3 4 5 6; do
  old=""
  git fetch -q --depth=1 origin +refs/heads/live:refs/remotes/origin/live 2>/dev/null && old=$(git rev-parse refs/remotes/origin/live)
  export GIT_INDEX_FILE="$GITDIR/live-index"
  rm -f "$GIT_INDEX_FILE"
  if [ -n "$old" ]; then git read-tree "$old"; else git read-tree --empty; fi
  (cd docs && git --git-dir="$GITDIR" --work-tree=. add -A -- "$@")
  tree=$(git write-tree)
  unset GIT_INDEX_FILE
  if [ -n "$old" ] && [ "$tree" = "$(git rev-parse "$old^{tree}")" ]; then echo "live: nothing new"; exit 0; fi
  commit=$(echo "live ($label): $(date -u +'%Y-%m-%d %H:%M UTC')" | git commit-tree "$tree")
  git push -q --force-with-lease="refs/heads/live:$old" origin "$commit:refs/heads/live" && { echo "published to live ($label)"; exit 0; }
  sleep $((i * 5))
done
exit 1
