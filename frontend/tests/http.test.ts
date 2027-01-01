import { test } from "node:test";
import assert from "node:assert/strict";
import { client, reports } from "../src/services/http.ts";

test("email login, /me, one refresh across two reads, replay same key and body", async (t) => {
  const user = { id: "1", role: "PASSENGER", is_active: true };
  let rotations = 0;
  const calls: string[] = [];
  const writes: RequestInit[] = [];
  t.mock.method(globalThis, "fetch", async (url: string, opts: RequestInit) => {
    calls.push(url);
    if (url.endsWith("/login")) return Response.json({ access_token: "a", user });
    if (url.endsWith("/me")) return Response.json(user);
    if (url.endsWith("/refresh")) {
      rotations++;
      return Response.json({ access_token: "b", user });
    }
    if (new Headers(opts.headers).get("Authorization") === "Bearer a")
      return Response.json({}, { status: 401 });
    if (opts.method === "POST") {
      writes.push(opts);
      return Response.json(row, { status: 201 });
    }
    return Response.json({ items: [] });
  });
  const s = reports(client(), "", (t) => t);
  await s.login({ email: "a@example.com", password: "demo-pass" });
  await Promise.all([s.list(), s.list()]);
  assert.equal(rotations, 1);
  assert.ok(calls.includes("/api/v1/me"));
  await assert.rejects(s.categories(), { code: "UNAVAILABLE" });
  const input = {
    key: "key",
    body: {
      category_id: "cat",
      title: "a",
      description: "x",
      initial_message: { client_message_id: "m", body: "x" },
    },
  };
  await s.submit(input);
  await s.submit(input);
  assert.equal(writes.length, 2);
  assert.equal(writes[0].body, writes[1].body);
  assert.equal(new Headers(writes[0].headers).get("Idempotency-Key"), "key");
});
test("a different account on refresh never receives a replay", async (t) => {
  let writes = 0;
  const user = { id: "one", role: "PASSENGER", is_active: true };
  t.mock.method(globalThis, "fetch", async (url: string) => {
    if (url.endsWith("/login")) return Response.json({ access_token: "a", user });
    if (url.endsWith("/me")) return Response.json(user);
    if (url.endsWith("/refresh"))
      return Response.json({ access_token: "b", user: { ...user, id: "two" } });
    writes++;
    return Response.json({}, { status: 401 });
  });
  const api = client();
  await api.login({ email: "a", password: "b" });
  await assert.rejects(api.json("/cases", { body: {} }), { code: "EXPIRED" });
  assert.equal(writes, 1);
});

const row = {
  id: crypto.randomUUID(),
  case_number: "LF-12",
  title: "کلید",
  status: "WAITING_FOR_AGENT",
  priority: "NORMAL",
  created_at: "2027-01-01T12:00:00Z",
  version: 1,
  item: { category_id: crypto.randomUUID(), category: "کلید" },
};

function withApi(
  t: import("node:test").TestContext,
  response: (url: string, opts: RequestInit) => Response | Promise<Response>,
) {
  const user = { id: "1", role: "PASSENGER", is_active: true };
  t.mock.method(globalThis, "fetch", async (url: string, opts: RequestInit) => {
    if (url.endsWith("/login")) return Response.json({ user, access_token: "a" });
    if (url.endsWith("/me")) return Response.json(user);
    if (url.endsWith("/logout")) return new Response(null, { status: 204 });
    return response(url, opts);
  });
  return reports(client(), "/categories", (trip) => trip);
}
const credentials = { email: "test@example.com", password: "test" };

test("case lists use separate routes, opaque cursors and a nullable final cursor", async (t) => {
  const urls: string[] = [];
  const s = withApi(t, (url, opts) => {
    assert.equal(opts.method, "GET");
    urls.push(url);
    const item = { ...row.item, attributes: {} };
    return Response.json({
      items: [
        {
          ...row,
          item,
          description: "unused",
          trip_id: null,
          assigned_agent_id: null,
          updated_at: row.created_at,
        },
      ],
      next_cursor: urls.length === 1 ? "ab-_==" : null,
    });
  });
  await s.login(credentials);
  const page = await s.list();
  assert.deepEqual(page.items, [row]);
  assert.equal((await s.list(page.next_cursor ?? undefined)).next_cursor, null);
  await s.supportList();
  assert.deepEqual(urls, [
    "/api/v1/cases",
    "/api/v1/cases?cursor=ab-_%3D%3D",
    "/api/v1/support/cases",
  ]);
});

test("invalid rows and repeated cursors cannot reach list rendering", async (t) => {
  const values = [
    {},
    { items: [{ ...row, created_at: "invalid" }] },
    { items: [{ ...row, item: null }] },
    { items: [{ ...row, status: "other" }] },
    { items: [], next_cursor: "abc" },
  ];
  const s = withApi(t, () => Response.json(values.shift()));
  await s.login(credentials);
  while (values.length) await assert.rejects(s.list("abc"), { code: "UNAVAILABLE" });
});

test("list errors preserve safe request IDs without exposing server details", async (t) => {
  const s = withApi(t, () =>
    Response.json({ error: { request_id: "req-1", message: "private" } }, { status: 403 }),
  );
  await s.login(credentials);
  await assert.rejects(s.supportList(), { code: "DENIED", requestId: "req-1", message: "DENIED" });
});

test("logout invalidates a read even if JSON decoding is already in flight", async (t) => {
  const started = Promise.withResolvers<void>();
  const body = Promise.withResolvers<unknown>();
  const s = withApi(t, () => {
    const response = Response.json({});
    response.json = () => {
      started.resolve();
      return body.promise;
    };
    return response;
  });
  await s.login(credentials);
  const reading = s.list();
  await started.promise;
  s.logout();
  body.resolve({ items: [row] });
  await assert.rejects(reading, { code: "EXPIRED" });
});

test("lost POST response retries with identical identifiers and payload", async (t) => {
  const requests: RequestInit[] = [];
  const s = withApi(t, (_, opts) => {
    requests.push(opts);
    if (requests.length === 1) throw new TypeError("network error");
    return Response.json(row, { status: 201 });
  });
  await s.login(credentials);
  const { prepare } = await import("../src/features/reports/draft.ts");
  const input = prepare({
    title: "کلید",
    description: "روی صندلی",
    category_id: row.item.category_id,
  });
  await assert.rejects(s.submit(input));
  assert.deepEqual(await s.submit(input), row);
  for (const req of requests) {
    assert.equal(new Headers(req.headers).get("Idempotency-Key"), input.key);
    assert.deepEqual(JSON.parse(String(req.body)), input.body);
  }
});

test("a stale report cannot replace a newer version, and logout clears the version scope", async (t) => {
  let version = 2;
  const s = withApi(t, () => Response.json({ items: [{ ...row, version }], next_cursor: null }));
  await s.login(credentials);
  await s.list();
  version = 1;
  await assert.rejects(s.list(), { code: "STALE" });
  s.logout();
  await s.login(credentials);
  assert.equal((await s.list()).items[0].version, 1);
});
test("failed category pagination terminates without a partial result", async (t) => {
  let call = 0;
  const s = withApi(t, () => Response.json({ items: [], next_cursor: ++call === 2 ? "b" : "a" }));
  await s.login(credentials);
  await assert.rejects(s.categories(), { code: "UNAVAILABLE" });
  assert.equal(call, 3);
});
