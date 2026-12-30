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
