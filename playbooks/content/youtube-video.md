# Playbook: one YouTube video (Short or long)

Read first: `channel/CHANNEL.md`, `channel/POLICY.md`, `channel/CHECKLIST.md`, `channel/STRUCTURE.md`, the category blueprint in `channel/blueprints/`, `pipeline/PIPELINE.md`.

1. **router**: copy `content/_template/` to `content/<yyyy-mm-dd-slug>/`; open or update the session file.
2. **researcher**: /yt-viral (or NexLev outliers) for proof the topic works; facts with sources into `brief.md`.
3. **builder**: script on the spine and beats in `channel/STRUCTURE.md`, with /yt-script → `script.md` (hook scored 70+ or rewrite). Voice per line (Kokoro), scene durations from the voice.
4. **builder**: draw the busiest frame of each scene, look at them, then render scenes and join (PIPELINE render rules). Realistic clips only if the brief budgets them; quote the cost first if over $1.
5. **builder**: /yt-package (title + thumbnail together), /yt-seo, /yt-chapters (long videos) → `metadata.json`, `thumbnail.png`.
6. **verifier**: play the final file end to end (ffprobe duration, audio present, no black frames), check every on-screen number against `brief.md`.
7. **reviewer** (fresh context): every box in `channel/CHECKLIST.md`; facts, `channel/POLICY.md` (disclosure box, no advice, music licence), phone legibility, does it give real value. Classify issues REAL / cosmetic / safe-but-noted; fix every REAL one.
8. **Albert approves** (send the video and the thumbnail to his phone).
9. Upload (private or scheduled) with the metadata; record the video id in `status.md`; log spend in `sessions/costs.csv`.
10. **archivist**: retro (`python scripts/retro.py`), `python scripts/learn.py`; after 7 and 28 days run /yt-retention and note results.
