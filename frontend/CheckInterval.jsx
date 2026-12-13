import React, { useEffect, useState } from "react";

const url = import.meta.env.VITE_CHECK_INTERVAL_URL;
const options = [15, 20, 30, 60];
const key = "shm.demo.check_interval_sec";

export function initialDemoInterval() {
  try {
    const saved = Number(localStorage.getItem(key));
    if (options.includes(saved)) return saved;
  } catch {
    // The browser may block storage.
  }
  return 20;
}

async function requestInterval(value, signal) {
  const response = await fetch(url, {
    signal,
    cache: "no-store",
    ...(value === undefined
      ? {}
      : {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ check_interval_sec: value }),
        }),
  });
  if (!response.ok) throw Error("HTTP " + response.status);
  const { check_interval_sec: interval } = await response.json();
  if (
    !options.includes(interval) ||
    (value !== undefined && interval !== value)
  )
    throw Error("Сервер не подтвердил интервал");
  return interval;
}

export default function CheckInterval({ demoMode, interval, onSave }) {
  const [current, setCurrent] = useState(demoMode ? interval : null);
  const [draft, setDraft] = useState(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    if (demoMode || !url) return;
    const controller = new AbortController();
    requestInterval(
      undefined,
      AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]),
    )
      .then(setCurrent)
      .catch(() => {
        if (!controller.signal.aborted)
          setError("Не удалось загрузить интервал.");
      });
    return () => controller.abort();
  }, [demoMode, retry]);

  async function save() {
    setSaving(true);
    setError("");
    try {
      if (demoMode) localStorage.setItem(key, String(draft));
      else await requestInterval(draft, AbortSignal.timeout(10000));
      setCurrent(draft);
      setDraft(null);
      setMessage(
        demoMode
          ? "Сохранено в этом браузере."
          : "Сервер сохранил интервал. Агенты получат его при следующем подключении.",
      );
      onSave(draft);
    } catch {
      setError(
        demoMode
          ? "Браузер заблокировал сохранение."
          : "Нет подтверждения от сервера. Проверьте подключение и повторите попытку.",
      );
    } finally {
      setSaving(false);
    }
  }

  return (
    <article className="frequency">
      <h2>Частота проверок</h2>
      <p>
        Один интервал для всех агентов. Панель запрашивает данные каждые 20
        секунд независимо от этой настройки.
      </p>
      {demoMode && (
        <p>
          Деморежим. Изменения действуют только на тестовые данные в этом
          браузере.
        </p>
      )}
      {current !== null ? (
        <section>
          <label htmlFor="frequency">Интервал проверок</label>
          <select
            id="frequency"
            value={draft ?? current}
            disabled={saving}
            onChange={(e) => {
              setDraft(Number(e.target.value));
              setError("");
              setMessage("");
            }}
          >
            {options.map((n) => (
              <option key={n} value={n}>
                {n === 60 ? "1 минута" : n + " секунд"}
              </option>
            ))}
          </select>
          <button
            disabled={saving || !draft || draft === current}
            onClick={save}
          >
            {saving ? "Сохраняем…" : "Применить ко всем"}
          </button>
        </section>
      ) : !url ? (
        <p>Управление интервалом не подключено к серверу.</p>
      ) : error ? (
        <button
          onClick={() => {
            setError("");
            setRetry((n) => n + 1);
          }}
        >
          Повторить
        </button>
      ) : (
        <p>Загрузка интервала…</p>
      )}
      {error && <p role="alert">{error}</p>}
      {message && <p role="status">{message}</p>}
    </article>
  );
}
