-- SQL script to reset Alembic migration state
-- Run this in your PostgreSQL database

-- Check current revision
SELECT version_num FROM alembic_version;

-- Clear the alembic_version table
DELETE FROM alembic_version;

-- Verify it's cleared
SELECT COUNT(*) FROM alembic_version;
