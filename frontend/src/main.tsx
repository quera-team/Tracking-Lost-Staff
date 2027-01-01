import { createRoot } from "react-dom/client";
import "@fontsource-variable/vazirmatn";
import "./styles.css";
import { App } from "./app/App";
import { client, reports } from "./services/http";
import { categoryPath, projectTrip, settings } from "./services/integration";
const root = document.getElementById("root");
if (root)
  createRoot(root).render(
    <App service={{ ...reports(client(), categoryPath, projectTrip), ...settings }} />,
  );
