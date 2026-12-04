// Node unit tests for worker_lib.js and worker.js.
// Run: node --test tests/worker_lib.test.mjs   (also run by tests/test_worker_lib.py)
import { test } from "node:test";
import assert from "node:assert/strict";
import {
  SummaryCache, bucketRule, cleanEdgeCompletion, countryScope, extractEntities, isStandaloneQuery,
  mentionedCountries, needsFactGuardrails, pickTemperature, resolveOfficeTitle, selectPriorTurns, FACT_GUARDRAILS,
} from "../worker_lib.js";

// ---------------------------------------------------------------- entities
test("comparison entities", () => {
  assert.deepEqual(extractEntities("difference between TCP and UDP"), ["TCP", "UDP"]);
  assert.deepEqual(extractEntities("compare Python with Java"), ["Python", "Java"]);
  assert.deepEqual(extractEntities("India vs China"), ["India", "China"]);
});
test("multi-topic entities", () => {
  assert.deepEqual(extractEntities("states and cities of china and USA"), ["china", "United States"]);
  assert.deepEqual(extractEntities("states and cities of China and USA"), ["China", "United States"]);
  assert.deepEqual(extractEntities("population of India, China and Japan"), ["India", "China", "Japan"]);
  assert.ok(extractEntities("a, b, c, d and e of x").length <= 3);
});
test("single-topic entities", () => {
  assert.deepEqual(extractEntities("What is the Eiffel Tower?"), ["Eiffel Tower"]);
  assert.deepEqual(extractEntities("tell me 10 facts about Japan"), ["Japan"]);
  assert.deepEqual(extractEntities(""), []);
});
test("title and leader entities", () => {
  assert.deepEqual(extractEntities("pm of india"), ["Prime Minister of India"]);
  assert.deepEqual(extractEntities("who is the pm of india"), ["Prime Minister of India"]);
  assert.deepEqual(extractEntities("pm of india and dob"), ["Prime Minister of India"]);
  assert.deepEqual(extractEntities("age of pm of india and dob"), ["Prime Minister of India"]);
  assert.deepEqual(extractEntities("who is the current president of india"), ["President of India"]);
  assert.deepEqual(extractEntities("president of usa"), ["President of the United States"]);
  assert.deepEqual(extractEntities("india pm"), ["Prime Minister of India"]);
  assert.deepEqual(extractEntities("cm of maharashtra"), ["Chief Minister of Maharashtra"]);
  assert.equal(resolveOfficeTitle("states and cities of china and usa"), null);
  assert.equal(resolveOfficeTitle("history of india"), null);
});

// ---------------------------------------------------------------- cache
test("cache ttl, size and recency", () => {
  const c = new SummaryCache(3, 1000);
  c.set("A", 1, 0); c.set("b", 2, 0); c.set("c", 3, 0);
  assert.equal(c.get("a", 10), 1);          // case-insensitive, refreshes recency
  c.set("d", 4, 10);                         // evicts the oldest ("b")
  assert.equal(c.size, 3);
  assert.equal(c.get("b", 10), undefined);
  assert.equal(c.get("a", 2000), undefined); // expired
});

// ---------------------------------------------------------------- scope and guardrails
test("country scope", () => {
  assert.equal(countryScope("states and cities of China and USA"), "foreign");
  assert.equal(countryScope("What is the capital of Japan?"), "foreign");
  assert.equal(countryScope("How do I file income tax?"), "india");
  assert.equal(countryScope("Compare India and China GDP"), "india");
  assert.equal(countryScope("emergency number"), "india");
});
test("fact guardrails", () => {
  assert.ok(needsFactGuardrails("how many states does India have"));
  assert.ok(needsFactGuardrails("provinces of China"));
  assert.ok(!needsFactGuardrails("write a poem about rain"));
  assert.ok(FACT_GUARDRAILS.includes("28 States and 8 Union Territories"));
  assert.ok(FACT_GUARDRAILS.includes("22 mainland provinces"));
  assert.ok(FACT_GUARDRAILS.includes("50 States plus Washington, D.C."));
});
test("temperature", () => { assert.equal(pickTemperature(false), 0.15); assert.equal(pickTemperature(true), 0.25); });
test("standalone detection", () => {
  assert.ok(isStandaloneQuery("List the states and cities of China and USA"));
  assert.ok(!isStandaloneQuery("what are its advantages?"));
  assert.ok(!isStandaloneQuery("and China?"));
});

// ---------------------------------------------------------------- bucket chain continuity
const healthChain = [
  { role: "user", content: "What are the symptoms of dengue in India?" },
  { role: "assistant", content: "Dengue causes high fever, headache and joint pain. Call 104 or 1075 in India." },
  { role: "user", content: "How is it treated?" },
  { role: "assistant", content: "Rest, fluids and paracetamol; avoid aspirin." },
];
test("same-bucket follow-ups keep the chain, even without pronouns", () => {
  for (const q of ["list the warning signs", "explain the prevention steps", "what are the government schemes for treatment",
                   "what are its complications?", "list hospitals in Delhi"]) {
    assert.equal(selectPriorTurns(q, healthChain, "Health").length, 4, q);
  }
});
test("explicit unrelated country clears the chain", () => {
  assert.deepEqual(selectPriorTurns("states and cities of China and USA", healthChain, "Health"), []);
  assert.deepEqual(selectPriorTurns("what is the capital of Japan", healthChain, "Health"), []);
});
test("a country already in the bucket or chain is not a shift", () => {
  const chinaChain = [{ role: "user", content: "Tell me about China" }, { role: "assistant", content: "China is in East Asia." }];
  assert.equal(selectPriorTurns("list the provinces of China", chinaChain, "World Study").length, 2);
  assert.equal(selectPriorTurns("list states of the USA", [], "USA Trip").length, 0);   // no history at all
  assert.equal(selectPriorTurns("compare it with the USA", chinaChain, "").length, 2);    // pronoun follow-up
  assert.deepEqual([...mentionedCountries("USA, American and United States")], ["united states"]);
});
test("long chains are compacted to 2 anchor turns + last 6", () => {
  const long = Array.from({ length: 20 }, (_, i) => ({ role: i % 2 ? "assistant" : "user", content: `turn ${i}` }));
  const out = selectPriorTurns("explain the next step", long, "Python & DSA");
  assert.equal(out.length, 8);
  assert.deepEqual(out.map((m) => m.content), ["turn 0", "turn 1", "turn 14", "turn 15", "turn 16", "turn 17", "turn 18", "turn 19"]);
});
test("bucket rule", () => {
  assert.ok(bucketRule("Python & DSA").includes('ACTIVE BUCKET: "Python & DSA"'));
  assert.equal(bucketRule(""), "");
  assert.ok(!bucketRule('a"b\nc').includes("\n"));
});

// ---------------------------------------------------------------- post-processor
test("filler openers", () => {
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

// ---------------------------------------------------------------- end to end through worker.js
test("worker.js end to end: chain, shift, cache, scope, temperature", async () => {
  const { default: worker } = await import("../worker.js");
  let wikiCalls = 0;
  const searched = [];
  globalThis.fetch = async (url) => {
    wikiCalls++;
    const u = String(url);
    if (u.includes("list=search")) {
      const term = decodeURIComponent(u.match(/srsearch=([^&]+)/)[1]);
      searched.push(term);
      return new Response(JSON.stringify({ query: { search: [{ title: term }] } }));
    }
    const title = decodeURIComponent(u.split("/summary/")[1]).replace(/_/g, " ");
    return new Response(JSON.stringify({ title, extract: `${title} summary.` }));
  };
  let seen = null;
  const env = { AI: { run: async (model, input) => { seen = { model, input }; return { response: "Sure, here is it:\nProvinces:1. Anhui2. Fujian" }; } },
                ASSETS: { fetch: async () => new Response("asset") } };
  let ip = 0;
  const ask = async (prompt, history = [], bucket_name = "") => {
    const req = new Request("https://tiny-brain.working-ai.workers.dev/ai-fallback", {
      method: "POST", headers: { Origin: "https://tiny-brain.working-ai.workers.dev", "CF-Connecting-IP": `10.0.0.${++ip}` },
      body: JSON.stringify({ prompt, history, bucket_name }) });
    return (await worker.fetch(req, env)).json();
  };

  // Unrelated country shift: stale health turns dropped, foreign scope, guardrails, two Wikipedia entities.
  const out = await ask("List the states and cities of China and USA", healthChain, "Health");
  const sys = seen.input.messages[0].content;
  assert.equal(out.completion, "Provinces:\n1. Anhui\n2. Fujian");
  assert.ok(sys.includes("COUNTRY SCOPE") && !sys.includes("OFFICIAL INDIAN HELPLINES"));
  assert.ok(sys.includes("22 mainland provinces"));
  assert.ok(sys.includes('Wikipedia - "China"') && sys.includes('Wikipedia - "United States"'));
  assert.ok(sys.includes('ACTIVE BUCKET: "Health"'));
  assert.equal(seen.input.temperature, 0.15);
  assert.equal(seen.input.messages.length, 2, "explicit topic shift drops the old chain");
  assert.equal(wikiCalls, 4);

  // Same lookup again: served from the cache.
  await ask("List the states and cities of China and USA");
  assert.equal(wikiCalls, 4);

  // Same-bucket "list ..." follow-up without pronouns keeps the chain.
  await ask("list the warning signs", healthChain, "Health");
  assert.equal(seen.input.messages.length, 6, "system + 4 chain turns + question");
  assert.ok(seen.input.messages[0].content.includes("INDIA-FIRST"));

  // Leader question: one clean office lookup.
  await ask("age of pm of india and dob", [], "Indian Governance");
  assert.ok(searched.includes("Prime Minister of India"));
  assert.ok(seen.input.messages[0].content.includes('Wikipedia - "Prime Minister of India"'));

  // Coding keeps a slightly higher temperature.
  await ask("write a python function to reverse a list", [], "Python & DSA");
  assert.equal(seen.input.temperature, 0.25);
});
