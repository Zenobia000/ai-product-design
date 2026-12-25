/** 線 B（工程開發2）擁有 features/iteration。 */
import type { RouteObject } from "react-router";
import { ClosingPage } from "./ClosingPage";
import { DonePage } from "./DonePage";
import { ProposalsPage } from "./ProposalsPage";
import { RevisingPage } from "./RevisingPage";

export const iterationRoutes: RouteObject[] = [
  { path: "/projects/:pid/iteration/proposals", element: <ProposalsPage /> },
  { path: "/projects/:pid/iteration/revising", element: <RevisingPage /> },
  { path: "/projects/:pid/iteration/revisions/:v", element: <DonePage /> },
  { path: "/projects/:pid/iteration/closing-prd", element: <ClosingPage /> },
];
