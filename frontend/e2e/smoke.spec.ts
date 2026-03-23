import { expect, test, type Page } from "@playwright/test";

test("public website smoke flow", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByTestId("home-hero-title")).toBeVisible();

  const demoLink = page.getByTestId("home-demo-link").first();
  await expect(demoLink).toBeVisible();
  const demoHref = await demoLink.getAttribute("href");
  expect(demoHref).toBeTruthy();
  expect(demoHref ?? "").toMatch(/^(https?:\/\/|mailto:)/);

  for (const route of ["/funktionen", "/preise", "/kontakt", "/impressum", "/datenschutz", "/login"]) {
    const response = await page.goto(route);
    expect(response?.ok()).toBeTruthy();
  }
});

test("login and dashboard smoke flow", async ({ page }) => {
  await login(page);
  await expect(page).toHaveURL(/\/dashboard/);
  await expect(page.getByTestId("page-title")).toBeVisible();
});

test("extended pilot smoke flow", async ({ page }) => {
  await login(page);

  await page.getByTestId("nav-imports").click();
  await expect(page).toHaveURL(/\/imports/);
  await expect(page.getByTestId("page-title")).toBeVisible();

  const now = Date.now();
  const matchType = `E2E Type ${now}`;
  const start = new Date(now + 7 * 24 * 60 * 60 * 1000);
  const end = new Date(start.getTime() + 30 * 60 * 1000);
  const csv = [
    "external_id,patient_first_name,patient_last_name,patient_email,appointment_type,start_time,end_time,provider_name,location_name",
    `e2e-${now},E2E,Patient,e2e+${now}@example.com,${matchType},${start.toISOString()},${end.toISOString()},Dr. Keller,Main Office`,
  ].join("\n");

  await page.getByTestId("import-file").setInputFiles({
    name: "appointments.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(csv, "utf-8"),
  });
  await page.getByTestId("import-start").click();
  await expect(page.getByTestId("import-detail")).toBeVisible();

  await page.getByTestId("nav-waitlist").click();
  await expect(page).toHaveURL(/\/waitlist/);
  await expect(page.getByTestId("page-title")).toBeVisible();
  await page.locator("select").first().selectOption({ index: 1 });
  await page.getByTestId("waitlist-appointment-type").fill(matchType);
  await page.getByTestId("waitlist-submit").click();
  await expect(page.getByText(matchType)).toBeVisible();

  await page.getByTestId("nav-appointments").click();
  await expect(page).toHaveURL(/\/appointments/);
  await expect(page.getByTestId("page-title")).toBeVisible();
  const targetRow = page.locator("tbody tr").filter({ hasText: matchType }).first();
  await expect(targetRow).toBeVisible();
  await targetRow.locator('[data-testid^="appointment-open-slot-"]').first().click();

  const offerToken = await waitForOfferToken(page);
  expect(offerToken).toBeTruthy();

  await page.goto(`/public/offer/${offerToken}`);
  const offerAcceptButton = page.getByTestId("public-offer-accept");
  await expect(offerAcceptButton).toBeVisible();
  await expect(offerAcceptButton).toBeEnabled();
  await offerAcceptButton.click();
  await expect(offerAcceptButton).toBeDisabled();

  await page.goto("/settings");
  await expect(page).toHaveURL(/\/settings/);
  await expect(page.getByTestId("page-title")).toBeVisible();
  const offerSubject = `E2E Offer Subject ${now}`;
  await page.getByTestId("settings-offer-subject").fill(offerSubject);
  await page.getByTestId("settings-save").click();
  await expect(page.getByText("Einstellungen gespeichert.")).toBeVisible();
  await page.reload();
  await expect(page.getByTestId("settings-offer-subject")).toHaveValue(offerSubject);

  await runPublicRsvpChecks(page);
});

async function login(page: Page) {
  await page.goto("/login");
  await page.getByTestId("login-email").fill("admin@fillslot.local");
  await page.getByTestId("login-password").fill("password123");
  await page.getByTestId("login-submit").click();
}

async function waitForOfferToken(page: Page): Promise<string | null> {
  for (let i = 0; i < 20; i += 1) {
    const response = await page.request.get("/api/v1/offers");
    if (response.ok()) {
      const body = (await response.json()) as {
        items: Array<{ token: string; status: string }>;
      };
      const sent = body.items.find((item) => item.status === "sent");
      if (sent) {
        return sent.token;
      }
    }
    await page.waitForTimeout(500);
  }
  return null;
}

async function runPublicRsvpChecks(page: Page): Promise<void> {
  const confirmToken = process.env.PLAYWRIGHT_RSVP_CONFIRM_TOKEN;
  const cancelToken = process.env.PLAYWRIGHT_RSVP_CANCEL_TOKEN;
  if (!confirmToken || !cancelToken) {
    test.info().annotations.push({
      type: "warning",
      description: "PLAYWRIGHT_RSVP_CONFIRM_TOKEN / PLAYWRIGHT_RSVP_CANCEL_TOKEN missing, skipped RSVP checks.",
    });
    return;
  }

  await page.goto(`/public/rsvp/${confirmToken}`);
  await expect(page.getByTestId("public-rsvp-confirm")).toBeVisible();
  await page.getByTestId("public-rsvp-confirm").click();
  await expect(page.getByText(/Terminstatus:/i)).toBeVisible();

  await page.goto(`/public/rsvp/${cancelToken}`);
  await expect(page.getByTestId("public-rsvp-cancel")).toBeVisible();
  await page.getByTestId("public-rsvp-cancel").click();
  await expect(page.getByText(/Terminstatus:/i)).toBeVisible();

  await page.goto("/public/rsvp/invalid-token-smoke");
  await expect(page.getByTestId("public-rsvp-confirm")).toHaveCount(0);
  await expect(page.getByTestId("public-rsvp-cancel")).toHaveCount(0);
}
