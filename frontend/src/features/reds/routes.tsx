import type { RouteObject } from "react-router-dom";
import { RequirePath } from "../../shared/components/RequirePath";
import { R1RedesignListPage } from "./pages/R1RedesignListPage";
import { R2NewProposalPage } from "./pages/R2NewProposalPage";
import { R3ProposalPage } from "./pages/R3ProposalPage";

export const redsRoutes: RouteObject[] = [
  { path: "projects/:pid/redesign", element: (
      <RequirePath path="one_to_hundred">
        <R1RedesignListPage />
      </RequirePath>
    ) },
  { path: "projects/:pid/redesign/new", element: (
      <RequirePath path="one_to_hundred">
        <R2NewProposalPage />
      </RequirePath>
    ) },
  { path: "projects/:pid/redesign/:proposalId", element: (
      <RequirePath path="one_to_hundred">
        <R3ProposalPage />
      </RequirePath>
    ) },
];
