-- Runs once, when the database volume is first created (docker-entrypoint-initdb.d).
-- The image creates the development database `jobsboard`; this adds the test database.
-- Tests migrate it themselves (conftest.py); `docker compose` runs the `migrate` service
-- for the development database.
CREATE DATABASE jobsboard_test OWNER jobsboard;
