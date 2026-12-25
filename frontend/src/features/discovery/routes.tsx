import type { RouteObject } from "react-router";
import { ConceptPage } from "./concept/ConceptPage";
import { DebatePage } from "./debate/DebatePage";
import { EvidencePage } from "./evidence/EvidencePage";
import { GapPage } from "./gap/GapPage";
import { PrototypePage } from "./prototype/PrototypePage";
import { StylePage } from "./style/StylePage";
import { IntakePage } from "./intake/IntakePage";
import { PainsPage } from "./pains/PainsPage";

export const discoveryRoutes: RouteObject[] = [
  { path: "/projects/:pid/discovery/intake", element: <IntakePage /> },
  { path: "/projects/:pid/discovery/pains", element: <PainsPage /> },
  { path: "/projects/:pid/discovery/debate", element: <DebatePage /> },
  { path: "/projects/:pid/discovery/gap", element: <GapPage /> },
  { path: "/projects/:pid/discovery/evidence", element: <EvidencePage /> },
  { path: "/projects/:pid/discovery/concept", element: <ConceptPage /> },
  { path: "/projects/:pid/discovery/style", element: <StylePage /> },
  { path: "/projects/:pid/discovery/prototype", element: <PrototypePage /> },
];
