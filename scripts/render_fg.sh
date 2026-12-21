#!/usr/bin/env bash
# render_fg.sh: run a full render while the chat turn stays open, resuming safely (PILOT_LESSONS 108).
# PILOT_LESSONS 108 (enforced here).
# Why: in a cloud chat the workspace stops background jobs a few minutes after a reply ends (19-20 Dec 2026: the SpaceX v2
# render was killed twice). And a render cut by a timeout restarts its long final encode from scratch (20 Dec 2026, 02:30 ET).
# So this script STARTS the render once (or finds it already running), then WAITS for it for up to --slice seconds:
#   exit 0 = the render finished (its own exit was 0); exit 1 = the render failed (log printed);
#   exit 3 = still running: call the SAME command again at once, in the same turn. Never end the turn while it is running.
# usage: bash scripts/render_fg.sh content/<folder> WORK/<dir> [--slice SECONDS] [-- extra render_video.py args]
set -u
V="$1"; W="$2"; shift 2; SLICE=540
if [ "${1:-}" = "--slice" ]; then SLICE="$2"; shift 2; fi
[ "${1:-}" = "--" ] && shift
# Disk preflight (20 Dec 2026, PILOT_LESSONS 171): under 6 GB free a render dies mid-film; stop now and name the biggest folders.
python3 pipeline/render/engine/diskcheck.py "$W" || { echo "RENDER_FG: not started: free disk first (above)"; exit 1; }
mkdir -p "$W"; LOG="$W/render_fg.log"; PIDF="$W/render_fg.pid"; RCF="$W/render_fg.rc"
running() { [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF")" 2>/dev/null; }
if ! running; then
  rm -f "$RCF"
  # no --stop here (review 7 row 8): render_video's own lock refuses a render that is really running and clears a stale one, so this script never kills another render
  # R20h (PILOT_LESSONS 200, review 7 row 5): the render runs through the watchdog, so a restart leaves a row with the memory reading
  ( python3 scripts/watchdog.py run render -- python3 pipeline/render/engine/render_video.py "$V" "$W" --chunks "$@" > "$LOG" 2>&1; echo $? > "$RCF" ) &
  echo $! > "$PIDF"; echo "RENDER_FG: started (log $LOG)"
  python3 scripts/progress.py write "$W" render_fg 0 1 "started; chunk progress follows in this file" --pid "$(cat "$PIDF")" >/dev/null 2>&1   # PILOT_LESSONS 212: status reads this file, never the process list alone
fi
end=$((SECONDS + SLICE))
while running && [ $SECONDS -lt $end ]; do sleep 10; done
if running; then echo "RENDER_FG: still running after ${SLICE}s; last line: $(tail -1 "$LOG" | cut -c1-120). Call the same command again now (exit 3)."; exit 3; fi
rc=$(cat "$RCF" 2>/dev/null || echo 1); rm -f "$PIDF"
[ "$rc" = 0 ] && python3 scripts/progress.py write "$W" render_fg 1 1 "render exited 0" >/dev/null 2>&1
tail -5 "$LOG"; echo "RENDER_FG: render exited $rc"; [ "$rc" = 0 ] && exit 0 || exit 1
