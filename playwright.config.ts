import { defineConfig, devices } from "@playwright/test";

const iPhone = devices["iPhone 15"];

export default defineConfig({
  testDir: "e2e",
  timeout: 60_000,
  use: { baseURL: "http://localhost:4173", trace: "off" },
  webServer: { command: "npm run build && npm run preview -- --port 4173", port: 4173, reuseExistingServer: true, timeout: 180_000 },
  projects: [
    {
      name: "iphone-15",
      // iPhone viewport/touch/UA, rendered in Chromium so it runs on Windows and Linux CI.
      use: {
        ...iPhone,
        defaultBrowserType: "chromium",
        launchOptions: process.env.PW_CHROMIUM_PATH ? { executablePath: process.env.PW_CHROMIUM_PATH } : {},
      },
    },
  ],
});
