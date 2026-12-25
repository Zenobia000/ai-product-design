import type { RouteObject } from "react-router";
import { PlaceholderPage } from "../../app/StatusPages";

const page = (step: string, title: string): RouteObject => ({ path: `/projects/:pid/discovery/${step}`, element: <PlaceholderPage key={step} title={title} /> });

export const discoveryRoutes: RouteObject[] = [
  page("intake", "反問補齊需求"),
  page("pains", "痛點收集"),
  page("debate", "人設辯論"),
  page("gap", "競品缺口與專家問卷"),
  page("evidence", "真人證據"),
  page("concept", "概念書與方向"),
  page("style", "選視覺提案"),
  page("prototype", "可互動原型"),
];
