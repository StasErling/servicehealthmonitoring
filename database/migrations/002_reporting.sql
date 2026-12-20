--liquibase formatted sql

--changeset shm:004-reporting
ALTER TABLE check_results ADD COLUMN IF NOT EXISTS check_id TEXT;
ALTER TABLE check_results ADD COLUMN IF NOT EXISTS status TEXT CHECK (status IN ('OK','FAIL','ERROR'));
CREATE INDEX IF NOT EXISTS latest_result ON check_results(machine_id,check_id,timestamp DESC,id DESC);
CREATE TABLE IF NOT EXISTS monitoring_settings (
    singleton BOOLEAN PRIMARY KEY DEFAULT true CHECK (singleton),
    check_interval_sec INT NOT NULL CHECK (check_interval_sec IN (15,20,30,60))
);
INSERT INTO monitoring_settings VALUES (true,20) ON CONFLICT DO NOTHING;
