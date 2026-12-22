INSERT INTO machines(hostname) VALUES ('practice-linux-01');
INSERT INTO config(machine_id, type, config) VALUES
(1,'systemd','{"check_id":"service","target":"shm-sample.service","interval_sec":20}'),
(1,'http','{"check_id":"http","target":"http://127.0.0.1:8766/health","interval_sec":20}'),
(1,'file','{"check_id":"heartbeat","target":"/var/lib/shm-sample/heartbeat","interval_sec":20}');
