import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { requestPersistentStorage } from "./db/db";
import { backfillSkillStates } from "./lib/progress";
import { startTheme } from "./lib/theme";
import "./index.css";

startTheme();
void requestPersistentStorage();
void backfillSkillStates();

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
