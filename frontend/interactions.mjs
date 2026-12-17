import { chromium } from "playwright";
import assert from "node:assert/strict";
const browser = await chromium.launch();
try {
  const p = await browser.newPage({
    viewport: { width: 1366, height: 920 },
    reducedMotion: "reduce",
    deviceScaleFactor: 0.65,
  });
  p.setDefaultTimeout(6000);
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  p.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  const goto = async (page) => {
    await p.goto("http://localhost:5286/?demo=1&page=" + page);
    await p.waitForSelector("section,form");
  };
  const click = (name) => p.getByRole("button", { name, exact: true }).click();
  const shot = async (name) => {
    await p.waitForTimeout(450);
    await p.screenshot({ path: "/tmp/pro-" + name + ".png", fullPage: true });
  };
  const noOverflow = async () =>
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      p.url(),
    );
  await goto("dashboard");
  await shot("home");
  await click("Customize overview");
  await p.getByLabel("Salary coverage", { exact: true }).uncheck();
  await click("Done");
  assert.equal(
    await p.getByRole("heading", { name: "Salary coverage" }).count(),
    0,
  );
  await click("Toggle sidebar");
  await click("Switch theme");
  await goto("players");
  await p.waitForSelector("html.compact[data-theme=light]");
  await click("Toggle sidebar");
  await click("List view");
  await click("Grid view");
  await click("Preview Marcus Reed");
  await p.getByRole("dialog").waitFor();
  await p.keyboard.press("Escape");
  await click("Favorite Marcus Reed");
  for (const name of [
    "Marcus Reed",
    "Isaiah Ellis",
    "Darius Brooks",
    "Andre Hart",
  ])
    await click("Compare " + name);
  await shot("players");
  await p.getByText("Compare (4/4)").click();
  await p.locator(".versus polygon").first().waitFor();
  assert.equal(await p.locator("tbody tr").count(), 4);
  await shot("comparison");
  await p.setViewportSize({ width: 375, height: 860 });
  await noOverflow();
  await click("Switch theme");
  await p.keyboard.press("Control+k");
  await p.getByLabel("Search terms").fill("Marcus");
  await p.locator(".results a").first().waitFor();
  await p.getByLabel("Search terms").press("Enter");
  await p.locator(".profile").waitFor();
  await goto("reports");
  await click("Load salary distribution");
  await p.getByText("11 of 12 roster entries", { exact: false }).waitFor();
  const file = p.waitForEvent("download");
  await click("CSV · 7 rows");
  const download = await file;
  assert.match(download.suggestedFilename(), /salary-distribution-2026/);
  const lines = [];
  for await (const chunk of await download.createReadStream())
    lines.push(chunk);
  assert.equal(Buffer.concat(lines).toString().trim().split("\n").length, 8);
  await noOverflow();
  await p.setViewportSize({ width: 1366, height: 920 });
  await shot("reports");
  await goto("machine");
  await p
    .locator('[data-asset="players:1:1"]')
    .dragTo(p.locator('[data-team="2"]'));
  const select = p.getByLabel("Send Marcus Reed");
  assert.equal(await select.inputValue(), "2");
  await click("Undo");
  assert.equal(await select.inputValue(), "0");
  await click("Redo");
  await click("Save draft");
  await p.reload();
  await click("Restore draft");
  assert.equal(await select.inputValue(), "2");
  await shot("trade");
  await goto("dashboard");
  await p.getByText("Watchlist", { exact: true }).waitFor();
  await noOverflow();
  assert.deepEqual(errors, []);
  console.log(
    "Passed theme, widgets, compact navigation, favorites, comparison, search, export, drag and draft history",
  );
} finally {
  await browser.close();
}
