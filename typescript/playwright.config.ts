import { tmpdir } from "node:os";
import path from "node:path";
import { defineConfig } from "@playwright/test";

const baseURL = "http://127.0.0.1:4320";
const configuredChrome = process.env.PROJECTKOIOS_CHROME_EXECUTABLE?.trim();

export default defineConfig({
  testDir: "./apps/control/console/tests/e2e",
  outputDir: path.join(tmpdir(), "projectkoios-bootstrap-control-console-e2e"),
  fullyParallel: false,
  workers: 1,
  timeout: 45_000,
  expect: { timeout: 10_000 },
  reporter: [["line"]],
  use: {
    baseURL,
    headless: true,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "off",
    ...(configuredChrome
      ? { launchOptions: { executablePath: configuredChrome } }
      : { channel: "chrome" }),
  },
  webServer: {
    command: "npm run build && ../python/.venv/bin/python ../python/tests/projectkoios/bootstrap/console/browser_audit_server.py",
    url: `${baseURL}/api/project`,
    reuseExistingServer: false,
    timeout: 120_000,
    stdout: "pipe",
    stderr: "pipe",
  },
});
