import { defineConfig, devices } from "@playwright/test";

const baseURL = process.env.PLAYWRIGHT_BASE_URL ?? "http://127.0.0.1:3000";
const localBaseUrlPattern = /^https?:\/\/(127\.0\.0\.1|localhost):3000$/;
const shouldStartLocalWebServer = localBaseUrlPattern.test(baseURL);

export default defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
  retries: process.env.CI ? 1 : 0,
  use: {
    baseURL,
    trace: "on-first-retry",
  },
  ...(shouldStartLocalWebServer
    ? {
        webServer: {
          command: "npm run dev -- --hostname 127.0.0.1 --port 3000",
          url: baseURL,
          reuseExistingServer: true,
          timeout: 120_000,
        },
      }
    : {}),
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
});
