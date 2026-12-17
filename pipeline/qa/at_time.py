"""Which sentence is playing at a VIDEO time (added 17 Dec 2026; channel/PILOT_LESSONS.md row 81).

Albert's notes give times in the video ("2 mins 46 second - 22nd jan"). voice/sentences.json is in VOICE time: its body rows start again
from 0 after the hook, about 25 s behind the video on video 2, so reading t0 there lands on the wrong sentence. This tool uses the same
timeline as the review pack (pipeline/qa/review_pack.py timeline(): the hook's durations, then body_sentences.json shifted by them).
usage: python3 pipeline/qa/at_time.py content/<video> 2:46 3:03 7:00 ...   (m:ss, h:mm:ss or seconds)
Test: tests/test_pipeline_at_time.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import review_pack


def seconds(x):
    p = [float(v) for v in str(x).split(':')]
    s = 0.0
    for v in p: s = s * 60 + v
    return s


def at(folder, t):
    """-> (index, sentence dict with t0 in video time) for the sentence playing at video second T (the last that started at or before T)."""
    tl = review_pack.timeline(pathlib.Path(folder))
    i = max((k for k, r in enumerate(tl) if r['t0'] <= t), default=0)
    return i, tl[i]


if __name__ == '__main__':
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    for x in sys.argv[2:]:
        i, r = at(sys.argv[1], seconds(x))
        print(f'{x} -> sentence {i} ({r["sec"]}) starts {review_pack.mmss(r["t0"])}: {r["text"]}')
