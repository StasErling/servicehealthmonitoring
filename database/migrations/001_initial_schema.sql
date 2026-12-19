--liquibase formatted sql

--changeset lecel:001-create-machines
CREATE TABLE machines (
    id SERIAL PRIMARY KEY,
    hostname VARCHAR(255) NOT NULL,
    last_seen TIMESTAMPTZ
);

--changeset lecel:002-create-check-results
CREATE TABLE check_results (
    id SERIAL PRIMARY KEY,
    machine_id INTEGER NOT NULL REFERENCES machines(id) ON DELETE CASCADE,
    type VARCHAR(255) NOT NULL,
    comment TEXT,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

--changeset lecel:003-create-config
CREATE TABLE config (
    id SERIAL PRIMARY KEY,
    machine_id INTEGER NOT NULL REFERENCES machines(id) ON DELETE CASCADE,
    type TEXT NOT NULL,
    config JSONB NOT NULL
);