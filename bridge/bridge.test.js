import assert from "node:assert/strict";
import { once } from "node:events";
import { createInterface } from "node:readline";
import { Readable } from "node:stream";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { Agent, describe } from "./agent.js";
import { createBridge } from "./bridge.js";

const config = { name: "Fake", command: process.execPath, args: [fileURLToPath(new URL("fake-agent.js", import.meta.url))], askMode: "default" };

async function setup(t, options) {
  const agent = new Agent(config, process.cwd());
  await agent.start();
  const server = createBridge(agent, "secret", options).listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => (agent.stop(), server.closeAllConnections(), server.close()));
  const post = (path, body, { token = "secret", signal } = {}) =>
    fetch(`http://127.0.0.1:${server.address().port}${path}`, { method: "POST", signal, headers: { authorization: `Bearer ${token}` }, body: JSON.stringify(body) });
  /** Asks, answers each approval with `accept` (undefined: no answer), returns every event. */
  const ask = async (text, accept) => {
    const events = [];
    for await (const line of createInterface({ input: Readable.fromWeb((await post("/ask", { text })).body) })) {
      const event = JSON.parse(line);
      events.push(event);
      if (event.type === "approval" && accept !== undefined) assert.equal((await post("/approval", { number: event.number, accept })).status, 200);
    }
    return events;
  };
  return { post, ask };
}

test("answers with the last message, in the mode that asks", async (t) => {
  const { ask } = await setup(t);
  assert.deepEqual(await ask("hello"), [{ type: "answer", text: "Mode default" }]);
});

test("refuses to start when the agent cannot be made to ask", async () => {
  await assert.rejects(new Agent({ ...config, env: { NO_MODE: "1" } }, process.cwd()).start(), /Unknown mode/);
});

test("stops the agent if it leaves that mode, then works again", async (t) => {
  const { ask } = await setup(t);
  assert.equal((await ask("leave mode")).at(-1).type, "error");
  assert.equal((await ask("hello")).at(-1).text, "Mode default");
});

test("accepts once, never always", async (t) => {
  const { ask } = await setup(t);
  const events = await ask("act", true);
  assert.equal(events[0].action, "rm a.txt");
  assert.equal(events.at(-1).text, "once");
});

test("anything but a clear yes is a refusal", async (t) => {
  const { ask } = await setup(t);
  assert.equal((await ask("act", false)).at(-1).text, "no");
  assert.equal((await ask("act", "true")).at(-1).text, "no");
});

test("no answer in time is a refusal", async (t) => {
  const { ask } = await setup(t, { approvalMs: 50 });
  assert.equal((await ask("act")).at(-1).text, "no");
});

test("shows one approval at a time", async (t) => {
  const { ask } = await setup(t);
  const events = await ask("act twice", true);
  assert.deepEqual(events.map((e) => e.type), ["approval", "approval_closed", "approval", "approval_closed", "answer"]);
});

test("a late or wrong approval number does nothing", async (t) => {
  const { post } = await setup(t);
  assert.equal((await post("/approval", { number: 1, accept: true })).status, 409);
});

test("checks the token and the request", async (t) => {
  const { post } = await setup(t);
  assert.equal((await post("/ask", { text: "hello" }, { token: "wrong" })).status, 401);
  assert.equal((await post("/ask", {})).status, 400);
  assert.equal((await post("/ask", null)).status, 400);
  assert.equal((await post("/ask", { text: "x".repeat(70_000) })).status, 400);
  assert.equal((await post("/other", {})).status, 404);
});

test("one question at a time; a closed connection cancels it", async (t) => {
  const { post, ask } = await setup(t, { workingMs: 20 });
  const phone = new AbortController();
  const response = await post("/ask", { text: "wait" }, { signal: phone.signal });
  assert.match(new TextDecoder().decode((await response.body.getReader().read()).value), /working/);
  assert.equal((await post("/ask", { text: "hello" })).status, 409);
  phone.abort();
  await new Promise((done) => setTimeout(done, 200));
  assert.equal((await ask("hello")).at(-1).text, "Mode default");
});

test("starts again after a crash, and for a new conversation", async (t) => {
  const { post, ask } = await setup(t);
  assert.equal((await ask("crash")).at(-1).type, "error");
  assert.equal((await ask("hello")).at(-1).text, "Mode default");
  assert.equal((await post("/new", {})).status, 200);
});

test("describes the action itself", () => {
  assert.equal(describe({ title: "Clean up", rawInput: { command: "rm -rf x" } }), "rm -rf x");
  assert.equal(describe({ title: "Write a.txt", rawInput: { file_path: "/d/a.txt", content: "x" } }), "Write a.txt: /d/a.txt");
  assert.equal(describe({ title: "Fetch", rawInput: { url: "u" } }), 'Fetch {"url":"u"}');
});
