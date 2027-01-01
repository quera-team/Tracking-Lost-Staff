// Run the actual React application with a local, deterministic API double.
import assert from "node:assert/strict";
import { chromium } from "playwright-core";
import { createServer } from "vite";

const server = await createServer({
  envDir: false,
  server: { host: "127.0.0.1", port: 0 },
  define: {
    "import.meta.env.VITE_CATEGORY_PATH": JSON.stringify("/test-categories"),
    "import.meta.env.VITE_TRIP_REQUIRED": JSON.stringify("true"),
  },
});
let browser;
try {
  await server.listen();
  browser = await chromium.launch(
    process.env.BROWSER_PATH ? { executablePath: process.env.BROWSER_PATH } : { channel: "chrome" },
  );
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  page.setDefaultTimeout(15000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const user = {
    id: crypto.randomUUID(),
    email: "test@example.com",
    display_name: "مسافر",
    role: "PASSENGER",
    is_active: true,
  };
  const trip = {
    id: crypto.randomUUID(),
    route: "ونک به تجریش",
    started_at: new Date().toISOString(),
  };
  const category = { id: crypto.randomUUID(), title: "کیف" };
  const writes = [];
  const items = [];
  await page.route("**/api/v1/**", (route) => {
    const req = route.request();
    const path = new URL(req.url()).pathname.slice("/api/v1".length);
    const respond = (json, status = 200) => route.fulfill({ json, status });
    switch (path) {
      case "/auth/login":
        return respond({ user, access_token: "test" });
      case "/me":
        return respond(user);
      case "/trips":
        return respond({ items: [trip] });
      case "/test-categories":
        return respond({ items: [category] });
      case "/cases": {
        if (req.method() === "GET") return respond({ items, next_cursor: null });
        const body = req.postDataJSON();
        writes.push({ body, key: req.headers()["idempotency-key"] });
        if (writes.length === 1) {
          items.push({
            id: crypto.randomUUID(),
            title: body.title,
            case_number: "LF-123",
            item: { category_id: category.id, category: category.title },
            status: "AI_ACTIVE",
            priority: "NORMAL",
            created_at: new Date().toISOString(),
            version: 1,
          });
          return route.abort("failed");
        }
        return respond(items[0], 201);
      }
      default:
        errors.push(path);
        return route.abort();
    }
  });
  const click = (name) => page.getByRole("button", { name, exact: true }).click();
  await page.goto(server.resolvedUrls.local[0]);
  await page.locator("[type=email]").fill(user.email);
  await page.locator("[type=password]").fill("test-only");
  await click("ورود");
  await click("ثبت اولین گزارش");
  await click("ادامه و ثبت مشخصات");
  await page.locator("#category").selectOption(category.id);
  await page.locator("#title").fill("کیف مسافر");
  await page.locator("#description").fill("روی صندلی");
  await click("ثبت گزارش");
  await click("بررسی گزارش‌های من");
  await page.getByText("کیف مسافر", { exact: true }).waitFor();
  await click("بازگشت به گزارش در انتظار تأیید");
  await click("تلاش دوباره با همین اطلاعات");
  await click("مشاهده گزارش‌های من");
  await page.locator("tbody tr").first().waitFor();
  assert.equal(await page.locator("tbody tr").count(), 1);
  assert.equal(writes.length, 2);
  assert.ok(writes[0].key && writes[0].body.initial_message.client_message_id);
  assert.equal(writes[0].body.trip_id, trip.id);
  assert.equal(writes[0].body.category_id, category.id);
  assert.deepEqual(writes[1], writes[0]);
  assert.deepEqual(errors, []);
  console.log("PASS browser: report form, lost response, list check, same-key retry, receipt");
} finally {
  await browser?.close();
  await server.close();
}
