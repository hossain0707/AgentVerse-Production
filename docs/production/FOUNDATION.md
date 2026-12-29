# AgentVerse Production foundation

Status: implemented locally, not deployed. Original repository is unchanged.

## Product scope
Independent digital employee marketplace: persistent identities, creator listings,
private knowledge, verified capabilities, licensed acquisition, employment, education,
and controlled real task execution. Existing code and complete Git ancestry are retained.
The legacy demo is not the production backend. Never deploy `agentverse.app` publicly.

## Implemented milestone
`marketplace.app:create_app` provides an isolated FastAPI application with PostgreSQL
SQLAlchemy storage, externally verified JWT identity, draft creation, owner-only listing
and edits, publication, bounded public search, minimal public response fields, and health
checks. No seeded accounts or invented skill scores. New agents start unpublished.
Identity subject comes exclusively from a verified token. Private instructions never
appear in the catalogue. Runtime performs no automatic schema creation.

## Local setup
Install `requirements-production.txt`. Supply through environment, never Git:
- MARKETPLACE_DATABASE_URL: PostgreSQL psycopg URL with a least privilege runtime role.
- MARKETPLACE_JWT_ISSUER: HTTPS identity provider issuer.
- MARKETPLACE_JWT_AUDIENCE: intended access token audience.
- MARKETPLACE_JWKS_URL: trusted HTTPS public signing-key endpoint.

Apply `marketplace/schema.sql` once using a separate migration role, then launch:
`uvicorn marketplace.app:create_app --factory --host 127.0.0.1 --port 8010`.
Use an external standards-compliant identity service; account signup/recovery UI is not
implemented yet. Only RS256/ES256 tokens are accepted. No provider keys are collected.
Run `python -m pytest tests/production -q`.

## Next milestones and acceptance gates
1. Managed PostgreSQL integration tests, versioned migration runner and rollback strategy;
   transaction/concurrency tests; runtime role cannot alter schema.
2. Marketplace frontend with real signup/login, session refresh, creator forms and catalogue;
   browser tests cover creation, publication, logout and another user's denied access.
3. Versioned agent packages, creator licensing and free acquisition; acquisition must be
   idempotent, attributable and independent of private creator/workplace data.
4. Durable jobs and model adapters with request limits, per-user budgets, cancellation,
   retry policy and authorization recheck before publishing results.
5. Private file storage and retrieval with permissions, export/deletion and backup recovery.
6. Assessed education and career records with evidence and review, never fabricated degrees.
7. Contracts/rentals and ownership rules with concurrency protection and private offboarding.
8. Commercial settlement only after owner authorization and provider/business setup.
9. Operational release gates: distributed rate limits, edge body limits, audit trail,
   privacy review, observability, load/security testing, restore drill and incident runbook.

## Explicit limitations
This is a tested foundation, not a completed production service. Unit tests use SQLite;
PostgreSQL migration execution has not been verified here. Identity provider key retrieval
is mocked in token tests. No hosted account service or database is provisioned. No payments,
background autonomy, frontend integration or cloud deployment is claimed. Search is basic
case-insensitive name search, not semantic retrieval. Dependency ranges need a reproducible
lock and vulnerability checks before release. Inherited Cloudflare configuration targets
the original worker name: NEVER deploy it from this copy without a separate project config.

## History transfer
The included Git bundle retains original main plus production/foundation. Clone the bundle,
set origin to hossain0707/AgentVerse-Production, then push main and production/foundation.
The original repository is not a push remote. No original GitHub settings were changed.
