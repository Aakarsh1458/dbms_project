import { chromium } from "playwright";
import assert from "node:assert/strict";
import { mock } from "./demo.js";

// Never forward a write to a server. Only the local frontend files are served.
const browser = await chromium.launch();
try {
  const p = await browser.newPage({ serviceWorkers: "block" });
  p.setDefaultTimeout(6000);
  const posts = [];
  await p.route("**/*", async (route) => {
    const req = route.request();
    const url = new URL(req.url());
    const path = url.pathname.slice("/api/v1".length);
    if (!url.pathname.startsWith("/api/v1/")) {
      if (req.method() === "GET" && url.origin === "http://localhost:5286")
        return route.continue();
      return route.abort();
    }
    if (req.method() === "GET")
      return route.fulfill({
        json: mock(path, Object.fromEntries(url.searchParams)),
      });
    const body = req.postDataJSON();
    posts.push({ path, body });
    if (path === "/trades/preview")
      return route.fulfill({
        json: {
          ...mock(path, {}, body),
          valid: body.players.length === 2,
          warnings: [],
        },
      });
    if (path === "/trades")
      return route.fulfill({ status: 201, json: mock("/trades/101", {}) });
    return route.fulfill({ status: 409, json: { detail: "Stale ownership" } });
  });
  await p.goto("http://localhost:5286/?page=machine");
  await p.getByLabel("Send Marcus Reed").selectOption("2");
  const button = (name) => p.getByRole("button", { name, exact: true });
  await button("Save proposal").waitFor();
  assert(await button("Save proposal").isDisabled());
  await p.getByLabel("Send Isaiah Ellis").selectOption("1");
  await button("Save proposal").click();
  await button("Execute trade").click();
  await button("Go back").click();
  assert(!posts.some((x) => x.path.endsWith("/execute")));
  assert.deepEqual(posts.find((x) => x.path === "/trades").body, {
    season_id: 2026,
    players: [
      { asset_id: 1, from_team_id: 1, to_team_id: 2 },
      { asset_id: 2, from_team_id: 2, to_team_id: 1 },
    ],
    picks: [],
  });
  await button("Execute trade").click();
  await button("Confirm").click();
  await button("Reload records").waitFor();
  assert.equal(posts.at(-1).path, "/trades/101/execute");
  assert.equal(posts.at(-1).body, null);
  console.log(
    "Passed intercepted trade requests, confirmation and conflict handling",
  );
} finally {
  await browser.close();
}
