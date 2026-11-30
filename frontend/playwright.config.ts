import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests/browser",
  workers: 1,
  use: {
    baseURL: process.env.VISUALMIND_E2E
      ? "http://127.0.0.1:3199"
      : "http://127.0.0.1:3198",
    channel: process.env.PLAYWRIGHT_CHANNEL || undefined,
  },
  webServer: process.env.VISUALMIND_E2E
    ? undefined
    : {
        command:
          "node node_modules/next/dist/bin/next start -H 127.0.0.1 -p 3198",
        url: "http://127.0.0.1:3198",
        reuseExistingServer: false,
      },
});
