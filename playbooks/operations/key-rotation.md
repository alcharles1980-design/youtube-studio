# Playbook: rotating a key (on a schedule, or immediately after a leak)

1. **Leak?** Treat any key that touched a public repo (AQA), a chat transcript, a log or a handoff bundle as burned. Rotate it now, not later.
2. Create the new key in the provider (Alpaca, Polygon, Finnhub, HF, GitHub PAT, Supabase).
3. Update every location listed for it in `integrations/SECRETS.md`: Supabase `app_config`, GitHub Actions secrets in every repo using it, Wrangler secrets, local `.env`.
4. Run `/health` (or `python scripts/check_feeds.py`): every feed using it must be OK.
5. Revoke the old key. Run `/health` again.
6. Add a dated line to `memory/DECISIONS.md` ("rotated X key, reason"). Never write the key itself.
Suggested routine rotation: every 6 months, with a reminder in `ops/SCHEDULES.md`.
