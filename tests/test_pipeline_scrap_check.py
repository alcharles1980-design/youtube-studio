"""pipeline/voice/scrap_check.py on made signals (28 Dec 2026). Albert, on v5: "at the very start of the video it starts off with like sounds
of text a voice being cut off or spoken word being cut off, and then starts" (the engine leaves a scrap of voice in the first 0.02 to 0.45 s
of some takes, and takes were joined whole). No speech model is needed here: the first and last word times are given, as the aligner gives them."""
# rule V18 (channel/SCRIPT_FLAWS.md): no scrap of voice before a first word or at a join
import pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'pipeline/voice')]
import scrap_check as C
import directed as X
SR = 24000


def voice(sec, peak=0.2, rise=.03, fall=.06):
    t = np.arange(int(sec * SR)) / SR
    y = sum(np.sin(2 * np.pi * 130 * k * t) / k for k in range(1, 12))
    env = np.minimum(1, np.minimum(t / rise, (sec - t) / fall))
    return (peak * y / np.abs(y).max() * env).astype(np.float32)


def hiss(sec, peak=0.08):
    y = np.random.default_rng(3).standard_normal(int(sec * SR)); y = np.diff(y, prepend=0)
    return (peak * y / np.abs(y).max() * np.hanning(len(y)) ** .3).astype(np.float32)


def q(sec): return np.zeros(int(sec * SR), np.float32)
def cat(*x): return np.concatenate(x)
kinds = lambda found: sorted(f['kind'] for f in found)


def clean():                       # lead 0.2 s, two words, final decay: first word at 0.21, last word ends 1.75
    return cat(q(.2), voice(.7), q(.15), voice(.7), q(.1))


def scrapped():                    # the v5 pattern: a decaying bit of voice at 0.02-0.35, silence, then the take; first word at 0.69
    return cat(q(.02), voice(.33, rise=.005, fall=.2), q(.33), voice(.7), q(.15), voice(.7), q(.1))


def main():
    fails = []
    def want(name, got, exp):
        if got != exp: fails.append(f'{name}: got {got!r}, expected {exp!r}')

    want('clean take', kinds(C.find(clean(), SR, .21, 1.75)), [])
    f = C.find(scrapped(), SR, .69, 2.23)
    want('planted scrap at the head', kinds(f), ['head'])
    if f and not (f[0]['t0'] < .05 and .25 < f[0]['t1'] < .4): fails.append(f'scrap placed wrong: {f[0]}')

    # a real short word followed by a pause is NOT a scrap: "In" / "A" after a normal lead, or at the very start of a take
    for lead in (.2, .0):
        a = cat(q(lead), voice(.16), q(.35), voice(.8), q(.1))
        want(f'real short word, lead {lead}', kinds(C.find(a, SR, lead + .02, len(a) / SR - .15)), [])
    # the S of the first word, a stop closure, the rest: the aligner puts the word inside the S
    a = cat(q(.02), hiss(.1), q(.04), voice(.6), q(.1))
    want('first word opens with S then a closure', kinds(C.find(a, SR, .08, .72)), [])
    # a final stop release after a closure is part of the last word
    a = cat(q(.2), voice(.7), q(.08), hiss(.05, .03) * np.exp(-np.arange(int(.05 * SR)) / (.012 * SR)).astype(np.float32), q(.1))     # a release dies away
    want('final stop release', kinds(C.find(a, SR, .21, .88)), [])

    # tail: a stray sound long after the last word; a sound that stops dead at its height; a take cut at full level
    a = cat(clean(), q(.4), voice(.12), q(.1))
    want('stray sound after the last word', kinds(C.find(a, SR, .21, 1.75)), ['tail'])
    a = cat(clean(), q(.05), voice(.08, peak=.03, rise=.07, fall=.0005), q(.1))
    want('sound cut off at the end', kinds(C.find(a, SR, .21, 1.75)), ['tail'])
    a = cat(q(.2), voice(.7), q(.15), voice(.7)[:int(.5 * SR)])
    want('clipped tail', kinds(C.find(a, SR, .21, 1.55)), ['clipped-tail'])
    a = cat(voice(.7)[int(.2 * SR):], q(.1))
    want('clipped head', kinds(C.find(a, SR, .0, .5)), ['clipped-head'])

    # trim: the scrap and its silence go, the first word keeps every sample from its onset, the cut is faded; a clean take is untouched
    a = scrapped(); y, h, t = C.trim(a, SR, .69, 2.23)
    onset = int(.68 * SR)
    if not (.6 * SR < h <= onset): fails.append(f'trim: head cut {h / SR:.3f} s, expected 0.6 to 0.68')
    if t: fails.append(f'trim: cut {t} samples from a clean tail')
    if not np.array_equal(y[int(.01 * SR):], a[h + int(.01 * SR):]): fails.append('trim changed the voice')
    if len(y) and y[0] != 0: fails.append('trim: no fade at the cut')
    want('trimmed take', kinds(C.find(y, SR, .69 - h / SR, 2.23 - h / SR)), [])
    y, h, t = C.trim(clean(), SR, .21, 1.75)
    if h or t or not np.array_equal(y, clean()): fails.append('trim touched a clean take')

    # the whole narration: a scrap at a JOIN is found at its time
    one, two = clean(), scrapped()
    both = cat(one, q(.3), two)
    start = (len(one) + int(.3 * SR)) / SR
    sents = [dict(passage=0, t0=0.0, say='one'), dict(passage=1, t0=round(start, 3), say='two')]
    spans = {'one': (.21, 1.75), 'two': (.69, 2.23)}
    f = C.check(both, SR, sents, lambda seg, sr, say: spans[say])
    want('scrap at a join', [(x['kind'], x['passage']) for x in f], [('head', 1)])
    if f and not start <= f[0]['film'] < start + .1: fails.append(f'join scrap: film time {f[0]["film"]}, take starts {start}')

    # sentences.json as directed.py writes it: the body's times start again at 0
    rows = [dict(passage=0, t0=0.0, dur=len(one) / SR + .3, say='one'), dict(passage=1, t0=0.0, dur=len(two) / SR, say='two')]
    want('body times from 0', [round(x['film'] - start, 1) for x in C.check(both, SR, rows, lambda seg, sr, say: spans[say])], [0.0])

    # the join itself: directed.join_raw trims before it joins, and the rows and words move with the audio
    import soundfile as sf, tempfile
    with tempfile.TemporaryDirectory() as d:
        takes = []
        for n, a in enumerate((scrapped(), scrapped())):
            p = f'{d}/{n}.wav'; a = cat(a, q(.2)); a = a + (1e-5 * np.random.default_rng(n).standard_normal(len(a))).astype(np.float32)     # the engine's own floor
            sf.write(p, a, SR, subtype='FLOAT')
            takes.append((f'00{n}_00', dict(path=p, row=n, cuts=[], lead=.02, tail=.1, words=[['two', .69, 1.2], ['end', 1.6, 2.23]])))

        class D:
            lines = [dict(p=n, s=0, sec='S', vis='', text='two', say='two') for n in range(2)]
            def pause(self, i, ver): return .5
        J = [dict(idx=[0], say='two'), dict(idx=[1], say='two')]
        words = []
        both, sr, rows = X.join_raw(takes, J, D(), words=words, align=lambda seg, sr, say: (.69, 2.23))
        sents = [dict(passage=r['passage'], t0=r['t0'], say=r['say']) for r in rows]
        def aligned(seg, sr, say):                     # where the words are now: the first loud sound of the segment, as a real aligner would find it
            on = np.flatnonzero(np.abs(seg) > .02)[0] / sr
            return on + .01, on + 1.54
        want('joined takes', kinds(C.check(both, sr, sents, aligned)), [])
        if not .15 <= words[0][1] <= .3: fails.append(f'the film starts {words[0][1]} s before its first word, expected about 0.2')
        first_two = words[2][1] - words[1][2]
        if not .4 <= first_two <= .65: fails.append(f'pause at the join {first_two:.2f} s, expected 0.5')
        if len(both) / sr > 4.6: fails.append(f'the scraps were not cut: {len(both) / sr:.2f} s')

    # v6tools_review1 S1: a check that measured nothing is not a pass
    al = lambda a, sr, say: (.21, 1.75)
    for name, S in (('no sentences', []), ('a passage with no words', [dict(passage=0, t0=0.0, dur=1.9, say=' ... ')])):
        try: C.check(clean(), SR, S, aligner=al); fails.append(f'{name}: passed having measured nothing')
        except SystemExit: pass

    # v6tools_review1 S2: words that are not the ones spoken must not be laid on the sound and passed (made letter scores, no model)
    vocab = {c: n + 1 for n, c in enumerate("|ABCDEFGHIJKLMNOPQRSTUVWXYZ'")}
    said = [0, 0] + [x for c in 'HI|YOU' for x in (vocab[c], 0)] + [0, 0]
    p = np.full((len(said), len(vocab) + 1), .001); p[np.arange(len(said)), said] = 1; L = np.log(p / p.sum(1, keepdims=True))
    real, C.emissions = C.emissions, lambda a, sr: (L, vocab)
    try:
        try: C.align(clean(), SR, 'Hi you.')
        except SystemExit as e: fails.append(f'the right words refused: {e}')
        try: C.align(clean(), SR, 'Big cat.'); fails.append('wrong words were aligned and accepted')
        except SystemExit: pass
        got = C.check(clean(), SR, [dict(passage=0, t0=0.0, dur=1.9, say='Big cat.')])
        want('wrong words are a finding', kinds(got), ['wrong-words'])
    finally: C.emissions = real

    # v6tools_review1 S3: a soft first consonant (under the island level, known only to the aligner) is not cut with the scrap; same at the tail
    a = scrapped(); a[int(.54 * SR):int(.68 * SR)] += hiss(.14, .001)
    y, h, t = C.trim(a, SR, .54, 2.23)
    if not (h and h <= int((.54 - .03) * SR) + 1): fails.append(f'trim cut a soft first consonant: head cut at {h / SR:.3f} s, first word at 0.54')
    a = cat(clean()[:int(1.75 * SR)], q(.06), voice(.12, fall=.001), q(.1)); last = 1.80      # the last word ends softly at 1.80, just before a stray sound at 1.81
    y, h, t = C.trim(a, SR, .21, last)
    if not (t and len(a) - t >= int((last + .03) * SR) - 1): fails.append(f'trim cut a soft last sound: tail cut at {(len(a) - t) / SR:.3f} s, last word ends {last}')

    print('\n'.join(fails) if fails else 'scrap check tests: all good')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
