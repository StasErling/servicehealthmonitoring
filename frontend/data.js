export const age = (time, now) => (now - Date.parse(time)) / 1000;
export function connection(last, now) {
  if (!last) return "WAIT";
  const s = age(last, now);
  return s > 300 ? "OFF" : s > 90 ? "LATE" : "ON";
}
export function availability(last, now) {
  const status = connection(last, now);
  return status === "ON" || status === "LATE" ? "ON" : "OFF";
}
export function state(m, c, now) {
  const agent = connection(m.last_seen, now);
  if (agent !== "ON") return agent;
  if (!c.executed_at) return "WAIT";
  return age(c.executed_at, now) > (c.stale_after_sec ?? 3 * c.interval_sec)
    ? "OLD"
    : c.status;
}
export function validate(data) {
  const date = (t) => typeof t === "string" && Number.isFinite(Date.parse(t));
  const valid = data?.machines?.every?.(
    (m) =>
      m.hostname &&
      m.id != null &&
      (m.last_seen === null || date(m.last_seen)) &&
      m.checks.every(
        (c) =>
          c.check_id != null &&
          c.target &&
          ["http", "systemd", "file"].includes(c.check_type) &&
          c.interval_sec > 0 &&
          (c.executed_at === null ||
            (date(c.executed_at) &&
              ["OK", "FAIL", "ERROR"].includes(c.status))),
      ),
  );
  if (
    !valid ||
    !Array.isArray(data.history) ||
    !data.history.every(
      (h) =>
        date(h.timestamp) &&
        ["ok", "fail", "error"].every(
          (k) => Number.isInteger(h[k]) && h[k] >= 0,
        ),
    )
  )
    throw Error("Неверный формат данных");
  return data;
}
export function demo(now, interval = 20) {
  const iso = (s) => new Date(now - s * 1000).toISOString();
  const hosts = [
    "api-prod-01",
    "db-master-01",
    "web-prod-02",
    "backup-01",
    "cache-01",
    "worker-02",
    "auth-01",
    "proxy-01",
    "web-prod-01",
    "db-replica-01",
    "queue-01",
    "storage-01",
  ];
  const machines = hosts.map((hostname, i) => {
    const phase = (i * 7) % interval;
    const seconds =
      hostname === "storage-01"
        ? 430
        : ((now + phase * 1000) % (interval * 1000)) / 1000;
    return {
      id: i + 1,
      hostname,
      last_seen: iso(seconds),
      checks: ["http", "systemd", "file"].map((check_type, j) => {
        const status =
          (i === 0 && j === 0) || (i === 2 && j === 1)
            ? "FAIL"
            : i === 3 && j === 2
              ? "ERROR"
              : "OK";
        return {
          check_id: i + "-" + j,
          check_type,
          target: [
            "http://" + hostname + ":8080/health",
            [
              "api",
              "postgresql",
              "nginx",
              "cron",
              "redis",
              "worker",
              "auth",
              "nginx",
              "nginx",
              "postgresql",
              "rabbitmq",
              "minio",
            ][i],
            "/var/run/heartbeat",
          ][j],
          status,
          executed_at: iso(seconds + j * 3),
          interval_sec: interval,
          message:
            status === "OK"
              ? ""
              : i === 0
                ? "HTTP 503 вместо 200"
                : i === 2
                  ? "Служба nginx остановлена"
                  : "Нет доступа к файлу",
        };
      }),
    };
  });
  const history = Array.from({ length: 1441 }, (_, i) => {
    const t = Math.floor(now / 60000) - 1440 + i;
    const fail = Math.round(
      2 +
        Math.sin(t * 0.21) +
        Math.sin(t * 0.059) +
        4 * Math.max(0, Math.sin(t * 0.083)) ** 9,
    );
    const error = Math.round(1 + Math.sin(t * 0.14));
    return {
      timestamp: new Date(t * 60000).toISOString(),
      ok: 33 - fail - error,
      fail,
      error,
    };
  });
  history[1440] = { timestamp: iso(0), ok: 30, fail: 2, error: 1 };
  return { machines, history };
}
