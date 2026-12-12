# Positive Minds CMS: charter

- **Repo:** alcharles1980-design/positive-minds-cms (**PUBLIC**: install with `--public`) · **Live:** positive-minds-cms.alcharles1980.workers.dev · **Supabase:** `tytrmjjucqijzcrbwjfm`
- **Purpose:** the content management system for a children's therapeutic spelling game. Content partner: Steve.
- **Stack:** React 18 SPA on a Cloudflare Worker · Supabase · Firebase Firestore for game delivery · an MCP connector for content partners (OAuth 2.1 + PKCE)

## Standing rules
- On EVERY change, update ALL THREE docs in devdocs.jsx in the same pass: DOC_ARCHITECTURE, DOC_CLAUDE_MD, DOC_BUILD_PROMPT. The Build Prompt must fully reconstruct the current app, never partially.
- Build: `assemble.cjs` concatenation (order matters); @babel/preset-react with the **classic** runtime.
- A children's product: security-reviewer runs on every change (data minimisation, no trackers, content review).

## Open decisions (Albert)
Firebase replacement granularity · archive semantics · the `can_approve` gating split · the KIND/MEAN deactivated question
