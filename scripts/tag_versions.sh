#!/usr/bin/env bash
# Creates the annotated tag vX.Y.Z for every commit that changed `version` in pyproject.toml, on the current branch.
# Existing tags are kept. Used by .github/workflows/tags.yml and by hand: bash scripts/tag_versions.sh && git push origin --tags
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git fetch -q --tags origin 2>/dev/null || true
prev=""
created=0
for c in $(git rev-list --reverse HEAD -- pyproject.toml); do
  v=$(git show "$c:pyproject.toml" | sed -n 's/^version = "\(.*\)"$/\1/p')
  if [ -z "$v" ] || [ "$v" = "$prev" ]; then continue; fi
  prev="$v"
  if git rev-parse -q --verify "refs/tags/v$v" >/dev/null; then continue; fi
  git tag -a "v$v" "$c" -m "$(git log -1 --format=%s "$c")"
  created=$((created + 1))
done
echo "$created new tags"
