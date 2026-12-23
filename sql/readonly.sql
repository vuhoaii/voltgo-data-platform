-- Run after dbt build in the lab if a separate reporting login already exists.
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='voltgo_bi') THEN
    CREATE ROLE voltgo_bi NOLOGIN;
  END IF;
END $$;
GRANT USAGE ON SCHEMA mart TO voltgo_bi;
GRANT SELECT ON ALL TABLES IN SCHEMA mart TO voltgo_bi;
ALTER DEFAULT PRIVILEGES IN SCHEMA mart GRANT SELECT ON TABLES TO voltgo_bi;
-- Grant this role to a reader you manage, without sharing the lab admin password.
