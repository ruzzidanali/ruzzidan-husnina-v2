# Wishes & Du'a Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A fourth view, `#wishes`, that shows approved guest wishes from Supabase, newest first, 20 at a time.

**Architecture:**
- **Logic:** pure helpers go in the `// <logic>` block of `index.html`, unit-tested in Node, like the rest.
- **UI:** a new `<section id="wishes" class="view">`, wired below the logic block, using the existing `showView`, `VIEWS`, `useAsset` and `.lily` styles.

**Tech Stack:**
- the existing single-file vanilla JS page
- the Supabase REST API, using the publishable key
- Node `assert` for the logic tests
- Python Playwright for the browser tests

**Spec:** `docs/superpowers/specs/2026-12-05-wishes-page-design.md` (parent: `2026-12-04-calla-invitation-design.md`)

## Global Constraints
- **Where wishes come from:** only the RSVP form. This page has no form.
- **Query:**
  - endpoint: `GET {SUPABASE_URL}/rest/v1/wishes?select=name,message,created_at&order=created_at.desc&limit=20&offset=N`
  - headers: `apikey` and `Prefer: count=exact`
  - the total comes from `Content-Range: a-b/TOTAL`
- **Menu labels:** `Husnina & Ruzzidan`, `Invitation`, `RSVP`, `Wishes`. It must fit on 320 px without overflowing.
- **Copy:**
  - heading: "Wishes & Du'a"
  - subline: "Words of love from our family and friends"
  - count: "N wishes" ("1 wish")
  - buttons: "Show more wishes", "Leave your wish"
  - loading: "Loading wishes…"
  - empty: "Be the first to leave a wish"
  - error: "Wishes couldn't load. Please try again." with a "Try again" button
  - thank-you link: "Read wishes from others"
- **Date:** small caps, Kuala Lumpur time (`Asia/Kuala_Lumpur`), e.g. `5 DEC 2026`.
- **Safety:** names and messages only ever go in through `textContent`.

## Review Focus
1. **HTML in a wish or name:** a wish or name containing `<img src=x onerror=…>` shows as literal text, and nothing runs. Test: Task 2 `wishes_render_as_text`.
2. **Line breaks:** a multi-line wish keeps its line breaks. Test: Task 2 `wishes_keep_line_breaks_and_wrap`.
3. **Long words:** a 120-character unbroken word wraps inside its card, and the page never scrolls sideways. Test: Task 2 `wishes_keep_line_breaks_and_wrap`.
4. **End of the list:** "Show more" hides once every wish is shown, and is never shown when there are 20 or fewer. Test: Task 2 `wishes_paging`.
5. **Dates near midnight:** a wish saved at 16:30 UTC on 4 Dec shows `5 DEC 2026`. Test: Task 1 `wish date is Kuala Lumpur time`.

---

### Task 1: Wishes logic

**Files:** Modify `index.html` (logic block). Test `tests/logic.test.js`.

**Interfaces (produced):**
- `WISHES_PAGE = 20`
- `wishesUrl(offset: number) -> string`
- `parseTotal(contentRange: string|null) -> number|null` (`"0-19/48"` → 48, `"*/0"` → 0, bad input → null)
- `formatWishDate(iso: string) -> string` (upper-case, Asia/Kuala_Lumpur)
- `fetchWishes(offset: number, fetchFn) -> Promise<{rows: {name, message, created_at}[], total: number}>`: throws on a non-ok response or a network error. If the header is missing, total = offset + rows.length.

- [ ] **Step 1: Add failing tests** to `tests/logic.test.js`, and export the new names from the extractor:
```js
await t('wishes url', () => assert.strictEqual(L.wishesUrl(20), 'https://cgzgjpptvwliyuqfigzd.supabase.co/rest/v1/wishes?select=name,message,created_at&order=created_at.desc&limit=20&offset=20'));
await t('parse total', () => { assert.strictEqual(L.parseTotal('0-19/48'), 48); assert.strictEqual(L.parseTotal('*/0'), 0); assert.strictEqual(L.parseTotal(null), null); assert.strictEqual(L.parseTotal('junk'), null); });
await t('wish date is Kuala Lumpur time', () => { assert.strictEqual(L.formatWishDate('2026-12-04T16:30:00Z'), '5 DEC 2026'); assert.strictEqual(L.formatWishDate('2027-07-03T03:00:00+00:00'), '3 JUL 2027'); });
await t('fetch wishes ok', async () => { let seen; const r = await L.fetchWishes(0, async (u, o) => { seen = o; return { ok: true, headers: { get: h => h.toLowerCase() === 'content-range' ? '0-1/2' : null }, json: async () => [{ name: 'A', message: 'm', created_at: 'x' }, { name: 'B', message: 'n', created_at: 'y' }] }; });
  assert.strictEqual(r.total, 2); assert.strictEqual(r.rows.length, 2); assert.strictEqual(seen.headers.Prefer, 'count=exact'); assert(seen.headers.apikey.startsWith('sb_publishable_')); });
await t('fetch wishes throws on failure', async () => { await assert.rejects(L.fetchWishes(0, async () => ({ ok: false, headers: { get: () => null }, json: async () => [] }))); await assert.rejects(L.fetchWishes(0, async () => { throw new Error('offline'); })); });
await t('fetch wishes total fallback', async () => { const r = await L.fetchWishes(20, async () => ({ ok: true, headers: { get: () => null }, json: async () => [{ name: 'A', message: 'm', created_at: 'x' }] })); assert.strictEqual(r.total, 21); });
```
- [ ] **Step 2:** Run `node tests/logic.test.js`. Expected: FAIL (`wishesUrl is not defined`).
- [ ] **Step 3:** Implement the five interfaces in the logic block. `formatWishDate` uses `Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Kuala_Lumpur', day: 'numeric', month: 'short', year: 'numeric' })`, upper-cased (`5 DEC 2026`).
- [ ] **Step 4:** Run `node tests/logic.test.js`. Expected: all ok.
- [ ] **Step 5:** Commit: `feat: wishes logic (url, total, Kuala Lumpur date, fetch)`.

---

### Task 2: Wishes view, menu and links

**Files:** Modify `index.html` (markup, CSS and UI script). Test `tests/e2e.py`.

**Interfaces:**
- Consumes: Task 1's names, plus the existing `showView`, `VIEWS`, `$`, `.lily`, `.script` and `.mono-logo`.
- Produces:
  - **Section:** `#wishes.view`, containing `.wishes-band` (with `data-art="lily-bg"`) and `#w-count`.
  - **List:** `#w-list` (`role="list"`), whose cards are `.wish` (`role="listitem"`). Each card holds `.wish-msg`, `.wish-name` (script) and `.wish-date`.
  - **Controls and states:** `#w-more`, `#w-leave`, `#w-status` and `#w-retry`.
  - **Thank-you link:** `#read-wishes` on the RSVP thank-you screen.
  - **Menu:** `a[data-view="wishes"]`. `VIEWS` includes `'wishes'`.

- [ ] **Step 1: Write failing e2e cases.**
  - Extend `Page` with `wishes=None, wishes_mode='ok'`. A route GET `/rest/v1/wishes` serves `wishes[offset:offset+20]` with `Content-Range: {offset}-{end}/{len}`, or 500 when `wishes_mode='500'`.
  - Add the cases:
  - `wishes_menu_and_count`: 48 generated wishes. The menu shows 4 links with the labels above, and fits at 320 px (`scrollWidth <= clientWidth`). Opening Wishes shows `#w-count` == "48 wishes", 20 `.wish` cards, newest first (the first card is `wishes[0]`), and a visible `#w-more`.
  - `wishes_paging`:
    - 48 wishes: clicking `#w-more` twice gives 48 cards, and `#w-more` is then hidden.
    - 12 wishes: `#w-more` never shows.
  - `wishes_empty_and_error`:
    - no wishes: `#w-status` contains "Be the first to leave a wish", and `#w-leave` opens `#rsvp`.
    - `wishes_mode='500'`: the status contains "couldn't load". Clicking `#w-retry` after switching to ok shows the cards.
  - `wishes_render_as_text`: the name `<b>Ali</b>` and the message `<img src=x onerror="window.__x=1">`. `.wish-name` textContent equals the raw string, `.wish-msg img` count is 0, and `window.__x` is undefined.
  - `wishes_keep_line_breaks_and_wrap`: the message `"Line one\nLine two"` renders on 2 lines. A 120-character word causes no horizontal page scroll (`document.documentElement.scrollWidth <= innerWidth`) at 320 px.
  - `rsvp_then_read_wishes`: submit an RSVP with a wish (mocked POST). `#read-wishes` is visible on the thank-you screen. Clicking it opens `#wishes` and refetches, so the first card shows that wish (the mock appends POSTed wishes to the front of `wishes`).
  - Update `views` and `back_button_returns_to_invitation`, if their menu assumptions change.
- [ ] **Step 2:** Run `python3 tests/e2e.py /tmp/shots wishes_menu_and_count …`. Expected: FAIL.
- [ ] **Step 3: Implement.**
  - **Menu:** add `Wishes`, rename "The Invitation" to "Invitation", and add `'wishes'` to `VIEWS`.
  - **Opening the view:** `showView('wishes')` calls `loadWishes(true)` (reset and fetch from offset 0).
  - **Cards:** built with `createElement` and `textContent`. `.wish-msg` gets `white-space:pre-line; overflow-wrap:anywhere`.
  - **Card style:** a cream card on `var(--paper)`, a 1 px `#d9d0c2` border, a soft inner dotted border (`outline` offset −6 px, dotted, `rgba(150,138,120,.35)`) for the lace feel, and 14 px between cards.
  - **Band:** like `#kindly`, with Pinyon Script for the heading at `clamp(40px,12vw,54px)`.
  - **Thank-you screen:** add `<a href="#" id="read-wishes">Read wishes from others</a>`. It calls `showView('wishes')`.
  - **Mini player:** it shows on the wishes view, the same as on RSVP.
- [ ] **Step 4:** Run `node tests/logic.test.js && python3 tests/e2e.py /tmp/shots`. Expected: all pass.
- [ ] **Step 5:** Commit: `feat: Wishes & Du'a page`.
