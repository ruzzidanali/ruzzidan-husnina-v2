# Wishes as Flying Lace Notes: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Replace the wishes list with one lace-napkin note at a time that flies in, floats, and flies out every 6 s.

**Architecture:**
- **Logic:** a pure stepping function goes in the `// <logic>` block, unit-tested in Node.
- **UI:** the `#wishes` view swaps `#w-list` and `#w-more` for a note stage, CSS keyframe animations and one timer.
- **Unchanged:** keyset fetching, `fetchWishes` and `wishCard`'s text-only rendering.

**Tech Stack:** vanilla JS and CSS in `index.html`; Node assert; Python Playwright, using `page.clock` to fast-forward time.

**Spec:** `docs/superpowers/specs/2026-12-05-wishes-page-design.md` (Revision 2026-12-05 section).

## Global Constraints
- **Timing:** 6000 ms per note. The fly-in and fly-out each take 900 ms or less.
- **Napkin art:** `assets/lace-note.webp`, made from the original napkin at full opacity, 600 px wide. CSS: `border-image: url(assets/lace-note.webp) 118 fill round`, `border-width: 44px`.
- **Position text:** `"{i+1} / {total}"`, using the loaded count when the total is unknown.
- **Reduced motion:** no transform animations, opacity only.

## Review Focus
1. **Long du'a:** a note with a 500-character du'a shows in full, inside the screen, with nothing clipped. Test: Task 2 `notes_long_wish_fits`.
2. **Pausing:** while paused (tapped), nothing advances even after 20 s. Test: Task 2 `notes_pause_on_tap`.
3. **Hidden page:** a hidden tab or another open page doesn't advance or fetch. Test: Task 2 `notes_stop_off_page`.
4. **Fast taps:** tapping › 5 times in quick succession leaves exactly one visible note, no stack. Test: Task 2 `notes_rapid_next`.
5. **One wish:** it stays put. There's no flying-out loop, and the arrows are hidden. Test: Task 2 `notes_single_wish`.

---

### Task 1: Stepping logic
**Files:** Modify `index.html` (logic block). Test `tests/logic.test.js`.
**Produces:** `wishStep(index, loaded, total, dir) -> {index, needMore}`
- **Forward (`dir` +1):**
  - if `index+1 < loaded`, go to `index+1`
  - else, if more exist (`total == null ? loaded % WISHES_PAGE === 0 && loaded > 0 : loaded < total`), go to `index+1` with `needMore: true`
  - else, loop to 0
- **Back (`dir` −1):** `index-1`, or wrap to `loaded-1`.
- **Nothing loaded (`loaded == 0`):** `{index: 0, needMore: false}`.
- [ ] Failing tests:
```js
await t('step forward', () => assert.deepStrictEqual(L.wishStep(0, 20, 48, 1), { index: 1, needMore: false }));
await t('step needs more at batch end', () => assert.deepStrictEqual(L.wishStep(19, 20, 48, 1), { index: 20, needMore: true }));
await t('step loops at the very end', () => assert.deepStrictEqual(L.wishStep(47, 48, 48, 1), { index: 0, needMore: false }));
await t('step back wraps to last loaded', () => assert.deepStrictEqual(L.wishStep(0, 20, 48, -1), { index: 19, needMore: false }));
await t('step unknown total, full batch', () => assert.deepStrictEqual(L.wishStep(19, 20, null, 1), { index: 20, needMore: true }));
await t('step unknown total, short batch loops', () => assert.deepStrictEqual(L.wishStep(6, 7, null, 1), { index: 0, needMore: false }));
await t('step nothing loaded', () => assert.deepStrictEqual(L.wishStep(0, 0, 0, 1), { index: 0, needMore: false }));
```
- [ ] Run `node tests/logic.test.js`. Expected: FAIL. Implement. Run again. Expected: all pass. Commit `feat: wish note stepping logic`.

### Task 2: Notes stage
**Files:** Modify `index.html`. Create `assets/lace-note.webp`. Test `tests/e2e.py`.
**Consumes:** `wishStep`, `fetchWishes`, `wishCard`, `WISHES_PAGE`.
**Produces:**
- **Stage:** `#w-stage`. It holds one `.wish.note` at rest; during a change, the leaving note gets `.leave`.
- **Controls:** `#w-prev`, `#w-next`, `#w-pos`.
- **Function:** `showWish(index, dir)`.
- **State:** `wishes` array, `wIndex`, and a `wPaused` flag, with `.paused` set on the stage.
- **Removed:** `#w-list` and `#w-more`.
- [ ] **Failing e2e.** Replace the list-based cases with:
  - `wishes_menu_and_count`: kept, but checks the first note and `#w-pos` == "1 / 48".
  - `notes_advance_every_6s`: install the clock. After 6.1 s, the note shows wish 1 and the position reads "2 / 48".
  - `notes_arrows`: › goes to wish 1. ‹ twice wraps to the last loaded wish (index 19).
  - `notes_fetch_next_batch`: stepping from 20 to 21 shows "21 / 48", and `wish_gets` == 2.
  - `notes_loop`: with 3 wishes, after 3 advances it's back to "1 / 3".
  - `notes_pause_on_tap`
  - `notes_stop_off_page`: open Invitation, then fast-forward 20 s. `wish_gets` stays the same and no timer fires.
  - `notes_rapid_next`
  - `notes_single_wish`
  - `notes_long_wish_fits`: the note's bottom edge sits within the page height, and `.wish-msg` scrollHeight <= clientHeight.
  - `wishes_new_wish_between_notes_no_duplicate`: step through all 48 plus 1 inserted. The messages seen have no duplicates.
  - `notes_reduced_motion`: with `reduced_motion='reduce'`, the note's `animationName` contains no `fly`.
  - Keep `wishes_render_as_text`, `wishes_keep_line_breaks_and_wrap`, `wishes_empty_and_error` and `rsvp_then_read_wishes` (first note is the guest's own wish), adapted to the note.
- [ ] Run them. Expected: FAIL. Implement.
  - **Animations:** keyframes `flyIn` (from `translate(-30px, 60px) rotate(-8deg)`, opacity 0), `float` (±4 px, ±1.2deg, 3 s alternate), `flyOut` (to `translate(60px, -90px) rotate(10deg)`, opacity 0). The tilt sign alternates per note.
  - **Timer:** a single `setTimeout` chain, cleared on every manual step.
  - **Pausing:** pause on the `visibilitychange` event and when another view is shown.
  - **Size:** the stage has `min-height: 300px`.
- [ ] Run `node tests/logic.test.js && python3 tests/e2e.py /tmp/shots`. Expected: all pass. Commit `feat: wishes as flying lace notes`.
