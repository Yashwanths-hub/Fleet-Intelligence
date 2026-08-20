-- ============================================================
-- CAT SRIP — PostgreSQL Init Script
-- Runs once when the container is first created.
-- Enables TimescaleDB and UUID extensions.
-- ============================================================

-- Enable TimescaleDB for time-series telemetry hypertables (Phase 1)
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

-- Enable UUID generation functions (used by all tables)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
