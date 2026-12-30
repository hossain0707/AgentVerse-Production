# AgentVerse web marketplace

React + Vite frontend. Supabase Auth, PostgreSQL Data API and owner-scoped row-level
security support catalogue browsing, account screens, private drafts, private operating
instructions and publication. Only a publishable API key is exposed in the client.

Install/build: `npm ci && npm run build` from web/. Deploy only dist/.

Live development preview: https://agentverse-marketplace-rho.vercel.app
Supabase project: uiruzglzulgxnmpvszre, Seoul, hossain0707 organization (free).
Vercel project: agentverse-marketplace, existing Hobby plan. No paid upgrades enabled.
The earlier FastAPI application is retained for development but not deployed; this first
hosted slice uses Supabase's managed Data API instead of a separate Python host.

Implemented schema: marketplace_listings plus marketplace_instructions (private),
create_marketplace_agent RPC uses SECURITY INVOKER and an atomic transaction. Public
listings intentionally exclude operating instructions; ownership comes from auth.uid().

Fresh checks: production build passed, npm audit production dependencies found no known
vulnerabilities, live catalogue and login screen loaded, PostgreSQL role-based transaction
assertions passed for owner draft access, other-user isolation, blocked cross-owner
publication, private instructions, and anonymous access to published listings. Test users
and listings rolled back. Supabase security advisor returned no warnings.

Open gates: live signup/login/confirmation needs end-to-end verification, confirmation
redirect configuration and custom SMTP for arbitrary public email delivery. Password
recovery, acquired-agent execution, contracts/payments, publication moderation and
abuse/load/security reviews remain. No fake listings or skills were seeded.

Treat this as a development preview, not a completed commercial marketplace. Cloudflare
hosting was blocked at browser sign-in verification; original Cloudflare site unchanged.


Lifecycle update: see ../docs/production/RELEASE_STATUS.md. Source now split into
World.jsx (interactive map), main.jsx (workspace), domain.mjs (context and passport),
client.mjs (auth/data) and style.css. Run npm test and npm run build.
