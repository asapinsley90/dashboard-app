# Multi-Tenant Handoff

## What this app is
A personal life OS dashboard — Node.js/Express SPA, single `index.html` frontend, Neon Postgres backend, Cloudflare R2 for file storage, deployed on Render. GitHub repo: `asapinsley90/dashboard-app`, live at `https://dashboard-app-jxlb.onrender.com`.

## Key files
- `app.js` — Express server, all API routes, R2 client, auth middleware
- `lib/db-layer.js` — Postgres read/write layer (initDB, readDB, writeDB)
- `index.html` — entire frontend SPA (large, ~5000+ lines)
- `package.json` — deps include express, pg, multer, @aws-sdk/client-s3, @smithy/fetch-http-handler, @anthropic-ai/sdk

## Current auth (single-user, replace entirely)
- `SESSION_PASSWORD` env var — one global password for the whole app
- HMAC-signed cookie (`dash_session`) using `SESSION_SECRET` env var
- `requireAuth` middleware protects all routes except `/login`, `/logout`, `/healthz`
- No user accounts, no registration — rip this out completely

## Database — current schema (lib/db-layer.js)
```sql
CREATE TABLE areas (
  id TEXT PRIMARY KEY, title TEXT, color TEXT, icon TEXT,
  order_ INTEGER, "parentId" TEXT, "createdAt" TEXT, "updatedAt" TEXT
);
CREATE TABLE records (
  id TEXT PRIMARY KEY, type TEXT, "areaId" TEXT, "companyId" TEXT,
  title TEXT, status TEXT, priority INTEGER, urgency TEXT DEFAULT 'none',
  "createdAt" TEXT, "updatedAt" TEXT,
  fields TEXT, contacts TEXT, interviews TEXT, documents TEXT, links TEXT, timeline TEXT
);
CREATE TABLE reviews (
  id TEXT PRIMARY KEY, "createdAt" TEXT, data TEXT
);
```
All three tables need a `"userId" TEXT NOT NULL` column added, and every query scoped by it.

## What needs to be built

### 1. Users table (new)
```sql
CREATE TABLE users (
  id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  "passwordHash" TEXT NOT NULL,
  "createdAt" TEXT NOT NULL
);
```

### 2. Auth routes (replace current /login, /logout)
- `GET /register` — registration form
- `POST /register` — validate, bcrypt hash password, insert user, set session cookie, seed their data
- `GET /login` — login form  
- `POST /login` — validate credentials, set session cookie containing userId
- `GET /logout` — clear cookie
- Session cookie should contain `userId.signature` (same HMAC pattern already in place)
- Use `bcrypt` (add to package.json)

### 3. requireAuth middleware (update)
Currently sets nothing on `req`. Needs to:
- Parse and verify cookie
- Look up user by id
- Set `req.userId` on the request
- Return 401 for API routes, redirect to /login for page routes

### 4. Scope every API route by userId
Every route in `app.js` that reads/writes areas, records, or reviews needs `req.userId` passed through. Current routes:

**Areas:**
- `GET /api/areas` → `WHERE "userId" = $1`
- `POST /api/areas` → insert with userId
- `PUT /api/areas/:id` → `WHERE id=$1 AND "userId"=$2`
- `DELETE /api/areas/:id` → same

**Records:**
- `GET /api/records` → `WHERE "userId" = $1`
- `GET /api/records/:id` → `WHERE id=$1 AND "userId"=$2`
- `POST /api/records` → insert with userId
- `PUT /api/records/:id` → scoped update
- `DELETE /api/records/:id` → scoped delete
- `POST /api/records/:id/timeline` → scoped
- `POST /api/records/:id/parse-statement` → scoped (Anthropic call, no DB scope needed but verify record ownership)

**Reviews:**
- `GET /api/reviews`, `POST /api/reviews`, `DELETE /api/reviews/:id` → all scoped

**Files (R2):**
- Currently stored with flat key (filename only)
- Prefix all R2 keys with `userId/filename` so users don't share files
- `GET /uploads/:name` → serve from `userId/name` path (need userId in session)
- `GET /api/files` → list only `userId/` prefix
- `POST /api/files` → upload to `userId/filename`
- `DELETE /api/files/:name` → delete `userId/filename`
- `PUT /api/files/:name` → rename within `userId/`

**db-layer.js:**
- `readDB(userId)` — all queries filter by userId
- `writeDB(data, userId)` — all inserts include userId
- `initDB()` — add `"userId" TEXT` column migrations, add users table

### 5. Per-user seed data
Currently `bootstrapAndStart()` seeds data if DB is empty. Change to: on first registration, run seed for that user only. The seed function is in `app.js` (~200 lines, called `initDB()` — rename to `seedUserData(userId)`). Strip out all Aaron-specific content (personal goals, hardcoded names) and make it generic starter areas.

### 6. Frontend changes (index.html)
- Remove the single-password login page (it's server-rendered in app.js as `LOGIN_HTML` const)
- Add registration link on login page
- Replace hardcoded `author: 'aaron'` in timeline entries with actual username (pass from server or store in localStorage after login)
- The `renderSidebar()` function has `Aaron` hardcoded in one place — make it dynamic (add a `/api/me` endpoint that returns `{email}`)
- Everything else is API-driven so scoping happens server-side automatically

### 7. Hardcoded Aaron references to find and fix
```
grep -n "aaron\|Aaron" index.html
```
Key ones:
- `author: 'aaron'` in timeline push calls (multiple places)
- Sidebar display name — currently just says "Aaron", should use email or display name from `/api/me`
- Seed data goals/notes with personal content

## Environment variables (no changes needed except removing SESSION_PASSWORD)
```
DATABASE_URL=          # Neon postgres connection string
SESSION_SECRET=        # Keep, used for HMAC signing
R2_ENDPOINT=           # Cloudflare R2 endpoint
R2_ACCESS_KEY_ID=      
R2_SECRET_ACCESS_KEY=  
R2_BUCKET=             
ANTHROPIC_API_KEY=     
# Remove: SESSION_PASSWORD (replaced by per-user passwords)
```

## Packages to add
- `bcrypt` — password hashing

## What NOT to change
- The entire frontend rendering logic, record types, area hierarchy, charts, statement import — all stays as-is
- The Anthropic parse-statement endpoint — just needs ownership check
- The backup/export routes — can stay single-admin for now
- The `writeDB`/`readDB` pattern — just add userId parameter throughout

## Suggested implementation order
1. Add users table + bcrypt, register/login routes, update requireAuth to set req.userId
2. Migrate db-layer to accept userId, update initDB migrations
3. Scope all area routes
4. Scope all record routes  
5. Scope R2 file routes (key prefix)
6. Move seed to per-user, strip Aaron-specific content
7. Add /api/me, fix frontend author tags and sidebar name
8. Test: register two users, verify data isolation
