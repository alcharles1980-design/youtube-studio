# Private Banking Mastery: charter

- **Repo:** alcharles1980-design/private-banking-mastery (private, source of truth) · **Live:** private-banking-mastery.netlify.app · **Backup:** the Claude artifact's source/ copy
- **Purpose:** a reference guide and learning tool for new private-banking staff (Switzerland vs DIFC vs ADGM, products, jargon, updates, learning tracks). The standard is fit to show regulators and CEOs, with every topic linked to official sources.

## Standing rules
- Build: `tools/validate.mjs` must be clean (0 errors, 0 orphan terms, 0 unused refs) → `tools/build.mjs` (artifact) / `tools/build-netlify.mjs` (Netlify).
- Deploy: Netlify MCP to project private-banking-mastery only. Never deploy over private-banking-executive-search.
- Facts must be checked against official sources, with an independent fact-check (reviewer) before release.
- Commit and push after every change. Keep the full project history.

## Open items
Switch off the Netlify badge · optional password and sync · re-check the updates list by Jan 2027.
