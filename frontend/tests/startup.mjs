import { spawn } from "node:child_process";
import assert from "node:assert/strict";
import { once } from "node:events";
import { setTimeout as delay } from "node:timers/promises";
import test from "node:test";

test("production homepage serves VisualMind", { timeout: 30000 }, async () => {
  const server = spawn(process.execPath, [
    "node_modules/next/dist/bin/next", "start", "-H", "127.0.0.1", "-p", "0",
  ], { stdio: ["ignore", "pipe", "inherit"], env: { ...process.env, NO_COLOR: "1" } });
  const exited = once(server, "exit");
  let output = "";
  server.stdout.on("data", (chunk) => { output += chunk; });
  try {
    for (let i = 0; i < 100; i++) {
      if (server.exitCode !== null) throw new Error("Next.js exited during startup");
      const url = output.match(/http:\/\/127\.0\.0\.1:\d+/)?.[0];
      if (url) {
        const response = await fetch(url);
        assert.equal(response.status, 200);
        assert.match(await response.text(), /Understand Anything\./);
        return;
      }
      await delay(100);
    }
    assert.fail("Next.js did not announce its listening port");
  } finally {
    server.kill();
    await exited;
  }
});
