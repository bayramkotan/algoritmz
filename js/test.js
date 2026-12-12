// The npm package gives exactly the results of the Python desktop app (tests/golden.json).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { Rng, TOPICS, makeArray, parseArray, run } from "./index.js";

const here = dirname(fileURLToPath(import.meta.url));
const golden = JSON.parse(readFileSync(join(here, "..", "tests", "golden.json"), "utf8"));

test("random numbers match Python", () => {
  const r = new Rng(golden.rng.seed);
  assert.deepEqual(golden.rng.values.map(() => r.nextU32()), golden.rng.values);
  assert.deepEqual(makeArray({}), golden.array);
});

test("every lesson is ported", () => {
  assert.deepEqual([...TOPICS].sort(), Object.keys(golden.topics).sort());
});

for (const [topic, cases] of Object.entries(golden.topics)) {
  test(`${topic}: same results as the desktop app`, () => {
    for (const c of cases) assert.deepEqual(run(topic, c.params), c.result, JSON.stringify(c.params));
  });
}

test("bad arrays are refused", () => {
  assert.throws(() => parseArray("a, b"), /arr_bad/);
  assert.throws(() => parseArray("5"), /arr_len/);
  assert.throws(() => parseArray("5, 1000"), /arr_range/);
});
