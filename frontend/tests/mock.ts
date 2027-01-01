import {
  ServiceError,
  type Page,
  type Report,
  type Service,
  type Submission,
  type User,
} from "../src/services/contracts.ts";
import { categories, operator, passenger, personal, queue, sampleTrip } from "./fixtures.ts";

const normalize = (email: string) => email.trim().toLowerCase();

// Demo-only verifier. No credentials or sessions leave this page.
async function verifier(password: string, salt: string) {
  const encoder = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", encoder.encode(password), "PBKDF2", false, [
    "deriveBits",
  ]);
  const bytes = await crypto.subtle.deriveBits(
    {
      name: "PBKDF2",
      hash: "SHA-256",
      salt: encoder.encode(salt),
      iterations: 100000,
    },
    key,
    256,
  );
  return new Uint8Array(bytes).join(".");
}

function page(rows: Report[], cursor?: string): Page {
  const start = cursor ? rows.findIndex((row) => row.id === cursor) + 1 : 0;
  if (cursor && !start) throw new ServiceError("NOT_FOUND");
  const items = rows.slice(start, start + 3);
  return { items, next_cursor: start + items.length < rows.length ? items.at(-1)?.id : null };
}

// Test-only service double. Never imported by the application.
export function createMock(scenario = "", latency = 0): Service {
  const users = new Map([passenger, operator].map((user) => [user.email, user]));
  const verifiers = new Map<string, string>();
  const trips = new Map([[passenger.id, sampleTrip()]]);
  const reports = new Map([[passenger.id, [...personal]]]);
  const receipts = new Map<string, { request: string; result: Report }>();
  let nextNumber = 1042;
  let current: User | undefined;
  let fault = scenario;

  function once(name: string) {
    if (fault !== name) return false;
    fault = "";
    return true;
  }

  async function wait() {
    if (latency) await new Promise((resolve) => setTimeout(resolve, latency));
  }

  async function requireUser(role: User["role"]) {
    const caller = current;
    await wait();
    if (!caller?.is_active || caller !== current) throw new ServiceError("EXPIRED");
    if (caller.role !== role) throw new ServiceError("DENIED");
    return caller;
  }

  return {
    async register({ email, password, display_name }) {
      await wait();
      const address = normalize(email);
      if (!address || !password || !display_name.trim()) throw new ServiceError("REGISTRATION");
      const id = crypto.randomUUID();
      const hash = await verifier(password, id);
      if (users.has(address)) throw new ServiceError("REGISTRATION");
      users.set(address, {
        id,
        email: address,
        display_name: display_name.trim(),
        role: "PASSENGER",
        is_active: true,
      });
      verifiers.set(id, hash);
      reports.set(id, []);
      trips.set(id, sampleTrip());
    },
    async login({ email, password }) {
      await wait();
      const user = users.get(normalize(email));
      if (!user?.is_active || !password) throw new ServiceError("INVALID_LOGIN");
      const hash = verifiers.get(user.id);
      const valid = hash ? (await verifier(password, user.id)) === hash : password === "demo";
      if (!valid) throw new ServiceError("INVALID_LOGIN");
      current = { ...user };
      return { ...user };
    },
    logout() {
      current = undefined;
    },
    async trips() {
      const user = await requireUser("PASSENGER");
      if (once("trip-error")) throw new ServiceError("UNAVAILABLE");
      const trip = trips.get(user.id);
      return !trip || once("no-trips") ? [] : [{ ...trip }];
    },
    async categories() {
      await requireUser("PASSENGER");
      if (once("category-error")) throw new ServiceError("UNAVAILABLE");
      return structuredClone(categories);
    },
    async list(cursor) {
      const user = await requireUser("PASSENGER");
      const rows = reports.get(user.id) ?? [];
      if (once("server")) throw new ServiceError("UNAVAILABLE", "7532");
      if (once("denied")) throw new ServiceError("NOT_FOUND");
      if (once("list-error") || (receipts.size && once("receipt-error")))
        throw new ServiceError("UNAVAILABLE");
      return structuredClone(page(rows, cursor));
    },
    async supportList(cursor) {
      await requireUser("SUPPORT_AGENT");
      if (once("support-error")) throw new ServiceError("UNAVAILABLE");
      return structuredClone(page(once("support-empty") ? [] : queue, cursor));
    },
    async submit({ key, body }: Submission) {
      const user = await requireUser("PASSENGER");
      if (once("expired")) {
        current = undefined;
        throw new ServiceError("EXPIRED");
      }
      if (once("limited")) throw new ServiceError("LIMITED");
      if (once("conflict")) throw new ServiceError("CONFLICT");
      const scope = `${user.id}:${key}`;
      const request = JSON.stringify(body);
      const prior = receipts.get(scope);
      if (prior) {
        if (prior.request !== request) throw new ServiceError("CONFLICT");
        return structuredClone(prior.result);
      }
      if (body.trip_id && trips.get(user.id)?.id !== body.trip_id)
        throw new ServiceError("NOT_FOUND");
      const category = categories.find((item) => item.id === body.category_id);
      if (
        !key ||
        !category ||
        !body.title.trim() ||
        !body.description.trim() ||
        !body.initial_message.body.trim() ||
        !body.initial_message.client_message_id ||
        once("validation")
      )
        throw new ServiceError("VALIDATION");

      // No await between the mock insert and receipt. Real atomicity belongs to PostgreSQL.
      const result: Report = {
        id: crypto.randomUUID(),
        case_number: String(nextNumber++),
        title: body.title,
        status: "AI_ACTIVE",
        priority: "NORMAL",
        version: 1,
        created_at: new Date().toISOString(),
        item: { category_id: category.id, category: category.title },
      };
      reports.get(user.id)?.unshift(result);
      receipts.set(scope, { request, result });
      if (once("timeout")) throw new ServiceError("UNCONFIRMED");
      return structuredClone(result);
    },
  };
}
