import { test } from "node:test";
import assert from "node:assert/strict";
import { createMock } from "./mock.ts";
import { emptyDraft, prepare, validate } from "../src/features/reports/draft.ts";

const sara = { email: "sara@example.com", password: "demo" };
const agent = { ...sara, email: "operator@example.com" };
const newcomer = { display_name: "تست", email: "test@example.com", password: "sample" };

async function setup(scenario = "") {
  const service = createMock(scenario);
  await service.login(sara);
  const [trip] = await service.trips();
  const [category] = await service.categories();
  const input = prepare({
    title: " کیف ",
    description: "روی صندلی",
    category_id: category.id,
    trip,
  });
  return { service, input };
}

test("registration creates an empty passenger account and rejects duplicates", async () => {
  const s = createMock();
  await s.register(newcomer);
  await assert.rejects(s.register(newcomer), { code: "REGISTRATION" });
  await assert.rejects(s.login({ ...newcomer, password: "bad" }), { code: "INVALID_LOGIN" });
  const user = await s.login(newcomer);
  assert.equal(user.role, "PASSENGER");
  assert.deepEqual((await s.list()).items, []);
  assert.ok(!("password" in user));
});

test("private reads require a session and the correct role", async () => {
  const s = createMock();
  await assert.rejects(s.list(), { code: "EXPIRED" });
  await s.login(agent);
  await assert.rejects(s.list(), { code: "DENIED" });
  await assert.rejects(s.trips(), { code: "DENIED" });
  const first = await s.supportList();
  assert.ok(first.next_cursor);
  const second = await s.supportList(first.next_cursor);
  assert.equal(second.next_cursor, null);
  assert.ok(!second.items.some((row) => first.items.some((item) => item.id === row.id)));
  s.logout();
  await s.login(sara);
  await assert.rejects(s.supportList(), { code: "DENIED" });
});

test("another passenger cannot read an existing case or use its trip", async () => {
  const { service, input } = await setup();
  const report = await service.submit(input);
  service.logout();
  await service.register(newcomer);
  await service.login(newcomer);
  assert.ok(!(await service.list()).items.some((item) => item.id === report.id));
  await assert.rejects(service.submit(input), { code: "NOT_FOUND" });
});

test("identical concurrent mock submissions return one case", async () => {
  const { service, input } = await setup();
  const [a, b] = await Promise.all([service.submit(input), service.submit(input)]);
  assert.deepEqual(a, b);
  assert.equal(a.title, "کیف");
  assert.equal((await service.list()).items.filter((item) => item.id === a.id).length, 1);
  const edited = { ...input, body: { ...input.body, title: "تغییر" } };
  await assert.rejects(service.submit(edited), { code: "CONFLICT" });
});

test("timeout after insert keeps the receipt and the original message id", async () => {
  const { service, input } = await setup("timeout");
  const original = structuredClone(input);
  await assert.rejects(service.submit(input), { code: "UNCONFIRMED" });
  const receipt = await service.submit(input);
  assert.equal(receipt.id, (await service.list()).items[0].id);
  assert.deepEqual(original, input);
  assert.equal(receipt.case_number, "1042");
});

test("a rejected write has no effect and keeps the payload available", async () => {
  const { service, input } = await setup("limited");
  const before = await service.list();
  await assert.rejects(service.submit(input), { code: "LIMITED" });
  assert.deepEqual(await service.list(), before);
  assert.equal((await service.submit(input)).title, "کیف");
});

test("stale reads cannot cross logout", async () => {
  const s = createMock("", 5);
  await s.login(sara);
  const pending = s.list();
  s.logout();
  await assert.rejects(pending, { code: "EXPIRED" });
});

test("empty fields fail, and optional trips are omitted instead of fabricated", () => {
  assert.ok(validate({ ...emptyDraft, title: "   " }).title);
  assert.ok(validate(emptyDraft).description);
  assert.ok(validate(emptyDraft).category_id);
  const { body } = prepare({ ...emptyDraft, description: " نمونه " });
  assert.equal("trip_id" in body, false);
  assert.equal(body.initial_message.body, "نمونه");
});

test("a failed list refresh cannot roll back a confirmed submission", async () => {
  const { service, input } = await setup("receipt-error");
  const receipt = await service.submit(input);
  await assert.rejects(service.list(), { code: "UNAVAILABLE" });
  assert.equal((await service.list()).items[0].id, receipt.id);
});
