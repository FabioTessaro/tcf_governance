// What tcf_governance renders in the portal (CT-REG, guide 33). The id equals the
// `portal_apps` hook id in tcf_governance/hooks.py (CT-REG-003). Routes come from
// the features (features/<feature>/routes.ts), views lazy-loaded.
import { defineApp } from "@sdk";

export default defineApp({
  id: "tcf_governance",
  title: "tcf_governance.app.title",
  icon: "apps",
  basePath: "/tcf-governance",
  navigation: [],
  routes: [],
  recordRoutes: {},
});
