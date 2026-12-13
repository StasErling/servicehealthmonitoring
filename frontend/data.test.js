import test from "node:test";
import assert from "node:assert/strict";
import { demo, validate, state, availability, connection } from "./data.js";
const n = Date.now(),
  ago = (t) => new Date(n - t * 1000).toISOString();
test("Общий интервал задаёт расписание проверок всех демоагентов", () => {
  for (const seconds of [15, 20, 30, 60]) {
    const snapshot = demo(0, seconds);
    for (const machine of snapshot.machines)
      for (const check of machine.checks)
        assert.equal(check.interval_sec, seconds);
    const at = (ms) => demo(ms, seconds).machines[0].checks[0].executed_at;
    assert.equal(at(0), at(seconds * 1000 - 1));
    assert.notEqual(at(0), at(seconds * 1000));
  }
});
test("Связь с агентом", () => {
  assert.deepEqual(
    [90, 91, 300, 301].map((t) => connection(ago(t), n)),
    ["ON", "LATE", "LATE", "OFF"],
  );
  assert.equal(connection(null, n), "WAIT");
});
test("Свежесть важнее предыдущего OK", () => {
  const m = { last_seen: ago(0) },
    c = { status: "OK", interval_sec: 20, executed_at: ago(60) };
  assert.equal(state(m, c, n), "OK");
  assert.equal(state(m, c, n + 1000), "OLD");
  assert.equal(state(m, c, n + 301000), "OFF");
  assert.equal(state(m, { ...c, executed_at: null }, n), "WAIT");
});
test("Формат API", () => {
  validate(demo(n));
  assert.throws(() => validate({ machines: [{}] }));
});

test("Доступность агента и свежесть проверки независимы", () => {
  assert.deepEqual(
    [90, 91, 300, 301].map((t) => availability(ago(t), n)),
    ["ON", "ON", "ON", "OFF"],
  );
  assert.equal(availability(null, n), "OFF");
  assert.equal(
    state({ last_seen: ago(91) }, { status: "OK", executed_at: ago(91) }, n),
    "LATE",
  );
});
