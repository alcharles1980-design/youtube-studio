#!/usr/bin/env bash
# render_fg.sh: run a full render in the FOREGROUND, in slices that fit one tool call, resuming from the chunk cache (PILOT_LESSONS 108).
# PILOT_LESSONS 108 (enforced here).
# Why: in a cloud chat the workspace stops background jobs a few minutes after a reply ends (19-20 Dec 2026: the SpaceX v2 render
# was killed twice). Never start a render with nohup / & / setsid and then end the turn.
# usage: bash scripts/render_fg.sh content/<folder> WORK/<dir> [--slice SECONDS] [-- extra render_video.py args]
# Exit 0 = render finished. Exit 3 = this slice ran out of time; run the SAME command again in the next tool call (chunks are kept).
set -u
V="$1"; W="$2"; shift 2; SLICE=540
if [ "${1:-}" = "--slice" ]; then SLICE="$2"; shift 2; fi
[ "${1:-}" = "--" ] && shift
python3 pipeline/render/engine/render_video.py --stop "$W" >/dev/null 2>&1   # clear a lock left by an earlier slice or a killed run
timeout "$SLICE" python3 pipeline/render/engine/render_video.py "$V" "$W" --chunks "$@"
rc=$?
if [ $rc -eq 124 ]; then
  python3 pipeline/render/engine/render_video.py --stop "$W" >/dev/null 2>&1
  echo "RENDER_FG: slice of ${SLICE}s used up; $(ls "$W/chunks" 2>/dev/null | wc -l) chunk files kept. Run the same command again (exit 3)."
  exit 3
fi
exit $rc
