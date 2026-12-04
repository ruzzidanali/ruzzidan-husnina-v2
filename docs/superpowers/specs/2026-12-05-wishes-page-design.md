# Wishes & Du'a page - Design (short)

Date: 2026-12-05 · Repo: `ruzzidan-husnina-v2` · Builds on `2026-12-04-calla-invitation-design.md`

## Intent
A fourth page where guests read the wishes and du'a others left, so the invitation feels full of love from family and friends. No reference in the video; it follows the invitation's own calla-lily, cream and lace style.

## Decided by Ruzzidan
- Wishes come **only** from the RSVP form ("Wishes & Du'a" box), from guests attending or not. They show on this page only after the guest taps RSVP. No form on this page.
- Approach **A**: a fourth view inside `index.html`, reading the existing Supabase `wishes` table.

## Approaches considered
- **A. Fourth view in the same file (chosen).** Same pattern as cover / invite / RSVP; REST read of `wishes`, fresh each time the page opens; song keeps playing. Others' new wishes appear on reopen, not live.
- B. Live wall (A + Supabase realtime): magical on the day, but a ~50 KB library and an open connection on every phone.
- C. Separate `wishes.html`: splits music, menu and fonts; the song would restart.

## Design
- **Route:** view `#wishes`; menu becomes `Husnina & Ruzzidan · Invitation · RSVP · Wishes` ("The Invitation" shortened so four fit on 320 px).
- **Ways in:** the menu, and a "Read wishes from others" link on the RSVP thank-you screen.
- **Layout (top to bottom):**
  - a dark lily band with "Wishes & Du'a" in Pinyon Script and the line "Words of love from our family and friends"
  - a count, e.g. "48 wishes"
  - wish cards, newest first
  - a "Show more wishes" button
  - a "Leave your wish" button that opens the RSVP view
- **Card:** cream card with a soft lace-like border, wish text in italic Lora, the name below in Pinyon Script, and the date in small caps ("5 DEC 2026", Kuala Lumpur time, `Asia/Kuala_Lumpur`).
- **Data:**
  - `GET /rest/v1/wishes?select=name,message,created_at&order=created_at.desc&limit=20&offset=N` with the publishable key; anonymous reads only see `approved = true` rows (existing RLS).
  - The count comes from the `Content-Range` header (`Prefer: count=exact`).
  - Fetched each time the view opens; nothing cached between visits.
- **States:**
  - Loading: "Loading wishes…".
  - Empty: "Be the first to leave a wish", linking to RSVP.
  - Error: "Wishes couldn't load. Please try again", with a retry button.
- **Hiding a wish:** untick `approved` in the Supabase dashboard. No code change.
- **Safety:** every wish and name rendered as text only (`textContent`), never as HTML.

## My calls (for review)
- Page size 20; newest first; "Show more" adds 20.
- Dates shown in Malaysia time.
- After a guest RSVPs with a wish, "Read wishes from others" opens the page freshly loaded, so their wish is at the top.
- Line breaks inside a wish are kept; long words wrap.

## Non-goals
Live updates, likes or replies, editing or deleting from the page, a wish form on this page.

## Before launch (unchanged)
Delete the test rows from `wishes` (and `rsvps`) in Supabase, or untick `approved` on the test wishes.
