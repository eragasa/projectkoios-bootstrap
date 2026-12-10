import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "@playwright/test";

const baseURL = "http://127.0.0.1:4320";
const typescriptRoot = path.dirname(fileURLToPath(import.meta.url));
const repositoryRoot = path.dirname(typescriptRoot);
const configuredChrome = process.env.PROJECTKOIOS_CHROME_EXECUTABLE?.trim();
const configuredPython = process.env.PROJECTKOIOS_BOOTSTRAP_PYTHON?.trim();
const python =
  configuredPython ||
  path.join(repositoryRoot, "python", ".venv", "bin", "python3.14");
const pythonSource = path.join(repositoryRoot, "python", "src");
const inheritedPythonPath = process.env.PYTHONPATH?.trim();
const pythonPath = inheritedPythonPath
  ? `${pythonSource}${path.delimiter}${inheritedPythonPath}`
  : pythonSource;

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
    command:
      'npm run build && "$PROJECTKOIOS_BOOTSTRAP_PYTHON" -m projectkoios.bootstrap.console.cli.browser_audit',
    env: {
      ...process.env,
      PROJECTKOIOS_BOOTSTRAP_PYTHON: python,
      PYTHONPATH: pythonPath,
    },
    url: `${baseURL}/api/project`,
    reuseExistingServer: false,
    timeout: 120_000,
    stdout: "pipe",
    stderr: "pipe",
  },
});
