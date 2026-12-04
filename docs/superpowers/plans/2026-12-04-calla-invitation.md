# Calla-Lily Invitation (v2) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A phone-first, single-file wedding invitation for Ruzzidan & Husnina that matches the calla-lily reference video, saving RSVPs and wishes to the existing Supabase project.

**Architecture:** One `index.html` (inline CSS + JS, no build). Pure functions live in a `// <logic> ... // </logic>` block that `tests/logic.test.js` extracts and runs in Node (same pattern as v1). UI code below the logic block wires DOM to those functions. Assets in `assets/` are optional; each has a fallback.

**Tech Stack:** HTML/CSS/vanilla JS, Supabase REST via `fetch`, Google Fonts, Node 22 (`node:assert`) for unit tests, Python Playwright for the mocked browser test, Vercel static hosting.

**Spec:** `docs/superpowers/specs/2026-12-04-calla-invitation-design.md` (reference stills: `docs/reference/sheet_01-03.png`)

**Prior art to port from:** `ruzzidanali/ruzzidan-husnina` `index.html` logic block (`countdownParts`, `normalizePhone`, `validateRsvp`, `validateWish`, `sbHeaders`, `postRow`) and `tests/e2e.py` (route mocking). Copy and adapt; do not modify that repo.

## Global Constraints

- English copy throughout. Couple shown as "Ruzzidan & Husnina"; monogram "R H".
- Wedding: 2027-07-03T11:00:00+08:00, 11:00 AM - 4:00 PM; venue "No. 201, Lorong TSR 48, Taman Sri Rembau Fasa 2, 71300 Rembau, Negeri Sembilan".
- Supabase URL `https://cgzgjpptvwliyuqfigzd.supabase.co`, publishable key `sb_publishable_GTFmM5vaa2bLQUnBN5t8qw_AyhkJhrL`. Never a `service_role` key. Tables unchanged: `rsvps(name 1-80, phone 9-16 chars, attendance 'hadir'|'tidak_hadir', pax 1-10)`, `wishes(name 1-80, message 1-500, approved)`.
- No Gifts section, no wishes wall, no `?to=` guest name.
- Audio starts only from the envelope tap. `prefers-reduced-motion` disables reveal/envelope animations.
- Centered column, max-width 480px; designed at 390x844.
- Do not reuse the reference's Canva artwork; stand-ins until Ruzzidan's art arrives.
- All editable facts in one `CONFIG` object at the top of the logic block.

## Review Focus

1. Guest double-taps RSVP: exactly one `rsvps` row is posted (button disabled while sending). Test in Task 4.
2. Guest on flaky data: the save fails, the form keeps every typed value, and an error shows; no thank-you. Test in Task 4.
3. Guest picks "Sorry, can't make it" after entering 4 guests: row is sent with `pax: 1`. Test in Task 1.
4. Contacts with no phone yet: WhatsApp button not rendered, name still shown. Test in Task 3.
5. Deadline boundary: on the deadline day (MYT) the form is open; from 00:00 MYT next day it is closed, regardless of the guest's device timezone. Test in Task 1.

---

## File Structure

- `index.html` — page, styles, `CONFIG`, logic block, UI wiring.
- `assets/` — optional art/photos/song (see spec Assets). `.gitkeep` only at first.
- `tests/logic.test.js` — Node unit tests over the logic block.
- `tests/e2e.py` — Playwright, Supabase mocked, screenshots to a given folder.
- `ART-PROMPTS.md` — image prompts for each decorative asset.
- `README.md` — drop-in assets, CONFIG, deploy, manage RSVPs.

---

### Task 1: Logic block, CONFIG and unit tests

**Files:**
- Create: `index.html` (skeleton with `<script>` containing `// <logic>` block only)
- Create: `tests/logic.test.js`

**Interfaces:**
- Produces (all inside the logic block, plain globals):
  - `CONFIG = { weddingAt: '2027-07-03T11:00:00+08:00', rsvpDeadline: null /* 'YYYY-MM-DD' */, venueName: 'Ruzzidan & Husnina Reception', venueAddress: '<global constant>', contacts: [{ name: 'Name Here', label: "Groom's Sister", phone: '' }, { name: 'Name Here', label: "Bride's Auntie", phone: '' }], story: '<placeholder, marked REPLACE ME>' }`
  - `WEDDING_AT: Date` from `CONFIG.weddingAt`
  - `countdownParts(now: Date, target: Date) -> {days, hours, minutes, seconds, passed}` (port v1)
  - `normalizePhone(raw: string) -> string|null`, `validateRsvp({name, phone, attendance, pax}) -> {ok, value?, error?}`, `validateWish({name, message}) -> {ok, value?, error?}`, `postRow(table, row, fetchFn) -> Promise<boolean>` (port v1)
  - `rsvpOpen(now: Date, deadline: string|null) -> boolean`
  - `formatDeadline(deadline: string) -> string` (upper-case, ordinal day)
  - `waLink(phone: string) -> string|null`
  - `mapLinks(address: string) -> {google: string, waze: string}`
  - `submitRsvp(form: {name, phone, attendance, pax, wish}, fetchFn) -> Promise<{rsvp: 'ok'|'fail'|'invalid', wish: 'ok'|'fail'|'none', error?: string}>`

- [ ] **Step 1: Write failing tests** in `tests/logic.test.js`, extracting the block exactly like v1 (`new Function(m[1] + '; return {...}')`). Port v1's countdown, phone, rsvp, pax, wish and postRow tests, then add:

```js
await t('rsvp open with no deadline', () => assert.strictEqual(L.rsvpOpen(new Date(), null), true));
await t('rsvp open on deadline day MYT', () => assert.strictEqual(L.rsvpOpen(new Date('2027-06-01T23:59:00+08:00'), '2027-06-01'), true));
await t('rsvp closed next day MYT', () => assert.strictEqual(L.rsvpOpen(new Date('2027-06-02T00:00:00+08:00'), '2027-06-01'), false));
await t('rsvp boundary is MYT not UTC', () => assert.strictEqual(L.rsvpOpen(new Date('2027-06-01T17:00:00Z'), '2027-06-01'), false));
await t('deadline format', () => { assert.strictEqual(L.formatDeadline('2027-06-01'), '1ST JUNE 2027'); assert.strictEqual(L.formatDeadline('2026-08-16'), '16TH AUGUST 2026'); assert.strictEqual(L.formatDeadline('2027-05-22'), '22ND MAY 2027'); assert.strictEqual(L.formatDeadline('2027-05-13'), '13TH MAY 2027'); });
await t('wa link', () => { assert.strictEqual(L.waLink('012-345 6789'), 'https://wa.me/60123456789'); assert.strictEqual(L.waLink('+60123456789'), 'https://wa.me/60123456789'); assert.strictEqual(L.waLink(''), null); assert.strictEqual(L.waLink('abc'), null); });
await t('map links', () => { const r = L.mapLinks('No. 201, Rembau'); assert.strictEqual(r.google, 'https://www.google.com/maps/search/?api=1&query=No.%20201%2C%20Rembau'); assert.strictEqual(r.waze, 'https://waze.com/ul?q=No.%20201%2C%20Rembau&navigate=yes'); });
await t('submit: rsvp + wish', async () => { const calls = []; const f = async (u, o) => { calls.push([u, JSON.parse(o.body)]); return { ok: true }; };
  const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 2, wish: ' Tahniah ' }, f);
  assert.deepStrictEqual(r, { rsvp: 'ok', wish: 'ok' }); assert(calls[0][0].endsWith('/rest/v1/rsvps')); assert.deepStrictEqual(calls[1][1], { name: 'Ali', message: 'Tahniah' }); });
await t('submit: no wish posts only rsvp', async () => { let n = 0; const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 1, wish: '  ' }, async () => { n++; return { ok: true }; }); assert.deepStrictEqual(r, { rsvp: 'ok', wish: 'none' }); assert.strictEqual(n, 1); });
await t('submit: rsvp fail skips wish', async () => { let n = 0; const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 1, wish: 'x' }, async () => { n++; return { ok: false }; }); assert.strictEqual(r.rsvp, 'fail'); assert.strictEqual(n, 1); });
await t('submit: wish retried once then fail', async () => { let n = 0; const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 1, wish: 'x' }, async (u) => { n++; return { ok: u.endsWith('rsvps') }; }); assert.deepStrictEqual(r, { rsvp: 'ok', wish: 'fail' }); assert.strictEqual(n, 3); });
await t('submit: declined sends pax 1', async () => { let body; await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'tidak_hadir', pax: 4, wish: '' }, async (u, o) => { body = JSON.parse(o.body); return { ok: true }; }); assert.strictEqual(body.pax, 1); });
await t('submit: invalid never posts', async () => { let n = 0; const r = await L.submitRsvp({ name: '', phone: '0123456789', attendance: 'hadir', pax: 1, wish: '' }, async () => { n++; return { ok: true }; }); assert.strictEqual(r.rsvp, 'invalid'); assert(r.error); assert.strictEqual(n, 0); });
```

- [ ] **Step 2: Run** `node tests/logic.test.js` — Expected: FAIL ("logic block not found" or missing function).
- [ ] **Step 3: Implement** the logic block in `index.html`. `rsvpOpen` compares `now` against `new Date(deadline + 'T00:00:00+08:00') + 1 day`. `waLink` uses `normalizePhone`, then a leading `0` becomes `60` and a leading `+` is dropped. `postRow` must treat a thrown fetch as `false`. Validation error messages are in English.
- [ ] **Step 4: Run** `node tests/logic.test.js` — Expected: every line `ok - ...`, exit 0.
- [ ] **Step 5: Commit** `git add index.html tests/logic.test.js && git commit -m "feat: logic block with RSVP deadline, WhatsApp and submit flow"`

---

### Task 2: Cover, top menu, views and music player

**Files:**
- Modify: `index.html` (markup, styles, UI script after the logic block)
- Create: `assets/.gitkeep`

**Interfaces:**
- Consumes: `CONFIG`
- Produces (DOM contract used by Tasks 3-5): views `#cover`, `#invite`, `#rsvp` (exactly one has `.active`); menu links `a[data-view="cover|invite|rsvp"]` in `#menu`, active one has `.current`; `#envelope` (button); `#player` with `#play`, `#prev`, `#next`, `#progress`; `<audio id="song" src="assets/song.mp3" preload="none">`; JS `showView(name: 'cover'|'invite'|'rsvp')`.
- Asset fallback helper: `useAsset(el: HTMLElement, base: string)` tries `assets/<base>.webp`, `.png`, `.jpg` in order and adds class `.has-art` on success; elements keep CSS stand-in otherwise.

- [ ] **Step 1:** Build the cover (spec section 1) and menu. Fonts: one script + one serif from Google Fonts with `display=swap` and local fallbacks. Stand-in: dark gradient with a CSS/SVG lily silhouette, cream envelope with scalloped lace edge (CSS mask or SVG), monogram SVG "R H".
- [ ] **Step 2:** Envelope tap: flap animation (~900ms, none under reduced motion), `song.play()` caught silently, then `showView('invite')` scrolled to top. Menu links call `showView`; home icon in the opening card calls `showView('cover')`.
- [ ] **Step 3:** Player: play/pause toggles audio, prev/next set `currentTime = 0`, progress bar follows `timeupdate`. If the audio `error` event fires (no song file), hide `#player`.
- [ ] **Step 4: Verify** — open `index.html` in Playwright at 390x844 (quick script or `tests/e2e.py` scaffold): no `pageerror`, cover visible, tapping `#envelope` makes `#invite.active`, menu `RSVP` makes `#rsvp.active`, `#player` hidden with no song file. Screenshot cover and compare by eye with `docs/reference/sheet_01.png` frame 1.
- [ ] **Step 5: Commit** `git commit -am "feat: cover, envelope opening, menu views, song player"`

---

### Task 3: Invitation sections

**Files:**
- Modify: `index.html`

**Interfaces:**
- Consumes: `CONFIG`, `countdownParts`, `WEDDING_AT`, `mapLinks`, `waLink`, `useAsset`, `showView`
- Produces: section ids `#opening`, `#story`, `#countdown` (`#cd-d`, `#cd-h`, `#cd-m`, `#cd-s`), `#location` (`#gmaps`, `#waze`), `#kindly` (tappable, calls `showView('rsvp')`), `#timeline`, `#dua`, `#contact` (`.contact` per CONFIG contact, `.wa` button only when `waLink` is non-null), `#to-top`.

- [ ] **Step 1:** Mark up sections 2-9 from the spec in order with exact copy from the spec (timeline times/labels, du'a text, contact intro). Story uses `CONFIG.story` with an HTML comment `<!-- REPLACE ME: love story -->`. Photo frames: `photo-story`, `photo-rsvp`, `photo-dua` via `useAsset`, `loading="lazy"`, cream placeholder inside the frame shape until then.
- [ ] **Step 2:** Timeline icons as inline line-art SVG (sign board, ribbon rings, plate & cutlery, photo strip, car with ribbon), stroke `currentColor`, 3 + 2 grid.
- [ ] **Step 3:** Countdown ticks every second via `countdownParts`; when `passed`, show "Alhamdulillah, we are married!" in place of the numbers. Location buttons use `mapLinks(CONFIG.venueAddress)` with `target="_blank" rel="noopener"`.
- [ ] **Step 4:** Reveal on scroll with `IntersectionObserver` (fade + 16px rise); skipped under reduced motion.
- [ ] **Step 5: Verify** — Playwright: `#cd-d` text equals `countdownParts(new Date(), WEDDING_AT).days` (zero-padded to 3); `#gmaps` href matches `mapLinks`; with both contact phones empty `document.querySelectorAll('#contact .wa').length === 0` and both names visible; setting `CONFIG.contacts[0].phone = '0123456789'` before render yields one `.wa` with href `https://wa.me/60123456789`; tapping `#kindly` makes `#rsvp.active`. Full-page screenshot compared by eye with sheets 1-2.
- [ ] **Step 6: Commit** `git commit -am "feat: invitation sections, countdown, location, timeline, contacts"`

---

### Task 4: RSVP view

**Files:**
- Modify: `index.html`
- Create: `tests/e2e.py`

**Interfaces:**
- Consumes: `submitRsvp`, `rsvpOpen`, `formatDeadline`, `CONFIG.rsvpDeadline`
- Produces: `#rsvp-form` with `#r-name`, `#r-phone`, attendance buttons `button[data-att="hadir"|"tidak_hadir"]` (selected has `.on`), `#pax-row` (hidden unless hadir) with `#r-pax` (number 1-10, default 1), `#r-wish` (maxlength 500), `#r-send`, `#r-status`; `#rsvp-thanks`; `#rsvp-closed`; `#deadline-line` (hidden when `rsvpDeadline` is null).

- [ ] **Step 1: Write failing e2e** `tests/e2e.py <outdir>` (port v1 route mocking: Supabase POST → 201 / 500 / abort by mode; fonts aborted). Cases, each printing `PASS name` or raising:
  - `happy`: fill name/phone, tap yes, pax 2, wish → `#rsvp-thanks` visible; posted bodies = one rsvps `{"name":"Ali","phone":"0123456789","attendance":"hadir","pax":2}` and one wishes row.
  - `double_tap`: `dblclick` on `#r-send` with POST delayed 500ms → exactly one rsvps POST.
  - `server_error`: mode 500 → `#r-status` shows an error, `#r-name` still "Ali", `#rsvp-thanks` hidden; switching to ok and tapping again succeeds.
  - `offline`: mode abort → same expectations as `server_error`.
  - `declined`: pax set to 4 then "Sorry, can't make it" → `#pax-row` hidden, posted `pax` is 1.
  - `closed`: page loaded with `CONFIG.rsvpDeadline` forced to yesterday (inject via `add_init_script` setting `window.__RSVP_DEADLINE__`, which the UI reads before CONFIG if defined) → `#rsvp-closed` visible, `#rsvp-form` hidden.
  - `no_errors`: no `pageerror` across all cases.
- [ ] **Step 2: Run** `python3 tests/e2e.py /tmp/shots` — Expected: FAIL (form missing).
- [ ] **Step 3: Implement** the RSVP view per spec copy ("Rsvp" script heading, R/H hearts SVG, intro text, "PLEASE RSVP BEFORE " + `formatDeadline`). On submit: disable `#r-send` and show "Sending…" until `submitRsvp` resolves. `rsvp: 'ok'` → hide form, show thanks (plus "Your wish couldn't be sent, but your RSVP is saved." when `wish === 'fail'`). `fail` → "Couldn't send. Please check your connection and try again." `invalid` → show `error`. Closed state copy: "RSVPs are now closed. Please contact us if you have any questions." "BACK TO HOME" calls `showView('invite')`.
- [ ] **Step 4: Run** `python3 tests/e2e.py /tmp/shots && node tests/logic.test.js` — Expected: all PASS, exit 0.
- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: RSVP view with deadline close and mocked e2e"`

---

### Task 5: Art prompts, README, final check

**Files:**
- Create: `ART-PROMPTS.md`, `README.md`

- [ ] **Step 1:** `ART-PROMPTS.md`: one ChatGPT image prompt per decorative file with exact filename, size and transparency: `lily-bg.jpg` (dark calla lilies, 1080x1920), `envelope.png` (lace-edged cream envelope, transparent, R H monogram space), `lace-card.png`, `frame-silver.png` (ornate silver oval, transparent centre), `frame-lace.png` (cream lace square, transparent centre), `heart-card.png` (dark red heart with "Kindly Rsvp"), `grass.jpg` (green grass band 1080x400). Photos: `photo-story.jpg`, `photo-rsvp.jpg`, `photo-dua.jpg` (portrait, ≥1080px, under 400KB). Song: `song.mp3`. Faces: real photos are Ruzzidan's own; no generated faces.
- [ ] **Step 2:** `README.md`: files, where to drop assets, editing `CONFIG` (deadline, contacts, story), running tests (`node tests/logic.test.js`, `python3 tests/e2e.py /tmp/shots`), deploy (push to `ruzzidanali/ruzzidan-husnina-v2`, import into a new Vercel project, framework "Other", no build command), reading RSVPs in Supabase, delete test rows before launch.
- [ ] **Step 3: Verify** — run both test suites (all pass); Playwright full-page screenshots at 390x844 of cover, invite (top to bottom), RSVP; set reference stills beside them and list any visible section mismatch; fix or note each.
- [ ] **Step 4: Commit** `git add -A && git commit -m "docs: art prompts and README"`
