import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App.js";
import "@xyflow/react/dist/style.css";
import "@projectkoios/core/control/console/ui/styles.css";

const root = document.getElementById("root");
if (!root) throw new Error("missing #root mount point");
createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
