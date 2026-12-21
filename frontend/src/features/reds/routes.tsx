import type { RouteObject } from "react-router-dom";
import { R1RedesignListPage } from "./pages/R1RedesignListPage";
import { R2NewProposalPage } from "./pages/R2NewProposalPage";
import { R3ProposalPage } from "./pages/R3ProposalPage";

export const redsRoutes: RouteObject[] = [
  { path: "projects/:pid/redesign", element: <R1RedesignListPage /> },
  { path: "projects/:pid/redesign/new", element: <R2NewProposalPage /> },
  { path: "projects/:pid/redesign/:proposalId", element: <R3ProposalPage /> },
];
