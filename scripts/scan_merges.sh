#!/usr/bin/env bash
# Secret scan of what this commit adds to main, merge commits included. The gitleaks ACTION in validate.yml reads with --no-merges, so a key added
# while settling a merge is in no commit it reads; --remerge-diff shows exactly that. On main itself: what the last merge brought in. No origin/main
# to compare with: the whole history. GITLEAKS_BIN is for the test; CI and the cloud suite download the pinned release and check its sum.
set -euo pipefail
V=8.24.3; SHA=9991e0b2903da4c8f6122b5c3186448b927a5da4deef1fe45271c3793f4ee29c
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
G=${GITLEAKS_BIN:-}
if [ -z "$G" ]; then
  curl -sSfL --retry 2 --max-time 120 -o "$T/gitleaks.tar.gz" "https://github.com/gitleaks/gitleaks/releases/download/v$V/gitleaks_${V}_linux_x64.tar.gz"
  echo "$SHA  $T/gitleaks.tar.gz" | sha256sum -c --quiet
  tar xzf "$T/gitleaks.tar.gz" -C "$T" gitleaks
  G=$T/gitleaks
fi
base=$(git merge-base refs/remotes/origin/main HEAD 2>/dev/null) || base=''
head=$(git rev-parse HEAD)      # by itself, so that a failing git stops here (FI-5: inside [ ] it read as "not main", and nothing was scanned)
[ "$base" != "$head" ] || base=$(git rev-parse -q --verify 'HEAD^1') || base=''
octo=$(git rev-list --min-parents=3 "${base:+$base..}HEAD" --)
[ -z "$octo" ] || { echo "scan_merges: a merge of three or more commits cannot be read ($octo): not scanned, so refused. If that merge is your newest commit and is not pushed, take it back (git reset --keep <merge>^1; it also drops every commit made after the merge) and merge one branch at a time" >&2; exit 1; }
"$G" git --no-banner --redact --log-opts="--text --remerge-diff ${base:+$base..}HEAD" .
