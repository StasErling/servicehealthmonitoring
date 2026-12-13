import test from "node:test";
import assert from "node:assert/strict";
import { demo, validate, state, availability, connection } from "./data.js";
const n = Date.now(),
  ago = (t) => new Date(n - t * 1000).toISOString();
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
