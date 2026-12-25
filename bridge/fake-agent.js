// Stand-in ACP agent for the tests. The prompt says what to do.
import { createInterface } from "node:readline";
const send = (message) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...message }) + "\n");
const say = (text, messageId) => send({ method: "session/update", params: { update: { sessionUpdate: "agent_message_chunk", messageId, content: { type: "text", text } } } });
let mode = "auto";
let prompt;
let asked = 0;
const outcomes = [];
const end = (stopReason) => (send({ id: prompt, result: { stopReason } }), (prompt = undefined));
const permission = (command) =>
  send({
    id: `p${++asked}`,
    method: "session/request_permission",
    params: { toolCall: { title: "Terminal", rawInput: { command } }, options: [{ kind: "allow_always", optionId: "always" }, { kind: "allow_once", optionId: "once" }, { kind: "reject_once", optionId: "no" }] },
  });
createInterface({ input: process.stdin }).on("line", (line) => {
  const { id, method, params, result } = JSON.parse(line);
  if (method === "initialize") send({ id, result: {} });
  else if (method === "session/new") send({ id, result: { sessionId: "s" } });
  else if (method === "session/set_mode") {
    if (process.env.NO_MODE) return send({ id, error: { code: 1, message: "Unknown mode" } });
    mode = params.modeId;
    send({ id, result: {} });
  } else if (method === "session/prompt") {
    prompt = id;
    outcomes.length = 0;
    const text = params.prompt[0].text;
    if (text === "act") permission("rm a.txt");
    else if (text === "act twice") permission("one"), permission("two");
    else if (text === "crash") process.exit(1);
    else if (text === "leave mode") send({ method: "session/update", params: { update: { sessionUpdate: "current_mode_update", currentModeId: "auto" } } });
    else if (text !== "wait") say("Let me look.", "1"), say("Mode ", "2"), say(mode, "2"), end("end_turn");
  } else if (method === "session/cancel") {
    if (prompt !== undefined) end("cancelled");
  } else if (result?.outcome) {
    outcomes.push(result.outcome.optionId ?? "cancelled");
    if (outcomes.length === asked && prompt !== undefined) say(outcomes.join(), "3"), end("end_turn"), (asked = 0);
  }
});
