-- Выполнить один раз в пустой локальной базе после dashboard.sql.
INSERT INTO machines (hostname, last_seen)
VALUES ('debian-01', now()), ('debian-02', NULL);

INSERT INTO config (machine_id, type, config)
SELECT id, 'systemd', '{"check_id":"ssh","target":"ssh.service","interval_sec":20}'
FROM machines WHERE hostname IN ('debian-01', 'debian-02');

INSERT INTO config (machine_id, type, config)
SELECT id, 'http', '{"check_id":"web","target":"http://localhost:8080/health"}'
FROM machines WHERE hostname = 'debian-01';

INSERT INTO check_results (machine_id, type, check_id, status, comment, timestamp)
SELECT id, 'systemd', 'ssh', 'OK', 'Служба запущена', now()
FROM machines WHERE hostname = 'debian-01';

INSERT INTO check_results (machine_id, type, check_id, status, comment, timestamp)
SELECT id, 'http', 'web', 'FAIL', 'HTTP 503', now() - interval '3 minutes'
FROM machines WHERE hostname = 'debian-01';
