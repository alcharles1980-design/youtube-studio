# The ONE shell reader of .githooks/secret-patterns.txt (source this file; it prints nothing and runs nothing). One pattern per line, no
# comments, no blank lines (a comment line would be a pattern). Used by the git hooks, the Claude hooks, scripts/package_skill.sh.
# A bad pattern makes grep exit 2, which a bare `if grep -Eqf` reads as "no match", and the scan is silently off (15 Dec 2026 review).
# So every reader goes through these functions and FAILS CLOSED:
#   secret_scan      reads stdin.  Returns 0 = a secret-shaped string is there, 1 = clean, 2 = the list is missing, empty or broken (treat as BLOCK)
#   secret_scan_dir DIR   the same, over every file under DIR
#   secret_list_ok   0 when the list can be used; otherwise prints one plain line to stderr and returns 1
#   secret_mask      reads stdin, writes it with secret-shaped strings replaced by [masked]; when the list is unusable it masks every 32+ character run
SECRET_PATTERNS_FILE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/secret-patterns.txt"      # always the file beside this one: no environment variable can point the scan at another list
secret_list_ok() {
  [ -s "$SECRET_PATTERNS_FILE" ] || { echo "secret patterns: $SECRET_PATTERNS_FILE is missing or empty, so secrets cannot be checked. Restore it: git checkout -- .githooks/secret-patterns.txt" >&2; return 1; }
  # Damaged counts as unusable: Windows line ends, a last line without its end, or a list cut short (the canary has the LAST pattern's shape).
  local canary='"Bea''rer aaaaaaaaaaaaaaaaaaaaaaaa"'
  { ! LC_ALL=C grep -q $'\r' "$SECRET_PATTERNS_FILE" && [ -z "$(tail -c 1 "$SECRET_PATTERNS_FILE")" ]; } || { echo "secret patterns: $SECRET_PATTERNS_FILE has Windows line ends or is cut short, so secrets cannot be checked. Restore it: git checkout -- .githooks/secret-patterns.txt" >&2; return 1; }
  LC_ALL=C grep -Eqf "$SECRET_PATTERNS_FILE" /dev/null 2>/dev/null; [ $? -le 1 ] || { echo "secret patterns: $SECRET_PATTERNS_FILE has a pattern grep cannot read, so secrets cannot be checked. Find it: while read -r l; do echo x | grep -E -e \"\$l\" >/dev/null 2>&1; [ \$? = 2 ] && echo \"\$l\"; done < $SECRET_PATTERNS_FILE" >&2; return 1; }
  printf '%s\n' "$canary" | LC_ALL=C grep -Eqf "$SECRET_PATTERNS_FILE" || { echo "secret patterns: $SECRET_PATTERNS_FILE no longer matches its own last shape (cut short?), so secrets cannot be checked. Restore it: git checkout -- .githooks/secret-patterns.txt" >&2; return 1; }
}
secret_scan() {
  secret_list_ok || return 2
  LC_ALL=C grep -a -Eqf "$SECRET_PATTERNS_FILE"; local rc=$?
  [ $rc -le 1 ] && return $rc
  return 2
}
secret_scan_dir() {
  secret_list_ok || return 2
  LC_ALL=C grep -a -Eqf "$SECRET_PATTERNS_FILE" -r "$1"; local rc=$?
  [ $rc -le 1 ] && return $rc
  return 2
}
secret_mask() {
  local re
  if secret_list_ok 2>/dev/null; then
    re=$(paste -sd'|' "$SECRET_PATTERNS_FILE")
    LC_ALL=C sed -E -e "s#($re)#[masked]#g" || LC_ALL=C sed -E -e 's#[A-Za-z0-9_+/=.-]{32,}#[masked]#g'
  else LC_ALL=C sed -E -e 's#[A-Za-z0-9_+/=.-]{32,}#[masked]#g'; fi
}
