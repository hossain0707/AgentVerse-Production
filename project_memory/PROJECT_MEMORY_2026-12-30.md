# 2026-12-30

Production-only local branch retains original history. Added isolated API, initial SQL schema,
authorization/token tests and CI. Git push blocked by missing transport credentials.
No deployments or paid services. See docs/production/FOUNDATION.md for open gates.

Fresh local checks: 5 production tests passed (including valid signed JWT, expired token,
wrong issuer/audience, owner isolation and public-field filtering); 18 Node tests passed;
local MCP integration passed. PostgreSQL and real identity infrastructure remain untested.
Full pytest collection was blocked by the inherited browser test's missing Chromium binary.
This is not a passing full suite; production-specific tests passed separately.

Hosted preview created: dedicated free Supabase project and Vercel Hobby static frontend.
See web/README.md for resource IDs, URL, tests and outstanding onboarding limits.
Initial Vercel deploy failed due inherited web root with prebuilt files; corrected root
and deployed dist successfully. Database role assertions passed; test records rolled back.

Lifecycle release: rebuilt UI around all ten original districts; added RLS-backed
knowledge/lessons/tasks/assessments and career inquiries. SQL isolation assertions passed
and rolled back all test records. 5 API + 4 domain + 18 Node tests and MCP passed.
Live browser checked world, catalogue, existing Hossain profile, Escape/focus and private
module auth boundary. BYOK Groq flow not live-tested without key. Supabase advisory
reports disabled leaked-password protection. No production certification claim.
Additional hardening: append-only private career events via locked-down trigger; protected
listing identity/date and inquiry status column grants. PostgreSQL assertion checks passed.
