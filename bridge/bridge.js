// HTTP server between the companion app and the agent. API: see README.md.
import { createHash, randomBytes, timingSafeEqual } from "node:crypto";
import { mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { Agent, claudeCode } from "./agent.js";

const MAX_BODY = 64 * 1024;
export const TOKEN_FILE = join(process.env.XDG_CONFIG_HOME ?? join(homedir(), ".config"), "ara-bridge", "token");

export function readToken() {
  try {
    return readFileSync(TOKEN_FILE, "utf8").trim();
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }
  const token = randomBytes(32).toString("base64url");
  mkdirSync(join(TOKEN_FILE, ".."), { recursive: true, mode: 0o700 });
  writeFileSync(TOKEN_FILE, token + "\n", { mode: 0o600, flag: "wx" });
  return token;
}

const hash = (text) => createHash("sha256").update(text).digest();

async function readJson(request) {
  let body = "";
  for await (const chunk of request.setEncoding("utf8")) {
    body += chunk;
    if (body.length > MAX_BODY) throw new Error("Too long");
  }
  const value = JSON.parse(body);
  if (value === null || typeof value !== "object") throw new Error("Not an object");
  return value;
}

export function createBridge(agent, token, { approvalMs = 65_000, workingMs = 10_000 } = {}) {
  if (!token) throw new Error("Empty token");
  const expected = hash(`Bearer ${token}`);
  let busy = false;
  let pending; // the approval on screen: { number, settle }
  let lastNumber = 0;

  const reply = (response, status, body) => response.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify(body));

  async function ask(text, response) {
    const emit = (event) => response.writable && response.write(JSON.stringify(event) + "\n");
    response.writeHead(200, { "content-type": "application/x-ndjson" });
    response.flushHeaders();
    const working = setInterval(() => emit({ type: "working" }), workingMs);
    let gone = false;
    // shortcut: a dropped connection cancels the work, until long tasks can continue without the phone
    response.on("close", () => {
      gone = true;
      pending?.settle(false);
      if (busy) agent.cancel();
    });

    let queue = Promise.resolve();
    agent.onApproval = (action, details) => {
      const asked = queue.then(() => gone ? false : new Promise((done) => {
        const number = (lastNumber = (lastNumber % 255) + 1);
        const timer = setTimeout(() => pending.settle(false), approvalMs);
        pending = {
          number,
          settle(accepted) {
            clearTimeout(timer);
            pending = undefined;
            emit({ type: "approval_closed", number, accepted });
            done(accepted);
          },
        };
        emit({ type: "approval", number, action, details });
      }));
      queue = asked;
      return asked;
    };

    try {
      emit({ type: "answer", text: await agent.ask(text) });
    } catch (error) {
      emit({ type: "error", message: error.message });
    } finally {
      busy = false;
      pending?.settle(false);
      clearInterval(working);
      response.end();
    }
  }

  return createServer(async (request, response) => {
    if (!timingSafeEqual(hash(request.headers.authorization ?? ""), expected)) return reply(response, 401, { error: "Wrong token" });
    if (request.method !== "POST") return reply(response, 405, { error: "Use POST" });
    let body;
    try {
      body = await readJson(request);
    } catch {
      return reply(response, 400, { error: "Send a JSON object of 64 kB at most" });
    }
    if (request.url === "/ask") {
      if (typeof body.text !== "string" || !body.text.trim()) return reply(response, 400, { error: "text is missing" });
      if (busy) return reply(response, 409, { error: "Already working" });
      busy = true;
      return ask(body.text, response);
    }
    if (request.url === "/approval") {
      if (!pending || pending.number !== body.number) return reply(response, 409, { error: "No such request" });
      pending.settle(body.accept === true);
      return reply(response, 200, {});
    }
    if (request.url === "/new") {
      if (busy) return reply(response, 409, { error: "Already working" });
      busy = true;
      try {
        await agent.newConversation();
        return reply(response, 200, {});
      } catch (error) {
        return reply(response, 502, { error: error.message });
      } finally {
        busy = false;
      }
    }
    reply(response, 404, { error: "Unknown address" });
  });
}

async function main() {
  const folder = process.argv[2] && resolve(process.argv[2]);
  if (!folder || !statSync(folder, { throwIfNoEntry: false })?.isDirectory()) {
    console.error("Usage: node bridge.js <folder the agent works in>");
    process.exit(2);
  }
  for (const name of ["ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"])
    if (process.env[name]) console.warn(`Warning: ${name} is set. It can be used, and billed, instead of your Claude subscription.`);

  const host = process.env.ARA_HOST ?? "127.0.0.1";
  const port = Number(process.env.ARA_PORT ?? 8765);
  const config = claudeCode();
  const agent = new Agent(config, folder);
  await agent.start();
  const server = createBridge(agent, readToken());
  const quit = () => {
    agent.stop();
    process.exit();
  };
  process.on("SIGINT", quit).on("SIGTERM", quit);
  server.on("error", (error) => {
    console.error(error.message);
    agent.stop();
    process.exit(1);
  });
  server.listen(port, host, () => {
    console.log(`${config.name} is ready in ${folder}`);
    console.log(`Address: http://${host}:${port}   Token: in ${TOKEN_FILE}`);
  });
}

if (import.meta.main)
  main().catch((error) => {
    console.error(error.message);
    process.exit(1);
  });
