// Node unit tests for worker_lib.js (run by tests/test_worker_lib.py, or: node tests/worker_lib.test.mjs).
import assert from "node:assert/strict";
import {
  SummaryCache, cleanEdgeCompletion, countryScope, extractEntities, isStandaloneQuery,
  needsFactGuardrails, pickTemperature, FACT_GUARDRAILS,
} from "../worker_lib.js";

let passed = 0;
const test = (name, fn) => { fn(); passed++; };

// ---- entities
test("comparison", () => {
  assert.deepEqual(extractEntities("difference between TCP and UDP"), ["TCP", "UDP"]);
  assert.deepEqual(extractEntities("compare Python with Java"), ["Python", "Java"]);
  assert.deepEqual(extractEntities("India vs China"), ["India", "China"]);
});
test("multi-topic", () => {
  assert.deepEqual(extractEntities("states and cities of China and USA"), ["China", "United States"]);
  assert.deepEqual(extractEntities("tell me about china and USA"), ["china", "United States"]);  // search is case-insensitive
  assert.deepEqual(extractEntities("population of India, China and Japan"), ["India", "China", "Japan"]);
  assert.deepEqual(extractEntities("a, b, c, d and e of x").length <= 3, true);
});
test("single topic", () => {
  assert.deepEqual(extractEntities("What is the Eiffel Tower?"), ["Eiffel Tower"]);
  assert.deepEqual(extractEntities("tell me 10 facts about Japan"), ["Japan"]);
  assert.deepEqual(extractEntities(""), []);
});

// ---- cache
test("cache ttl and size", () => {
  const c = new SummaryCache(3, 1000);
  c.set("A", 1, 0); c.set("b", 2, 0); c.set("c", 3, 0);
  assert.equal(c.get("a", 10), 1);          // case-insensitive, refreshes recency
  c.set("d", 4, 10);                         // evicts the oldest ("b")
  assert.equal(c.size, 3);
  assert.equal(c.get("b", 10), undefined);
  assert.equal(c.get("a", 2000), undefined); // expired
});

// ---- country scope and guardrails
test("scope", () => {
  assert.equal(countryScope("states and cities of China and USA"), "foreign");
  assert.equal(countryScope("What is the capital of Japan?"), "foreign");
  assert.equal(countryScope("How do I file income tax?"), "india");        // no country: India default
  assert.equal(countryScope("Compare India and China GDP"), "india");      // concerns India
  assert.equal(countryScope("emergency number"), "india");
});
test("guardrails", () => {
  assert.ok(needsFactGuardrails("how many states does India have"));
  assert.ok(needsFactGuardrails("provinces of China"));
  assert.ok(!needsFactGuardrails("write a poem about rain"));
  assert.ok(FACT_GUARDRAILS.includes("28 States and 8 Union Territories"));
  assert.ok(FACT_GUARDRAILS.includes("22 mainland provinces"));
  assert.ok(FACT_GUARDRAILS.includes("50 States plus Washington, D.C."));
});
test("temperature", () => { assert.equal(pickTemperature(false), 0.15); assert.equal(pickTemperature(true), 0.25); });

// ---- prompt efficiency
test("standalone", () => {
  assert.ok(isStandaloneQuery("List the states and cities of China and USA"));
  assert.ok(isStandaloneQuery("What is the capital of Japan?"));
  assert.ok(!isStandaloneQuery("what are its advantages?"));
  assert.ok(!isStandaloneQuery("explain that again"));
  assert.ok(!isStandaloneQuery("and China?"));
});

// ---- post-processor
test("filler", () => {
  assert.equal(cleanEdgeCompletion("Certainly! India has 28 states."), "India has 28 states.");
  assert.equal(cleanEdgeCompletion("Sure, here is the complete list of every state you asked for in this answer:\n1. Goa"), "1. Goa");
  assert.equal(cleanEdgeCompletion("Here are the 28 states of India along with their capitals and some details:\n1. Goa"), "1. Goa");
});
test("crushed lists", () => {
  assert.equal(cleanEdgeCompletion("States:1. Uttar Pradesh2. Bihar3. Goa"), "States:\n1. Uttar Pradesh\n2. Bihar\n3. Goa");
  assert.equal(cleanEdgeCompletion("Intro text.Major cities in China:1. Beijing2. Shanghai"),
    "Intro text.\n\nMajor cities in China:\n1. Beijing\n2. Shanghai");
  assert.equal(cleanEdgeCompletion("Provinces of China:\n1. Anhui\n2. Fujian\nCities of the USA:\n1. Chicago"),
    "Provinces of China:\n1. Anhui\n2. Fujian\n\nCities of the USA:\n1. Chicago");
});
test("decimals, versions and dates are protected", () => {
  for (const s of ["Use Python 3.12 or 3.10 for this.", "Independence Day is 15.08.1947 in DD.MM.YYYY.",
                   "Pi is about 3.14 and e is 2.71.", "During COVID19. The rules changed."]) {
    assert.equal(cleanEdgeCompletion(s), s);
  }
});

// ---- end to end through worker.js with fake Workers AI and a fake Wikipedia
const { default: worker } = await import("../worker.js");
let wikiCalls = 0;
globalThis.fetch = async (url) => {
  wikiCalls++;
  const u = String(url);
  if (u.includes("list=search")) {
    const term = decodeURIComponent(u.match(/srsearch=([^&]+)/)[1]);
    return new Response(JSON.stringify({ query: { search: [{ title: term }] } }));
  }
  const title = decodeURIComponent(u.split("/summary/")[1]).replace(/_/g, " ");
  return new Response(JSON.stringify({ title, extract: `${title} summary.` }));
};
let seen = null;
const env = { AI: { run: async (model, input) => { seen = { model, input }; return { response: "Sure, here is it:\nProvinces:1. Anhui2. Fujian" }; } },
              ASSETS: { fetch: async () => new Response("asset") } };
const ask = async (prompt, history = []) => {
  const req = new Request("https://tiny-brain.working-ai.workers.dev/ai-fallback", {
    method: "POST", headers: { Origin: "https://tiny-brain.working-ai.workers.dev", "CF-Connecting-IP": "1.2.3.4" },
    body: JSON.stringify({ prompt, history }) });
  return (await worker.fetch(req, env)).json();
};
const oldTurns = [{ role: "user", content: "What is Docker?" }, { role: "assistant", content: "Docker packages apps." }];

await (async () => {
  const out = await ask("List the states and cities of China and USA", oldTurns);
  const sys = seen.input.messages[0].content;
  assert.equal(out.completion, "Provinces:\n1. Anhui\n2. Fujian");
  assert.ok(sys.includes("COUNTRY SCOPE") && !sys.includes("OFFICIAL INDIAN HELPLINES") && !sys.includes("CURRENCY, UNITS"));
  assert.ok(sys.includes("22 mainland provinces"));
  assert.ok(sys.includes('Wikipedia - "China"') && sys.includes('Wikipedia - "United States"'));
  assert.equal(seen.input.temperature, 0.15);
  assert.equal(seen.input.messages.length, 2, "standalone question must drop stale prior turns");
  assert.equal(wikiCalls, 4);
  passed++;

  await ask("List the states and cities of China and USA");
  assert.equal(wikiCalls, 4, "second lookup must come from the cache");
  passed++;

  await ask("what are its advantages?", oldTurns);
  assert.equal(seen.input.messages.length, 4, "a follow-up keeps its earlier turns");
  const sys2 = seen.input.messages[0].content;
  assert.ok(sys2.includes("INDIA-FIRST") && sys2.includes("OFFICIAL INDIAN HELPLINES"));
  passed++;

  await ask("write a python function to reverse a list");
  assert.equal(seen.input.temperature, 0.25);
  passed++;
})();

console.log(`worker_lib tests passed: ${passed}`);
