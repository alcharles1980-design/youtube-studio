#!/usr/bin/env bash
# verify_merges.sh [BASE] TIP: is every merge in that range sound (scripts/merge_main.py --verify)? Run by the pre-push hook, scripts/ship.sh and GitHub.
# THE TOOL that judges (merge_main.py and agents.py) is origin main's copy when main has one, else TIP's: read out of git, never from a folder, so an
# edited or deleted copy of the tool judges nothing. THIS script is the folder's (on GitHub the branch's) own copy: a branch that commits another one
# passes the hook, ship's call and GitHub's step, and only ship.sh's list of changed checks shows it. The first line of the output says which tool judged.
set -u
[ $# -eq 1 ] && set -- "" "$1"
base=${1:-}; tip=${2:?usage: verify_merges.sh [BASE] TIP}
die() { echo "merge check: $*" >&2; exit 1; }
has() { git ls-tree --name-only "$1" -- scripts/merge_main.py; }
rev=""
name=""
main=$(git rev-parse -q --verify 'refs/remotes/origin/main^{commit}'); case $? in 0) ;; 1) main="" ;; *) die "git cannot read origin/main, so nothing was checked" ;; esac
if [ -n "$main" ]; then      # one reading of the moving ref: the listing and both files come from this commit
  t=$(has "$main") || die "git cannot list origin/main, so nothing was checked"
  [ -z "$t" ] || { rev=$main; name="refs/remotes/origin/main at ${main:0:12}"; }
fi
if [ -z "$rev" ]; then
  t=$(has "$tip") || die "git cannot list $tip, so nothing was checked"
  [ -z "$t" ] || { rev=$tip; name=$tip; }
fi
[ -n "$rev" ] || { echo "merge check: neither main nor $tip has scripts/merge_main.py: the merges are NOT checked"; exit 0; }
d=$(mktemp -d) || die "no temporary folder, so nothing was checked"
trap 'rm -rf "$d"' EXIT
for f in merge_main.py agents.py; do git show "$rev:scripts/$f" > "$d/$f" || die "scripts/$f of $rev cannot be read, so nothing was checked"; done
echo "merge check: judged by the tool of $name"
python3 "$d/merge_main.py" --verify ${base:+"$base"} "$tip"
