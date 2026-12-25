import type { RouteObject } from "react-router";
import { PlaceholderPage } from "../../app/StatusPages";
import { DebatePage } from "./debate/DebatePage";
import { EvidencePage } from "./evidence/EvidencePage";
import { GapPage } from "./gap/GapPage";
import { IntakePage } from "./intake/IntakePage";
import { PainsPage } from "./pains/PainsPage";

const page = (step: string, title: string): RouteObject => ({ path: `/projects/:pid/discovery/${step}`, element: <PlaceholderPage key={step} title={title} /> });

export const discoveryRoutes: RouteObject[] = [
  { path: "/projects/:pid/discovery/intake", element: <IntakePage /> },
  { path: "/projects/:pid/discovery/pains", element: <PainsPage /> },
  { path: "/projects/:pid/discovery/debate", element: <DebatePage /> },
  { path: "/projects/:pid/discovery/gap", element: <GapPage /> },
  { path: "/projects/:pid/discovery/evidence", element: <EvidencePage /> },
  page("concept", "概念書與方向"),
  page("style", "選視覺提案"),
  page("prototype", "可互動原型"),
];
