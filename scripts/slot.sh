#!/usr/bin/env bash
# slot.sh <command...>: run a local command in one of 2 slots shared by every agent on this 2-CPU box (main chat, 23 Dec 2026).
# Why: 15 agents each starting tests and generators at once put the load at 13 and made every command about 6x slower. Queued, each runs at full speed.
# Waits for a free slot (prints how long it waited), then runs the command under `timeout ${SLOT_TIMEOUT:-900}` so a hung command cannot hold a slot.
# Use it for: test files, generators (state.py write, rules.py build, learn.py, evals.py), ship preflight, any local ffmpeg / OCR / speech model run.
# Not for: git push (seconds), reading files, Hugging Face or GitHub calls (they wait on the network, not on this CPU).
# Without setpriv the time limit still applies; only the protection against a hard kill of this script is lost. (A setpriv with no --pdeathsig stops the command from starting.)
# Not a queue: waiters poll every 2 s with no order, so a later caller can get a slot first.
# If the lock folder is deleted while a command waits, that waiter loops until it is stopped; nothing is run.
set -u
[ $# -gt 0 ] || { echo "usage: bash /home/claude/slot.sh <command...>" >&2; exit 2; }
command -v flock >/dev/null || { echo "slot.sh: flock is not installed; nothing was run" >&2; exit 2; }   # without it the loop below would wait for ever
D=${SLOT_DIR:-/tmp/ys_slots}; mkdir -p "$D"; T0=$SECONDS
# Lanes (23 Dec 23:10 ET: short commands were waiting minutes behind 10-minute ones):
#   default        slots 1 2, limit ${SLOT_TIMEOUT:-900} s. Anything longer than about a minute belongs on Hugging Face (pipeline/cloud_checks.py tests ...).
#   SLOT_SHORT=1   also slot s, for a command that finishes in 30 s: it is STOPPED at 30 s (quick fail-first loop on one file, a grep-like script).
#   SLOT_PRIO=1    also slot p, for ship steps and the changes that speed up shipping (the main chat says who).
NAMES="1 2"; [ "${SLOTS:-2}" = 1 ] && NAMES="1"
[ "${SLOT_SHORT:-0}" != 1 ] || { NAMES="s $NAMES"; SLOT_TIMEOUT=30; }
[ "${SLOT_PRIO:-0}" != 1 ] || NAMES="p $NAMES"
while :; do
  for i in $NAMES; do
    exec {FD}>"$D/slot$i.lock"
    if flock -n "$FD"; then
      W=$((SECONDS - T0)); [ "$W" -lt 5 ] || echo "slot.sh: waited ${W}s for slot $i" >&2
      echo "$$ $(date +%s) $*" | cut -c1-200 > "$D/slot$i.who"
      # timeout leads its own process group (set -m, no --foreground), so a time limit or a stop reaches the command's children too; the command does not inherit
      # the lock, so a background process left by a command that ENDED cannot keep the slot. setpriv: if this script is killed outright, the command is told to stop.
      C=; PD=(); command -v setpriv >/dev/null && PD=(setpriv --pdeathsig TERM)
      stop() { kill -TERM "$C" 2>/dev/null; wait "$C" 2>/dev/null; kill -KILL -- "-$C" 2>/dev/null; : > "$D/slot$i.who"; exit "$1"; }
      trap 'stop 129' HUP; trap 'stop 130' INT; trap 'stop 143' TERM
      set -m; "${PD[@]}" timeout -k 10 "${SLOT_TIMEOUT:-900}" "$@" <&0 {FD}>&- & C=$!; set +m
      wait "$C"; RC=$?
      trap - HUP INT TERM
      [ "$RC" != 124 ] && [ "$RC" != 137 ] || kill -KILL -- "-$C" 2>/dev/null   # anything in the group that ignored the first signal
      [ "$RC" != 124 ] || echo "slot.sh: the command ran past ${SLOT_TIMEOUT:-900}s and was stopped (set SLOT_TIMEOUT=<seconds> if it truly needs longer)" >&2
      : > "$D/slot$i.who"; exit "$RC"
    fi
    exec {FD}>&-
  done
  if [ $(( (SECONDS - T0) % 60 )) -lt 2 ] && [ $((SECONDS - T0)) -ge 60 ]; then echo "slot.sh: still waiting ($((SECONDS - T0))s); holders: $(cat "$D"/slot*.who 2>/dev/null | tr '\n' ';' | cut -c1-200)" >&2; fi
  sleep 2
done
