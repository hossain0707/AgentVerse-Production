-- Migration 0001. Apply once through a migration administrator, never the runtime role.
BEGIN;
CREATE TABLE marketplace_agents (
 id VARCHAR(36) PRIMARY KEY,
 owner_id VARCHAR(128) NOT NULL,
 name VARCHAR(100) NOT NULL,
 role VARCHAR(120) NOT NULL,
 description TEXT NOT NULL,
 instructions TEXT NOT NULL,
 published BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX ix_marketplace_agents_owner_id ON marketplace_agents(owner_id);
CREATE INDEX ix_marketplace_agents_published ON marketplace_agents(published);
COMMIT;
