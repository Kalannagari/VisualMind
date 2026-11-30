import { test, expect } from "@playwright/test";
for (const width of [390, 1280]) {
  test("studio and sample workspace at " + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 850 });
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toContainText(
      "Understand Anything.",
    );
    await page.getByRole("button", { name: /How do derivatives work/ }).click();
    await expect(
      page.getByLabel("What would you like to understand?"),
    ).toHaveValue("How do derivatives work?");
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.goto("/preview");
    await page.getByRole("button", { name: "Next", exact: true }).click();
    await expect(page.getByText(/planet moves sideways/)).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
  });
}
