#!/usr/bin/env python3
# Enforces PILOT_LESSONS 100 (fix sentences quote their source line; Albert 20 Dec 2026 05:06 ET).
"""FIX-QUOTES (PILOT_LESSONS 100; 20 Dec 2026): every spoken sentence that is new or changed since the script the latest fact review read has an entry in
drafts/changes_log.md that quotes its source line, and the quote is in the saved source file, word for word.

  python3 pipeline/qa/fix_quotes.py content/<folder> [--quiet]

Why: each fact-fix round brought new errors because fixes were written from memory of the finding, not from the source line (PL100).
Method:
  1. the latest fact review (versions.review_status) names the script it read (Spoken sha, else Script sha); that script is found in git history of script.md.
     No fact review yet, or no matching revision in history: nothing to compare (a note, never a FAIL).
  2. changed sentences = spoken sentences (fact_diff.spoken / sentences) of the script now that are not sentences of the reviewed script (whitespace and case relaxed).
  3. each needs an ENTRY in drafts/changes_log.md: a line holding the sentence's first words (up to 8) that also names a file under research/sources/ and carries
     a quoted source line ("..." of 4+ words, not the sentence itself). Format in use (SpaceX draft 3za):
       - "Altogether, ... 100 billion dollars." (c156) <- Q2 2026 release (research/sources/<file>.txt, line 7): "We ended the second quarter with $100 billion ..."
     The quote is split at "..." (an ellipsis) and each part of 4+ words must be found, whitespace and case relaxed, in a named file. FAIL: no entry, no quote, or a quote not found.
Scope: contract_check runs it at the script stage for videos from 2026-12-17 (r17_video). Exit 1 on any FAIL."""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import versions, fact_diff

def norm(s): return re.sub(r'\s+', ' ', re.sub(r"[“”]", '"', re.sub(r"[‘’]", "'", s))).strip().lower()
def norm_alnum(s): return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9$%.\- ]+', ' ', norm(s))).strip()

def spoken_sentences(text):
    return fact_diff.sentences(fact_diff.spoken(text))

def reviewed_script(v):
    """-> (text or None, note): the script.md text the latest fact review read, found in git history by its Spoken (or Script) sha."""
    v = pathlib.Path(v).resolve(); r = versions.review_status(v, 'fact_review')
    if r['state'] == 'none': return None, 'no fact review yet: nothing to compare with'
    want_sp, want_full = r.get('spoken_stamp'), r.get('stamp')
    rel = str((v / 'script.md').relative_to(versions.REPO)) if str(v).startswith(str(versions.REPO)) else None
    cwd = v
    log = versions.git('log', '--format=%H', '--', 'script.md', cwd=cwd)
    if log.returncode != 0 or not log.stdout.split(): return None, 'script.md has no git history here: cannot find the reviewed script'
    import hashlib, tempfile
    for rev in log.stdout.split():
        g = versions.git('show', f'{rev}:./script.md', cwd=cwd)
        if g.returncode != 0: continue
        with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False) as t: t.write(g.stdout); tmp = t.name
        sp, full = versions.spoken_sha(tmp), versions.sha(tmp); pathlib.Path(tmp).unlink()
        if (want_sp and sp and (sp.startswith(want_sp) or want_sp.startswith(sp))) or (not want_sp and want_full and full and (full.startswith(want_full) or want_full.startswith(full))):
            return g.stdout, f'reviewed script = commit {rev[:8]}'
    return None, f'the script the fact review read ({want_sp or want_full}) is not in git history: cannot find what changed'

def changed_sentences(v, old_text=None):
    """-> (list of sentences new or changed since the reviewed script, note)."""
    v = pathlib.Path(v); new = spoken_sentences((v / 'script.md').read_text())
    if old_text is None:
        old_text, note = reviewed_script(v)
        if old_text is None: return [], note
    else: note = 'old script given'
    old = {norm(s) for s in spoken_sentences(old_text)}
    return [s for s in new if norm(s) not in old], note

def entries(log_text):
    return [l for l in log_text.splitlines() if l.strip()]

def check(v, old_text=None):
    """-> (fails [str], notes [str], n_changed)."""
    v = pathlib.Path(v); ch, note = changed_sentences(v, old_text)
    if not ch: return [], [note + '; no changed sentence'], 0
    log = v / 'drafts/changes_log.md'; lines = entries(log.read_text()) if log.exists() else []
    fails = []
    for s in ch:
        key = norm_alnum(' '.join(s.split()[:8])); what = s[:70]
        cand = [l for l in lines if key and key in norm_alnum(l)]
        if not cand: fails.append(f'"{what}" is new or changed since the reviewed script but has no entry in drafts/changes_log.md (its first words, a quoted source line and the file under research/sources)'); continue
        ok, why = False, 'no quoted source line'
        for l in cand:
            files = [v / f for f in re.findall(r'research/sources/[\w.\-]+', l)]
            files = [f for f in files if f.exists()]
            if not files: why = 'the entry names no file under research/sources/ that exists'; continue
            texts = [norm_alnum(f.read_text(errors='ignore')) for f in files]
            quotes = [q for q in re.findall(r'(?<![\w])"([^"\s][^"]{18,}?[^"\s])"(?!\w)', l.replace('“', '"').replace('”', '"')) if norm_alnum(q) != norm_alnum(s) and norm_alnum(q) not in norm_alnum(s)]
            parts = [p for q in quotes for p in re.split(r'\.\.\.|…', q) if len(p.split()) >= 4]
            if not parts: why = 'no quoted source line of 4+ words'; continue
            miss = [p for p in parts if not any(norm_alnum(p).strip(' .') in t for t in texts)]
            if miss: why = f'the quoted line "{miss[0][:60]}" is not in {", ".join(f.name for f in files)}'; continue
            ok = True; break
        if not ok: fails.append(f'"{what}": {why}')
    return fails, [note], len(ch)

def run(v, quiet=False):
    fails, notes, n = check(v)
    lines = ['FAIL FIX-QUOTES ' + f for f in fails] + ([] if quiet else ['NOTE FIX-QUOTES ' + x for x in notes])
    lines.append(f'FIX-QUOTES: {"FAIL" if fails else "PASS"}: {n} changed sentence(s) since the reviewed script, {len(fails)} without a quoted source line found in research/sources (PILOT_LESSONS 100)')
    return fails, lines

def main(a):
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1: sys.exit(__doc__)
    fails, lines = run(pos[0], '--quiet' in a); print('\n'.join(lines)); sys.exit(1 if fails else 0)

if __name__ == '__main__': main(sys.argv[1:])
