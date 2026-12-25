import { Fragment, type ReactNode } from "react";
import { type RouteObject, useParams } from "react-router";
import { ConceptPage } from "./concept/ConceptPage";
import { DebatePage } from "./debate/DebatePage";
import { EvidencePage } from "./evidence/EvidencePage";
import { GapPage } from "./gap/GapPage";
import { PrototypePage } from "./prototype/PrototypePage";
import { StylePage } from "./style/StylePage";
import { IntakePage } from "./intake/IntakePage";
import { PainsPage } from "./pains/PainsPage";

/** 換專案時整頁重掛：勾選、草稿、開著的對話框不會帶到另一個專案。 */
function PerProject({ children }: { children: ReactNode }) {
  return <Fragment key={useParams().pid}>{children}</Fragment>;
}

export const discoveryRoutes: RouteObject[] = [
  { path: "/projects/:pid/discovery/intake", element: <PerProject><IntakePage /></PerProject> },
  { path: "/projects/:pid/discovery/pains", element: <PerProject><PainsPage /></PerProject> },
  { path: "/projects/:pid/discovery/debate", element: <PerProject><DebatePage /></PerProject> },
  { path: "/projects/:pid/discovery/gap", element: <PerProject><GapPage /></PerProject> },
  { path: "/projects/:pid/discovery/evidence", element: <PerProject><EvidencePage /></PerProject> },
  { path: "/projects/:pid/discovery/concept", element: <PerProject><ConceptPage /></PerProject> },
  { path: "/projects/:pid/discovery/style", element: <PerProject><StylePage /></PerProject> },
  { path: "/projects/:pid/discovery/prototype", element: <PerProject><PrototypePage /></PerProject> },
];
