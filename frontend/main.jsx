import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  IconActivityHeartbeat,
  IconLayoutDashboard,
  IconServer,
  IconChecks,
  IconAlertTriangle,
  IconRefresh,
  IconSearch,
  IconChevronRight,
  IconCircleCheck,
  IconX,
  IconDatabase,
  IconSettings,
} from "@tabler/icons-react";
import "@fontsource-variable/inter";
import "./style.css";
import CheckInterval, { initialDemoInterval } from "./CheckInterval";
import { demo, validate, state, availability, connection, age } from "./data";
const endpoint = import.meta.env.VITE_MONITOR_URL;
const results = {
  OK: "успешно",
  FAIL: "сбой сервиса",
  ERROR: "ошибка проверки",
};
const relative = new Intl.RelativeTimeFormat("ru-RU");
function checkTime(timestamp, now) {
  const seconds = Math.max(0, Math.floor(age(timestamp, now)));
  if (!seconds) return "только что";
  if (seconds < 60) return relative.format(-seconds, "second");
  if (seconds < 3600)
    return relative.format(-Math.floor(seconds / 60), "minute");
  if (seconds < 86400)
    return relative.format(-Math.floor(seconds / 3600), "hour");
  return relative.format(-Math.floor(seconds / 86400), "day");
}
const pages = ["Обзор", "Машины", "Проверки", "Проблемы", "Настройки"];
const icons = [
  IconLayoutDashboard,
  IconServer,
  IconChecks,
  IconAlertTriangle,
  IconSettings,
];
const names = {
  OK: "Работает",
  FAIL: "Проблема",
  ERROR: "Ошибка проверки",
  OFF: "Агент недоступен",
  WAIT: "Ожидание",
  LATE: "Нет свежих данных",
  OLD: "Устарело",
};
const time = (t) => new Date(t).toLocaleTimeString("ru-RU");
const elapsed = (t, n) =>
  !t
    ? "Нет данных"
    : age(t, n) < 60
      ? Math.max(0, Math.floor(age(t, n))) + " сек назад"
      : age(t, n) < 3600
        ? Math.floor(age(t, n) / 60) + " мин назад"
        : new Date(t).toLocaleString("ru-RU");
const agents = { ON: "Онлайн", OFF: "Недоступен" };
function ReportTime({ last, now }) {
  return (
    <span className="report">
      {last ? elapsed(last, now) : "Ещё нет отчётов"}
      {connection(last, now) === "LATE" && <small>Отчёт задерживается</small>}
    </span>
  );
}
function Badge({ s, agent = false }) {
  return (
    <span className={"badge " + s}>
      <i />
      {(agent ? agents : names)[s]}
    </span>
  );
}
function Chart({ data, now }) {
  const [period, set] = useState(60),
    [hover, point] = useState(null);
  const start = now - period * 60000;
  const rows = data
    .filter(
      (h) => Date.parse(h.timestamp) >= start && Date.parse(h.timestamp) <= now,
    )
    .sort((a, b) => Date.parse(a.timestamp) - Date.parse(b.timestamp));
  const max = Math.max(4, ...rows.map((h) => h.ok + h.fail + h.error));
  const top = Math.ceil(max / 4 / 5) * 20;
  const x = (h) => ((Date.parse(h.timestamp) - start) / (now - start)) * 1000;
  const series = [
    ["ok", "Успешные", "#439aff"],
    ["fail", "Сбои", "#ff627c"],
    ["error", "Ошибки", "#ffbc56"],
  ];
  const selected =
    hover === null
      ? null
      : rows.reduce(
          (a, b) =>
            !a || Math.abs(x(b) - hover) < Math.abs(x(a) - hover) ? b : a,
          null,
        );
  return (
    <article>
      <header>
        <h2>Динамика проверок</h2>
        <select
          aria-label="Период графика"
          value={period}
          onChange={(e) => set(+e.target.value)}
        >
          {[15, 60, 360, 1440].map((p, i) => (
            <option key={p} value={p}>
              {["15 минут", "Последний час", "6 часов", "24 часа"][i]}
            </option>
          ))}
        </select>
      </header>
      <div
        className="plot"
        style={{ marginLeft: "calc(" + String(top).length + "ch + 12px)" }}
      >
        {[0, 1, 2, 3, 4].map((i) => (
          <div key={i} style={{ top: i * 25 + "%" }}>
            <small>{top - (i * top) / 4}</small>
          </div>
        ))}
        <svg
          viewBox="0 0 1000 160"
          preserveAspectRatio="none"
          onPointerLeave={() => point(null)}
          onPointerMove={(e) =>
            point(
              ((e.clientX - e.currentTarget.getBoundingClientRect().left) /
                e.currentTarget.clientWidth) *
                1000,
            )
          }
        >
          {series.map(([k, label, color]) => {
            const line = rows
              .map((h) => x(h) + "," + (159 - (157 * h[k]) / top))
              .join(" ");
            return (
              rows.length > 0 && (
                <g key={k}>
                  <defs>
                    <linearGradient id={k} x2="0" y2="1">
                      <stop stopColor={color} stopOpacity=".32" />
                      <stop offset="1" stopColor={color} stopOpacity="0" />
                    </linearGradient>
                  </defs>
                  <polygon
                    points={
                      x(rows[0]) +
                      ",160 " +
                      line +
                      " " +
                      x(rows.at(-1)) +
                      ",160"
                    }
                    fill={"url(#" + k + ")"}
                  />
                  <polyline
                    points={line}
                    fill="none"
                    stroke={color}
                    strokeLinejoin="round"
                    strokeWidth="2"
                    vectorEffect="non-scaling-stroke"
                  />
                  <circle
                    cx={x(rows.at(-1))}
                    cy={159 - (157 * rows.at(-1)[k]) / top}
                    r="4"
                    fill={color}
                  />
                </g>
              )
            );
          })}
          {selected && (
            <path d={"M" + x(selected) + " 0v160"} stroke="#8895af" />
          )}
        </svg>
        {!rows.length && <center>Нет истории за период</center>}
        {selected && (
          <aside
            style={{ left: "min(" + hover / 10 + "%, calc(100% - 135px))" }}
          >
            {time(selected.timestamp)}
            {series.map(([k, l, c]) => (
              <section style={{ color: c }} key={k}>
                {l} {selected[k]}
              </section>
            ))}
          </aside>
        )}
        <footer>
          {[0, 1, 2, 3, 4].map((i) => (
            <small key={i}>
              {time(start + (i * (now - start)) / 4).slice(0, 5)}
            </small>
          ))}
        </footer>
      </div>
      <section className="legend">
        {series.map(([k, l, c]) => (
          <span key={k}>
            <i style={{ background: c }} />
            {l}
          </span>
        ))}
      </section>
    </article>
  );
}
function App() {
  const [interval, setIntervalSeconds] = useState(initialDemoInterval);
  const [page, go] = useState(0),
    [data, set] = useState(null),
    [err, error] = useState(""),
    [now, tick] = useState(Date.now),
    [refresh, update] = useState(0),
    [q, search] = useState(""),
    [filter, choose] = useState(""),
    [detail, show] = useState(null),
    [busy, loading] = useState(false);
  useEffect(() => {
    let closed = false,
      timer;
    const controller = new AbortController();
    async function read() {
      loading(true);
      try {
        let result;
        if (endpoint) {
          const res = await fetch(endpoint, {
            cache: "no-store",
            signal: AbortSignal.any([
              controller.signal,
              AbortSignal.timeout(10000),
            ]),
          });
          if (!res.ok) throw Error("HTTP " + res.status);
          result = validate(await res.json());
        } else result = demo(Date.now(), interval);
        if (!closed) {
          set({ ...result, at: Date.now() });
          error("");
          tick(Date.now());
        }
      } catch (e) {
        if (!closed) error("Не удалось обновить данные. " + e.message);
      } finally {
        if (!closed) {
          loading(false);
          timer = setTimeout(read, 20000);
        }
      }
    }
    read();
    const id = setInterval(() => tick(Date.now()), 1000);
    return () => {
      closed = true;
      controller.abort();
      clearTimeout(timer);
      clearInterval(id);
    };
  }, [refresh, interval]);
  useEffect(() => {
    const esc = (e) => {
      if (e.key === "Escape") show(null);
    };
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, []);
  const machines = data?.machines || [];
  const checks = machines.flatMap((m) =>
    m.checks.map((c) => ({ ...c, m, s: state(m, c, now) })),
  );
  const counts = ["OK", "FAIL", "ERROR"].map(
    (s) => checks.filter((c) => c.s === s).length,
  );
  const other = checks.length - counts.reduce((a, b) => a + b, 0);
  const problems = checks.filter((c) => c.s !== "OK");
  const online = machines.filter(
    (m) => availability(m.last_seen, now) === "ON",
  ).length;
  function navigate(p, f = "") {
    go(p);
    search("");
    choose(f);
    show(null);
    window.scrollTo(0, 0);
  }
  const list =
    page === 1
      ? machines.map((m) => ({ m, s: availability(m.last_seen, now) }))
      : page === 3
        ? problems
        : checks;
  const searchHint =
    page === 1 ? "Поиск по имени машины" : "Машина, адрес, служба или файл";
  const statuses = page === 1 ? agents : names;
  const columns =
    page === 1
      ? [
          "Машина",
          "Проверок",
          "Статус агента",
          "Последний отчёт",
          "Проблемы",
          "",
        ]
      : [
          "Машина",
          "Тип проверки",
          "Статус сервиса",
          "Последняя проверка",
          "Комментарий",
          "",
        ];
  const visible = list.filter(
    (c) =>
      (!filter || c.s === filter) &&
      [c.m.hostname, c.target, c.check_type, c.message]
        .join(" ")
        .toLowerCase()
        .includes(q.trim().toLowerCase()),
  );
  const active = detail && machines.find((m) => m.id === detail.id);
  const colors = ["#31d6a0", "#ff607b", "#ffb74c", "#7787a7"];
  let offset = 0;
  return (
    <>
      <nav>
        <strong>
          <IconActivityHeartbeat size={34} />
          SHM
        </strong>
        <small>МОНИТОРИНГ</small>
        {pages.map((l, i) => {
          const Icon = icons[i];
          return (
            <button
              key={i}
              className={page === i ? "current" : ""}
              title={l}
              onClick={() => navigate(i)}
            >
              <Icon />
              <span>{l}</span>
              {i === 3 && problems.length > 0 && <b>{problems.length}</b>}
            </button>
          );
        })}
        <div>
          <IconDatabase />
          <span>{endpoint ? "Данные API" : "Деморежим"}</span>
        </div>
      </nav>
      <main>
        <header>
          <h1>{pages[page]}</h1>
          <section>
            <small>{data ? "Обновлено " + time(data.at) : "Нет данных"}</small>
            <button
              aria-label="Обновить"
              disabled={busy}
              onClick={() => update(refresh + 1)}
            >
              <IconRefresh />
            </button>
          </section>
        </header>
        {err && (
          <p role="alert">
            {err} {data && "Показан последний полученный снимок."}
          </p>
        )}
        {page === 4 ? (
          <>
            <CheckInterval
              demoMode={!endpoint}
              interval={interval}
              onSave={(seconds) => {
                if (!endpoint) setIntervalSeconds(seconds);
                else update((n) => n + 1);
              }}
            />
            <article>
              <h2>Источник данных</h2>
              <p>
                {endpoint
                  ? "REST API"
                  : "Деморежим. Все машины и результаты вымышлены."}
              </p>
              <p>
                Для подключения сервера укажи VITE_MONITOR_URL в .env.local и
                перезапусти приложение.
              </p>
              <h2>Свежесть данных</h2>
              <p>
                Агент онлайн, если за последние 5 минут был отчёт. После 90
                секунд без отчёта показываем задержку. До первого отчёта и после
                5 минут тишины агент недоступен. Срок актуальности результата по
                умолчанию равен трём интервалам проверки.
              </p>
            </article>
          </>
        ) : !data ? (
          busy && "Загрузка…"
        ) : (
          <>
            {page === 0 && (
              <>
                <div className="metrics">
                  {[
                    [
                      "Машины",
                      machines.length,
                      online + " онлайн",
                      IconServer,
                      1,
                      "",
                      "#559fff",
                    ],
                    [
                      "Всего проверок",
                      checks.length,
                      "Машин в системе — " + machines.length,
                      IconChecks,
                      2,
                      "",
                      "#aa8aff",
                    ],
                    [
                      "Успешные",
                      counts[0],
                      checks.length
                        ? ((100 * counts[0]) / checks.length).toFixed(1) +
                          "% от всех"
                        : "Нет проверок",
                      IconCircleCheck,
                      2,
                      "OK",
                      colors[0],
                    ],
                    [
                      "Требуют внимания",
                      problems.length,
                      "Сбои " +
                        counts[1] +
                        " · Ошибки " +
                        counts[2] +
                        " · Нет данных " +
                        other,
                      IconAlertTriangle,
                      3,
                      "",
                      colors[1],
                    ],
                  ].map(([l, n, h, I, p, f, color]) => (
                    <button
                      key={l}
                      onClick={() => navigate(p, f)}
                      style={{ "--tone": color }}
                    >
                      <section>
                        <I />
                        {l}
                      </section>
                      <strong>{n}</strong>
                      <small>{h}</small>
                    </button>
                  ))}
                </div>
                <div className="charts">
                  <Chart data={data.history} now={data.at} />
                  <article>
                    <h2>Статусы проверок</h2>
                    <div className="distribution">
                      <div>
                        <svg viewBox="0 0 120 120">
                          <circle cx="60" cy="60" r="52" stroke="#28334b" />
                          {[...counts, other].map((n, i) => {
                            const start = offset,
                              len = (100 * n) / (checks.length || 1);
                            offset += len;
                            return (
                              n > 0 && (
                                <circle
                                  key={i}
                                  cx="60"
                                  cy="60"
                                  r="52"
                                  stroke={colors[i]}
                                  pathLength="100"
                                  strokeDasharray={
                                    Math.max(
                                      0.1,
                                      len - (len === 100 ? 0 : 0.65),
                                    ) + " 100"
                                  }
                                  strokeDashoffset={-start}
                                />
                              )
                            );
                          })}
                        </svg>
                        <center>
                          <strong>{checks.length}</strong>
                          <small>Всего</small>
                        </center>
                      </div>
                      <section>
                        {["Работает", "Сбой", "Ошибка", "Нет данных"].map(
                          (l, i) => (
                            <header key={i}>
                              <i style={{ background: colors[i] }} />
                              {l}
                              <b>{[...counts, other][i]}</b>
                            </header>
                          ),
                        )}
                      </section>
                    </div>
                  </article>
                </div>
              </>
            )}
            <article className="table">
              <header>
                <h2>
                  {page === 0 ? "Состояние сервисов" : pages[page]}{" "}
                  <small>{visible.length}</small>
                </h2>
                <section>
                  <label>
                    <IconSearch />
                    <input
                      type="search"
                      aria-label={
                        page === 1
                          ? searchHint
                          : "Поиск по машине, типу, адресу, службе, файлу или комментарию"
                      }
                      placeholder={searchHint}
                      value={q}
                      onChange={(e) => search(e.target.value)}
                    />
                  </label>
                  <select
                    aria-label={columns[2]}
                    value={filter}
                    onChange={(e) => choose(e.target.value)}
                  >
                    <option value="">Все статусы</option>
                    {Object.keys(statuses)
                      .filter((k) => page !== 3 || k !== "OK")
                      .map((k) => (
                        <option key={k} value={k}>
                          {statuses[k]}
                        </option>
                      ))}
                  </select>
                </section>
              </header>
              <div>
                <table>
                  <thead>
                    <tr>
                      {columns.map((l, i) => (
                        <th key={i}>{l}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {visible.map(({ m, s, ...c }) => (
                      <tr
                        key={JSON.stringify([m.id, c.check_id])}
                        onClick={() => show(m)}
                      >
                        <td data-label={columns[0]}>
                          <button>
                            <IconServer />
                            {m.hostname}
                          </button>
                        </td>
                        <td data-label={columns[1]}>
                          {page === 1 ? (
                            m.checks.length
                          ) : (
                            <span className="check-object">
                              {c.check_type === "http" ? "HTTP" : c.check_type}
                              <small>{c.target}</small>
                            </span>
                          )}
                        </td>
                        <td data-label={columns[2]}>
                          <Badge s={s} agent={page === 1} />
                        </td>
                        <td data-label={columns[3]}>
                          {page === 1 ? (
                            <ReportTime last={m.last_seen} now={now} />
                          ) : (
                            elapsed(c.executed_at, now)
                          )}
                        </td>
                        <td data-label={columns[4]}>
                          {page === 1
                            ? problems.filter((p) => p.m === m).length
                            : c.message || "—"}
                        </td>
                        <td data-label={columns[5]}>
                          <IconChevronRight />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {!visible.length && <p>Нет записей по заданным условиям</p>}
            </article>
          </>
        )}
      </main>
      {active && (
        <div className="shade" onClick={() => show(null)}>
          <article
            role="dialog"
            aria-modal="true"
            onClick={(e) => e.stopPropagation()}
          >
            <header>
              <h2>{active.hostname}</h2>
              <button autoFocus aria-label="Закрыть" onClick={() => show(null)}>
                <IconX />
              </button>
            </header>
            Агент <Badge agent s={availability(active.last_seen, now)} /> ·{" "}
            <ReportTime last={active.last_seen} now={now} />
            {checks
              .filter((c) => c.m === active)
              .map((c) => (
                <article key={c.check_id}>
                  <header>
                    <b>{c.check_type === "http" ? "HTTP" : c.check_type}</b>
                    <Badge s={c.s} />
                  </header>
                  <p>{c.target}</p>
                  {c.executed_at ? (
                    <small className="last-check">
                      <span>Последний результат: {results[c.status]}</span>
                      <span>
                        Последняя проверка:{" "}
                        <time
                          dateTime={c.executed_at}
                          title={new Date(c.executed_at).toLocaleString(
                            "ru-RU",
                          )}
                        >
                          {checkTime(c.executed_at, now)}
                        </time>
                      </span>
                    </small>
                  ) : (
                    <small>Ожидаем первую проверку</small>
                  )}
                  {c.message && <p>{c.message}</p>}
                </article>
              ))}
          </article>
        </div>
      )}
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
