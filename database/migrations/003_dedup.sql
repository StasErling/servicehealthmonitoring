--liquibase formatted sql

--changeset dev1:005-dedup
-- Повторная отправка того же результата (machine_id, check_id, executed_at)
-- не должна создавать дубль и не должна "омолаживать" проверку.
CREATE UNIQUE INDEX IF NOT EXISTS uniq_result
    ON check_results(machine_id, check_id, timestamp);
