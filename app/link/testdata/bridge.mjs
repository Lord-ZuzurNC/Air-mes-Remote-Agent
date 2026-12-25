// The real bridge with its fake agent. Prints its port, then stops with its stdin.
import { fileURLToPath } from "node:url";
import { Agent } from "../../../bridge/agent.js";
import { createBridge } from "../../../bridge/bridge.js";

const fake = fileURLToPath(new URL("../../../bridge/fake-agent.js", import.meta.url));
const agent = new Agent({ name: "Fake", command: process.execPath, args: [fake], env: {}, askMode: "default" }, process.cwd());
await agent.start();
const server = createBridge(agent, "secret").listen(Number(process.argv[2] ?? 0), "127.0.0.1", () => console.log(server.address().port));
process.stdin.on("end", () => (agent.stop(), process.exit())).resume();
