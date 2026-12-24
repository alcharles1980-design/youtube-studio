#!/usr/bin/env bash
# verify_merges.sh [BASE] TIP: is every merge in that range sound (scripts/merge_main.py --verify)? Run by the pre-push hook, scripts/ship.sh and GitHub.
# THE JUDGE is origin main's copy of the tool when main has one, else TIP's: read out of git, never from a folder, so an edited or deleted copy
# judges nothing and a branch cannot judge itself once the tool is on main. The first line says which.
set -u
[ $# -eq 1 ] && set -- "" "$1"
base=${1:-}; tip=${2:?usage: verify_merges.sh [BASE] TIP}
die() { echo "merge check: $*" >&2; exit 1; }
has() { git ls-tree --name-only "$1" -- scripts/merge_main.py; }
rev=""
if git rev-parse -q --verify 'refs/remotes/origin/main^{commit}' >/dev/null; then
  t=$(has refs/remotes/origin/main) || die "git cannot list origin/main, so nothing was checked"
  [ -z "$t" ] || rev=refs/remotes/origin/main
fi
if [ -z "$rev" ]; then
  t=$(has "$tip") || die "git cannot list $tip, so nothing was checked"
  [ -z "$t" ] || rev=$tip
fi
[ -n "$rev" ] || { echo "merge check: neither main nor $tip has scripts/merge_main.py: the merges are NOT checked"; exit 0; }
d=$(mktemp -d) || die "no temporary folder, so nothing was checked"
trap 'rm -rf "$d"' EXIT
for f in merge_main.py agents.py; do git show "$rev:scripts/$f" > "$d/$f" || die "scripts/$f of $rev cannot be read, so nothing was checked"; done
echo "merge check: judged by the tool of $rev"
python3 "$d/merge_main.py" --verify ${base:+"$base"} "$tip"
