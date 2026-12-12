# Supabase

- **Id:** supabase · **Access:** REST/RPC API + MCP connector
- **Projects:** oscillation-analytics `haeqzegdlwryvaecanrn` (FREE, 512MB; holds `app_config` with shared keys) · gridbot-pro `nvnroghvievrazoplihe` · Positive Minds `tytrmjjucqijzcrbwjfm`
- **Keys:** the anon key in client code only. The service-role key goes in env or secrets only, never in client code or a public repo.

## Gotchas
- PostgREST silently caps reads at 1,000 rows. Paginate with `Range-Unit: items` and `Range:`. For RPCs, put ORDER BY and LIMIT (~900) inside the function.
- `pg_net` is async: fire the request, end the statement, then poll in a later call. Never use `pg_sleep` (it took the DB offline).
- Connection pool: Edge Function and bulk-writer calls go one at a time. If saturated, stop querying, then restart from the dashboard.
- Before any bulk write: rows × bytes × 1.5–2 against the free space. Backfill a small sample first.
- Every client-exposed table needs RLS. Checked 2026-12-09: `app_config` has RLS on and forced, no anon grant, no policies (anon cannot read keys). `claude_reference` has RLS on with no policies, so only server-side keys can read it.

## Health check
MCP `list_tables`, or `curl "$SUPABASE_URL/rest/v1/app_config?select=key&limit=1" -H "apikey: $SUPABASE_ANON"`.
