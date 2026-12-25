// Runs one agent and speaks the Agent Client Protocol (ACP) with it, JSON-RPC over stdin/stdout.
import { spawn } from "node:child_process";
import { accessSync, constants } from "node:fs";
import { delimiter, join } from "node:path";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";

const SPOKEN =
  "The user talks to you by voice through a small pendant and your answer is read aloud. " +
  "Answer in the user's language, in a few short sentences, without code, tables, lists or links. " +
  "Their words come from speech recognition and may contain mistakes: if a request to change something is unclear, ask first.";

function findOnPath(name) {
  for (const dir of (process.env.PATH ?? "").split(delimiter)) {
    try {
      accessSync(join(dir, name), constants.X_OK);
      return join(dir, name);
    } catch {}
  }
  throw new Error(`${name} is not installed, or not on the PATH`);
}

export function claudeCode() {
  return {
    name: "Claude Code",
    command: process.execPath,
    args: [fileURLToPath(new URL("node_modules/@agentclientprotocol/claude-agent-acp/dist/index.js", import.meta.url))],
    env: { CLAUDE_CODE_EXECUTABLE: process.env.CLAUDE_CODE_EXECUTABLE ?? findOnPath("claude") },
    // The adapter starts in "auto" mode, where Claude acts without asking.
    askMode: "default",
    // No settings files: their allow rules would skip the approval on the pendant.
    sessionMeta: { systemPrompt: { append: SPOKEN }, claudeCode: { options: { settingSources: [] } } },
  };
}

/** The action itself, never a summary: this is what the user accepts. */
export function describe({ title, rawInput = {} }) {
  if (rawInput.command) return rawInput.command;
  const path = rawInput.file_path ?? rawInput.notebook_path;
  if (path) return `${title ?? "Change a file"}: ${path}`;
  return `${title ?? "Unknown action"} ${JSON.stringify(rawInput)}`;
}

export class Agent {
  #config; #cwd; #child; #session; #nextId = 0; #calls = new Map(); #messageId; #text = "";

  /** Asked before each action. Resolves to true to accept it once. */
  onApproval = async () => false;

  constructor(config, cwd) {
    this.#config = config;
    this.#cwd = cwd;
  }

  async start() {
    const { command, args, env } = this.#config;
    const child = spawn(command, args, { cwd: this.#cwd, env: { ...process.env, ...env }, stdio: ["pipe", "pipe", "ignore"] });
    this.#child = child;
    child.stdin.on("error", () => {});
    const gone = (error) => {
      if (this.#child !== child) return;
      this.#child = this.#session = undefined;
      for (const { reject } of this.#calls.values()) reject(error);
      this.#calls.clear();
    };
    child.on("error", gone);
    child.on("exit", () => gone(new Error(`${this.#config.name} stopped`)));
    createInterface({ input: child.stdout }).on("line", (line) => this.#receive(line));
    try {
      await this.#call("initialize", { protocolVersion: 1, clientCapabilities: {} });
      await this.newConversation();
    } catch (error) {
      this.stop();
      throw error;
    }
  }

  async newConversation() {
    if (!this.#child) return this.start();
    this.#session = undefined;
    const { sessionId } = await this.#call("session/new", { cwd: this.#cwd, mcpServers: [], _meta: this.#config.sessionMeta });
    // If this fails, the agent could act without asking: the session is never used.
    await this.#call("session/set_mode", { sessionId, modeId: this.#config.askMode });
    this.#session = sessionId;
  }

  async ask(text) {
    if (!this.#session) await this.newConversation();
    this.#text = "";
    const { stopReason } = await this.#call("session/prompt", { sessionId: this.#session, prompt: [{ type: "text", text }] });
    if (stopReason !== "end_turn" || !this.#text.trim()) throw new Error(`No answer from ${this.#config.name} (${stopReason})`);
    return this.#text.trim();
  }

  cancel() {
    if (this.#session) this.#send({ method: "session/cancel", params: { sessionId: this.#session } });
  }

  stop() {
    this.#child?.kill();
  }

  #send(message) {
    this.#child?.stdin.write(JSON.stringify({ jsonrpc: "2.0", ...message }) + "\n");
  }

  #call(method, params) {
    return new Promise((resolve, reject) => {
      if (!this.#child) return reject(new Error(`${this.#config.name} is not running`));
      const id = ++this.#nextId;
      this.#calls.set(id, { resolve, reject });
      this.#send({ id, method, params });
    });
  }

  async #receive(line) {
    let message;
    try {
      message = JSON.parse(line);
    } catch {
      return;
    }
    const { id, method, params } = message;
    if (!method) {
      const call = this.#calls.get(id);
      this.#calls.delete(id);
      if (message.error) call?.reject(new Error(message.error.message));
      else call?.resolve(message.result);
    } else if (method === "session/update") {
      this.#update(params.update);
    } else if (method === "session/request_permission") {
      const accepted = await this.onApproval(describe(params.toolCall), params.toolCall.rawInput).catch(() => false);
      // Only ever a single-use option, so that nothing is accepted for later.
      const option = params.options.find((o) => o.kind === (accepted ? "allow_once" : "reject_once"));
      this.#send({ id, result: { outcome: option ? { outcome: "selected", optionId: option.optionId } : { outcome: "cancelled" } } });
    } else if (id !== undefined) {
      this.#send({ id, error: { code: -32601, message: "Not supported" } });
    }
  }

  #update(update) {
    if (update.sessionUpdate === "agent_message_chunk" && update.content.type === "text") {
      // Keep the last message only: earlier ones are comments between two actions.
      if (update.messageId !== this.#messageId) this.#text = "";
      this.#messageId = update.messageId;
      this.#text += update.content.text;
    } else if (update.sessionUpdate === "current_mode_update" && update.currentModeId !== this.#config.askMode) {
      console.error(`${this.#config.name} left the mode that asks before acting: stopped.`);
      this.stop();
    }
  }
}
