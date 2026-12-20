import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { Preview } from "./Preview.js";
import "@projectkoios/core/control/console/ui/styles.css";

const root = document.getElementById("root");
if (!root) throw new Error("missing #root mount point");
createRoot(root).render(
  <StrictMode>
    <Preview />
  </StrictMode>,
);
