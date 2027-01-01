import {
  ServiceError,
  type Service,
  type User,
  type Category,
  type Trip,
  type Report,
  type Page,
  priorities,
  statuses,
} from "./contracts.ts";

type Token = { access_token: string; user: User };
type Options = { body?: unknown; key?: string };
type Envelope = { error?: { request_id?: string } };

function failure(status: number, data: Envelope) {
  const kind =
    status === 401
      ? "EXPIRED"
      : status === 403
        ? "DENIED"
        : status === 404
          ? "NOT_FOUND"
          : status === 409 || status === 412
            ? "CONFLICT"
            : status === 429
              ? "LIMITED"
              : status === 400 || status === 422
                ? "VALIDATION"
                : "UNAVAILABLE";
  const id = data?.error?.request_id;
  return new ServiceError(kind, typeof id === "string" ? id : undefined);
}

export function client() {
  let session: Token | undefined;
  let refreshing: Promise<void> | undefined;
  let signingOut: Promise<void> | undefined;
  let epoch = 0;
  async function raw(path: string, options: Options = {}, token?: string) {
    const write = options.body !== undefined;
    const response = await fetch(`/api/v1${path}`, {
      credentials: "same-origin",
      cache: "no-store",
      redirect: "error",
      method: write ? "POST" : "GET",
      headers: {
        ...(write && options.body !== null ? { "Content-Type": "application/json" } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(options.key ? { "Idempotency-Key": options.key } : {}),
      },
      signal: AbortSignal.timeout(20000),
      body: write && options.body !== null ? JSON.stringify(options.body) : undefined,
    });
    if (!response.ok) throw failure(response.status, await response.json().catch(() => ({})));
    return response;
  }
  async function rotate(old: Token) {
    const next: Token = await (await raw("/auth/refresh", { body: null })).json();
    if (
      session !== old ||
      next.user.id !== old.user.id ||
      next.user.role !== old.user.role ||
      !next.user.is_active
    )
      throw new ServiceError("EXPIRED");
    session = next;
  }
  async function request(path: string, options: Options = {}) {
    const old = session,
      start = epoch;
    if (!old) throw new ServiceError("EXPIRED");
    const send = async () => {
      const response = await raw(path, options, session?.access_token);
      if (start !== epoch) throw new ServiceError("EXPIRED");
      return response;
    };
    try {
      return await send();
    } catch (e) {
      if (!(e instanceof ServiceError) || e.code !== "EXPIRED" || start !== epoch) throw e;
      if (session === old) {
        refreshing ??= rotate(old).finally(() => {
          refreshing = undefined;
        });
        try {
          await refreshing;
        } catch {
          throw new ServiceError("EXPIRED");
        }
      }
      if (start !== epoch) throw new ServiceError("EXPIRED");
      return send();
    }
  }
  async function json<T>(path: string, opts?: Options): Promise<T> {
    const generation = epoch;
    const data = await (await request(path, opts)).json();
    if (generation !== epoch) throw new ServiceError("EXPIRED");
    return data;
  }
  async function login(body: { email: string; password: string }) {
    const generation = ++epoch;
    session = undefined;
    await signingOut;
    if (epoch !== generation) throw new ServiceError("EXPIRED");
    try {
      const result: Token = await (await raw("/auth/login", { body })).json();
      if (generation !== epoch) throw new ServiceError("EXPIRED");
      session = result;
      const me = await json<User>("/me");
      if (me.id !== result.user.id || !me.is_active || me.role !== result.user.role)
        throw new ServiceError("DENIED");
      return me;
    } catch (e) {
      if (epoch === generation) session = undefined;
      if (e instanceof ServiceError && e.code === "EXPIRED")
        throw new ServiceError("INVALID_LOGIN");
      if (e instanceof ServiceError) throw e;
      throw new ServiceError("UNAVAILABLE");
    }
  }
  function logout() {
    session = undefined;
    epoch++;
    signingOut = Promise.resolve(refreshing)
      .catch(() => {})
      .then(async () => {
        await raw("/auth/logout", { body: null });
      })
      .catch(() => {});
  }
  return {
    json,
    login,
    logout,
    register: async (body: Parameters<Service["register"]>[0]) => {
      try {
        await raw("/auth/register", { body });
      } catch (e) {
        if (e instanceof ServiceError) throw e;
        throw new ServiceError("UNAVAILABLE");
      }
    },
  };
}

// Keep only the list/receipt fields used by this feature.
function projectReport(row: Report): Report {
  if (
    !row ||
    typeof row.id !== "string" ||
    !row.id ||
    typeof row.case_number !== "string" ||
    !row.case_number ||
    typeof row.title !== "string" ||
    typeof row.item?.category !== "string" ||
    typeof row.item.category_id !== "string" ||
    !statuses.includes(row.status) ||
    !priorities.includes(row.priority) ||
    typeof row.created_at !== "string" ||
    !Number.isFinite(Date.parse(row.created_at)) ||
    !Number.isSafeInteger(row.version) ||
    row.version < 1
  )
    throw new ServiceError("UNAVAILABLE");
  const { id, case_number, title, status, priority, created_at, version, item } = row;
  return {
    id,
    case_number,
    title,
    status,
    priority,
    created_at,
    version,
    item: { category_id: item.category_id, category: item.category },
  };
}

export type Client = ReturnType<typeof client>;
const cursorParam = (cursor?: string) => (cursor ? `?cursor=${encodeURIComponent(cursor)}` : "");
export function reports(
  http: Client,
  categoryPath: string,
  tripMapper: (t: Trip) => Trip,
): Service {
  // Scope version checks to this login. Never restore removed rows from cache.
  const versions = new Map<string, number>();
  function remember(rows: Report[]) {
    if (rows.some((row) => row.version < (versions.get(row.id) ?? 0)))
      throw new ServiceError("STALE");
    for (const row of rows) versions.set(row.id, row.version);
  }
  async function page<T>(path: string, cursor?: string): Promise<Page<T>> {
    const data = await http.json<Page<T>>(path + cursorParam(cursor));
    const next = data?.next_cursor;
    if (
      !Array.isArray(data?.items) ||
      (next != null && (typeof next !== "string" || !next || next === cursor))
    ) {
      throw new ServiceError("UNAVAILABLE");
    }
    return data;
  }

  async function list(path: string, cursor?: string): Promise<Page> {
    const { items, next_cursor } = await page<Report>(path, cursor);
    const reports = items.map(projectReport);
    if (new Set(reports.map((row) => row.id)).size !== reports.length)
      throw new ServiceError("UNAVAILABLE");
    remember(reports);
    return { items: reports, next_cursor };
  }

  async function all<T>(path: string) {
    if (!/^\/(?:[a-zA-Z0-9_-]+\/)*[a-zA-Z0-9_-]+\/?$/.test(path))
      throw new ServiceError("UNAVAILABLE");
    const result: T[] = [];
    const seen = new Set<string>();
    let cursor: string | undefined;
    do {
      const data = await page<T>(path, cursor);
      result.push(...data.items);
      cursor = data.next_cursor ?? undefined;
      if (cursor && seen.has(cursor)) throw new ServiceError("UNAVAILABLE");
      if (cursor) seen.add(cursor);
    } while (cursor);
    return result;
  }
  return {
    register: http.register,
    login: async (credentials) => {
      const user = await http.login(credentials);
      versions.clear();
      return user;
    },
    logout: () => {
      versions.clear();
      http.logout();
    },
    trips: async () => (await all<Trip>("/trips")).map(tripMapper),
    categories: async () => {
      const categories = await all<Category>(categoryPath);
      if (
        categories.some(
          (c) => !c || typeof c.id !== "string" || !c.id || typeof c.title !== "string",
        )
      )
        throw new ServiceError("UNAVAILABLE");
      return categories;
    },
    list: (cursor) => list("/cases", cursor),
    supportList: (cursor) => list("/support/cases", cursor),
    submit: async ({ body, key }) => {
      const report = projectReport(await http.json<Report>("/cases", { body, key }));
      // A replay receipt confirms creation, even if a newer list version exists.
      versions.set(report.id, Math.max(versions.get(report.id) ?? 0, report.version));
      return report;
    },
  };
}
