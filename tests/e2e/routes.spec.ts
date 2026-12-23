import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

// Every navigation entry plus representative detail pages: each must render a heading and no error state.
const ROUTES = ["/", "/overview", "/ecosystem", "/atlas", "/graph", "/cross-sector", "/journeys", "/hospitals", "/outpatient", "/post-acute", "/public-health",
  "/conditions", "/facilities", "/organizations", "/industries", "/economy", "/insurance", "/statistics", "/workforce", "/supply-chain", "/medtech", "/ehr",
  "/interoperability", "/technology", "/emerging-tech", "/cyber", "/cyber-defense", "/physical-security", "/patient-safety", "/incidents", "/regulations", "/emergency",
  "/resilience", "/simulation", "/research", "/disease-intelligence", "/academy", "/reports", "/data", "/interop", "/assistant", "/assessment", "/account", "/admin",
  "/search?q=diabetes", "/browse/security", "/segments/hospitals-health-systems", "/industries/622", "/conditions/diabetes-mellitus", "/insurance/medicare",
  "/interoperability/hl7-fhir", "/journeys/prior-authorization", "/public-health/nndss", "/regulations/hipaa-security-rule", "/cyber-defense/asset-inventory",
  "/incidents/change-healthcare-2024", "/patient-safety/swiss-cheese-model", "/academy/hph-sector-foundations"];

for (const route of ROUTES) {
  test(`renders ${route}`, async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    const res = await page.goto(route);
    expect(res?.status()).toBe(200);
    await expect(page.locator("h1").first()).toBeVisible();
    await expect(page.getByText("Something went wrong")).toHaveCount(0);
    await expect(page.getByText("data service is not reachable")).toHaveCount(0);
    expect(errors, errors.join("\n")).toEqual([]);
  });
}

test("unknown records show a not-found page, not an error", async ({ page }) => {
  await page.goto("/conditions/not-a-real-condition");
  await expect(page.getByText(/not found|could not be found|doesn’t exist|does not exist/i).first()).toBeVisible();
});

for (const route of ["/overview", "/conditions/diabetes-mellitus", "/journeys/prior-authorization", "/cyber-defense", "/regulations/hipaa-security-rule", "/assessment", "/disease-intelligence", "/data", "/atlas"]) {
  for (const theme of ["light", "dark"] as const) {
    test(`no serious accessibility violations on ${route} (${theme})`, async ({ page }) => {
      await page.addInitScript((t) => localStorage.setItem("atlas.theme", t), theme);
      await page.goto(route);
      await expect(page.locator("h1").first()).toBeVisible();
      await page.waitForTimeout(1200);                       // let charts and the map finish their first paint
      const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).exclude(".maplibregl-map").exclude("[data-nextjs-dev-overlay]").exclude("nextjs-portal").analyze();
      const serious = results.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
      expect(serious.map((v) => `${v.id}: ${v.nodes.length} × ${v.nodes[0]?.html.slice(0, 160)}`)).toEqual([]);
    });
  }
}
