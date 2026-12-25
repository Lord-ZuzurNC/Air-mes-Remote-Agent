// Talks to a running bridge from the terminal, in place of the app: node ask.js "your question"
import { createInterface } from "node:readline/promises";
import { Readable } from "node:stream";
import { readToken } from "./bridge.js";

const base = `http://${process.env.ARA_HOST ?? "127.0.0.1"}:${process.env.ARA_PORT ?? 8765}`;
const post = (path, body) =>
  fetch(base + path, { method: "POST", headers: { authorization: `Bearer ${readToken()}` }, body: JSON.stringify(body) });

const text = process.argv.slice(2).join(" ");
const response = await post(text === "--new" ? "/new" : "/ask", { text });
if (!response.ok || text === "--new") {
  console.log(response.ok ? "New conversation." : (await response.json()).error);
  process.exit(response.ok ? 0 : 1);
}

const terminal = createInterface({ input: process.stdin, output: process.stdout });
let question;
for await (const line of createInterface({ input: Readable.fromWeb(response.body) })) {
  const event = JSON.parse(line);
  if (event.type === "approval") {
    question = new AbortController();
    terminal
      .question(`\nThe agent wants to do this:\n  ${event.action}\n  ${JSON.stringify(event.details)}\nAccept once? [y/N] `, { signal: question.signal })
      .then((answer) => post("/approval", { number: event.number, accept: /^y(es)?$/i.test(answer.trim()) }))
      .catch(() => {});
  } else if (event.type === "approval_closed") {
    question?.abort();
    if (!event.accepted) console.log("Refused.");
  } else if (event.type === "answer") console.log(`\n${event.text}`);
  else if (event.type === "error") console.log(`\nError: ${event.message}`);
}
terminal.close();
