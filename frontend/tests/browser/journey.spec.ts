import { test, expect } from "@playwright/test";
import { randomUUID } from "node:crypto";
test.skip(
  !process.env.VISUALMIND_E2E,
  "Requires migrated PostgreSQL and browser integration server",
);
test("register, upload PDF, generate, play, ask, reopen and delete", async ({
  page,
}) => {
  await page.goto("/account/");
  await page.getByRole("button", { name: "Create an account" }).click();
  await page.getByLabel("Email").fill(randomUUID() + "@example.org");
  await page.getByLabel("Password").fill("a-test-passphrase");
  await page.getByRole("button", { name: "Register", exact: true }).click();
  await page.getByRole("link", { name: "Open studio" }).click();
  await page
    .getByLabel("What would you like to understand?")
    .fill("Explain this page.");
  await page
    .locator("input[type=file]")
    .setInputFiles("tests/browser/orbits.pdf");
  await page.getByRole("button", { name: "Explain visually" }).click();
  await expect(
    page.getByRole("heading", { name: "Orbits", exact: true }),
  ).toBeVisible({ timeout: 30000 });
  await page.getByRole("button", { name: "Play", exact: true }).click();
  await page.getByRole("button", { name: "Pause", exact: true }).click();
  await page.getByRole("button", { name: "Replay" }).click();
  await page.getByRole("button", { name: "Next scene" }).click();
  await expect(
    page.getByRole("heading", { name: "Forward motion" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Knowledge check" }).click();
  await expect(page.getByText("What bends the path?")).toBeVisible();
  await page.getByText("Check answer", { exact: true }).click();
  await expect(
    page.getByText(/Gravity accelerates objects inward/),
  ).toBeVisible();
  await page.getByRole("link", { name: "Library" }).click();
  await page.getByRole("link", { name: "Orbits" }).click();
  await expect(page.getByText("What bends the path?")).toBeVisible();
  await page.getByRole("link", { name: "Library" }).click();
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete" }).click();
  await expect(page.getByText(/No saved lessons/)).toBeVisible();
});

test("submit before sign-in preserves the question and can receive a follow-up", async ({
  page,
}) => {
  await page.goto("/");
  await page
    .getByLabel("What would you like to understand?")
    .fill("What keeps the Moon in orbit?");
  await page.getByRole("button", { name: "Explain visually" }).click();
  await page.getByRole("button", { name: "Create an account" }).click();
  await page.getByLabel("Email").fill(randomUUID() + "@example.org");
  await page.getByLabel("Password").fill(randomUUID());
  const created = page.waitForRequest(
    (req) => req.method() === "POST" && req.url().endsWith("/api/v1/lessons"),
  );
  await page.getByRole("button", { name: "Register", exact: true }).click();
  expect((await created).postDataJSON().topic).toBe(
    "What keeps the Moon in orbit?",
  );
  await page.getByLabel("Follow-up question").fill("Why does its path curve?");
  await page.getByRole("button", { name: "Ask question", exact: true }).click();
  await expect(
    page.getByText("Gravity changes direction.", { exact: true }),
  ).toBeVisible();
});
