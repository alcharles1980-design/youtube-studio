#!/usr/bin/env bash
# scripts/slot.sh <command...>: run a local command in one of 2 slots shared by every agent on this 2-CPU box (main chat, 23 Dec 2026).
# Why: 15 agents each starting tests and generators at once put the load at 13 and made every command about 6x slower. Queued, each runs at full speed.
# Waits for a free slot (prints how long it waited), then runs the command under `timeout ${SLOT_TIMEOUT:-900}` so a hung command cannot hold a slot.
# Use it for: test files, generators (state.py write, rules.py build, learn.py, evals.py), ship preflight, any local ffmpeg / OCR / speech model run.
# Not for: git push (seconds), reading files, Hugging Face or GitHub calls (they wait on the network, not on this CPU).
set -u
[ $# -gt 0 ] || { echo "usage: bash scripts/slot.sh <command...>" >&2; exit 2; }
D=${SLOT_DIR:-/tmp/ys_slots}; mkdir -p "$D"; N=${SLOTS:-2}; T0=$SECONDS   # SLOT_DIR: for tests only; everyone else shares /tmp/ys_slots
while :; do
  for i in $(seq 1 "$N"); do
    exec {FD}>"$D/slot$i.lock"
    if flock -n "$FD"; then
      W=$((SECONDS - T0)); [ "$W" -lt 5 ] || echo "slot.sh: waited ${W}s for slot $i" >&2
      echo "$$ $(date +%s) $*" | cut -c1-200 > "$D/slot$i.who"
      timeout --foreground -k 10 "${SLOT_TIMEOUT:-900}" "$@"; RC=$?
      [ "$RC" != 124 ] || echo "slot.sh: the command ran past ${SLOT_TIMEOUT:-900}s and was stopped (set SLOT_TIMEOUT=<seconds> if it truly needs longer)" >&2
      : > "$D/slot$i.who"; exit "$RC"
    fi
    exec {FD}>&-
  done
  if [ $(( (SECONDS - T0) % 60 )) -lt 2 ] && [ $((SECONDS - T0)) -ge 60 ]; then echo "slot.sh: still waiting ($((SECONDS - T0))s); holders: $(cat "$D"/slot*.who 2>/dev/null | tr '\n' ';' | cut -c1-200)" >&2; fi
  sleep 2
done
