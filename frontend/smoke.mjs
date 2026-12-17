import { chromium } from "playwright";
import assert from "node:assert/strict";
const browser = await chromium.launch();
try {
  const p = await browser.newPage();
  p.setDefaultTimeout(5000);
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  p.on("console", (msg) => {
    if (msg.type() === "error") errors.push(msg.text());
  });
  for (const width of [1366, 375]) {
    await p.setViewportSize({ width, height: 900 });
    for (const page of [
      "dashboard",
      "teams",
      "players",
      "players&id=1",
      "teams&id=1",
      "teams&id=1&tab=Payroll",
      "teams&id=1&tab=Contracts",
      "teams&id=1&tab=Draft+picks",
      "teams&id=1&tab=Trades",
      "players&search=missing",
      "admin&id=1",
      "admin&tab=Contracts",
      "contracts",
      "contracts&id=1",
      "contracts&team_id=1",
      "contracts&player_id=1",
      "draft-picks",
      "draft-picks&id=1",
      "machine",
      "trades",
      "trades&id=101",
      "agency",
      "agency&tab=Upcoming",
      "agency&tab=Expiring",
      "reports",
      "reports&tab=Positions",
      "reports&tab=Above+average",
      "admin",
      "admin&tab=Contracts&id=1",
    ]) {
      await p.goto("http://localhost:5286/?demo=1&page=" + page);
      await p.waitForSelector("section,form");
      await p.waitForFunction(() => !document.querySelector("[role=status]"));
      if (width === 375 && page === "teams") {
        await p.getByRole("button", { name: "Menu" }).click();
        await p.waitForSelector("aside button:focus");
        await p.keyboard.press("Escape");
        await p.waitForSelector("nav button:focus");
      }
      if (page === "players&id=1") await p.locator(".boxscore").waitFor();
      if (page === "players&search=missing")
        await p.getByText("No matching records").waitFor();
      if (page === "machine") {
        await p.getByLabel("Send Marcus Reed").selectOption("2");
        await p.getByText("Trade review").waitFor();
        assert(await p.getByText("Save proposal").isDisabled());
        await p.getByRole("button", { name: "Reset" }).click();
        await p.getByText("Trade review").waitFor({ state: "hidden" });
      }
      if (page.startsWith("contracts&") && !page.includes("&id="))
        assert.equal(
          await p.locator("section .row").count(),
          page.includes("player_id") ? 1 : 2,
        );
      if (
        await p.evaluate(
          () => document.documentElement.scrollWidth > innerWidth,
        )
      )
        errors.push("Overflow " + width + " " + page);
      if (page === "dashboard") {
        await p.getByRole("button", { name: /Denver Nuggets/ }).click();
        assert.match(await p.locator(".readout").innerText(), /Denver Nuggets/);
        await p.getByRole("button", { name: /Chicago Bulls/ }).click();
        assert.match(
          await p.locator(".readout").innerText(),
          /Incomplete data/,
        );
        await p.getByRole("button", { name: /Boston Celtics/ }).click();
        await p.locator(".ring").waitFor();
        await p.evaluate(() => window.scrollTo(0, 0));
        await p.waitForTimeout(900);
        await p.screenshot({
          path: "/tmp/frontoffice-" + width + ".png",
          fullPage: true,
        });
      }
    }
    console.log("Checked", width);
  }
  assert.deepEqual([...new Set(errors)], []);
} finally {
  await browser.close();
}
