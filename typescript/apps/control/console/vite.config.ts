import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const consoleRoot = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.join(consoleRoot, "src", "web");
const consoleConfig = JSON.parse(
  readFileSync(path.join(consoleRoot, "control-console.config.json"), "utf8"),
) as {
  server: { host: string; port: number };
  web: { developmentPort: number; buildDirectory: string };
};
const apiOrigin = `http://${consoleConfig.server.host}:${consoleConfig.server.port}`;

export default defineConfig({
  root: webRoot,
  plugins: [react()],
  server: {
    host: consoleConfig.server.host,
    port: consoleConfig.web.developmentPort,
    proxy: {
      "/api": apiOrigin,
    },
  },
  build: {
    outDir: path.resolve(consoleRoot, consoleConfig.web.buildDirectory),
    emptyOutDir: true,
    rollupOptions: {
      input: {
        index: path.join(webRoot, "index.html"),
        preview: path.join(webRoot, "preview.html"),
        renderer: path.join(webRoot, "renderer.html"),
      },
    },
  },
});
