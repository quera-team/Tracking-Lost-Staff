# Passenger and support MVP · Issue #34

Use Node.js 24 and npm in this directory. The interface is in Persian and uses RTL layout.

```sh
npm ci
npm run dev
```

Start the FastAPI backend separately. Vite proxies same-origin requests under `/api` to `http://127.0.0.1:8000`. Serve production assets and the API on one HTTPS origin so the backend can manage its Secure refresh cookie. The access token and any unsent draft live in memory only. Reloading clears them. Log in again after a reload and check the report list before resubmitting an uncertain write.

## Integration status

WP1 supplies registration, login, refresh, logout and the current user. The two report lists target the authenticated endpoints merged in PR #39. A backend without those routes cannot display reports. The support list accepts the server's visibility decisions. The client treats cursors as opaque and accepts a missing or null final cursor.

Issue #33 is closed, but commit c3d8cbe contains only the read routes. Report creation still needs the missing write, trip and category APIs and a decision on trip association (D-001). The current adapter follows [the API baseline](../docs/architecture/api-contracts.md) for the first message and submission key. No local report is created when the API is missing.

Configure public build settings in an untracked `.env.local` only after the team confirms these values. Restart the development server or rebuild after changes.

| Setting | Behavior when unset |
| --- | --- |
| `VITE_CATEGORY_PATH` | No category request or submission. Set a relative API path beginning with a slash, without the `/api/v1` prefix. |
| `VITE_TRIP_REQUIRED` | No skip action. Only explicit `false` allows continuing after a successful empty trip list. |
| `VITE_DESCRIPTION_LIMIT` | No additional client limit. Set a positive integer when agreed. The server must also validate it. |

No credentials belong in Vite settings. Confirm the category and trip response shapes, initial message, validation errors and retry window with the API owner before acceptance. Recheck against the merged backend in #35.

## Verification

```sh
npm run format:check
npm run lint
npm test
npm run build
npm run test:browser
```

The build runs TypeScript first. The browser test needs Chrome or a Chromium executable supplied via `BROWSER_PATH`. It runs the local app with intercepted API requests, including a lost response and a retry. It cannot verify a database transaction. Test doubles are confined to the tests directory.

For backend verification, use a disposable migrated database and synthetic accounts. Check that a passenger sees only their own reports across cursor pages and support sees only its permitted queue. Once creation is available, interrupt a successful response, retry and verify that a single case, initial message and event exist.
