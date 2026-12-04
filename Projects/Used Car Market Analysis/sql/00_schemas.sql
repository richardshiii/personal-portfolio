-- 00_schemas.sql
-- One schema per layer, so each step's output is easy to find and to rebuild.
--   raw      : the CSV exactly as downloaded (every column is text)
--   staging  : typed, trimmed and standardized, but no rows removed
--   ref      : small lookup tables (states, model-name rules)
--   clean    : rows that pass the cleaning rules, de-duplicated
--   mart     : tables shaped for analysis and for the Tableau export

DROP SCHEMA IF EXISTS mart    CASCADE;
DROP SCHEMA IF EXISTS clean   CASCADE;
DROP SCHEMA IF EXISTS ref     CASCADE;
DROP SCHEMA IF EXISTS staging CASCADE;
DROP SCHEMA IF EXISTS raw     CASCADE;

CREATE SCHEMA raw;
CREATE SCHEMA staging;
CREATE SCHEMA ref;
CREATE SCHEMA clean;
CREATE SCHEMA mart;
