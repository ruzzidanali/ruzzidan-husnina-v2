# Ruzzidan & Husnina: Calla-Lily Digital Invitation (v2) - Design

Date: 2026-12-04
Repo: `ruzzidanali/ruzzidan-husnina-v2` (new, separate from `ruzzidan-husnina`, which stays untouched).
The old site is still in testing and was never sent to guests, so sharing the Supabase tables with it is fine;
its test rows are deleted before launch as already planned.

## Intent and why

Ruzzidan is replacing his kampung-house scroll invitation with a new design
taken from a reference video he supplied (a Canva-built invitation by
kamu.dan.bunga: dark calla-lily cover, lace envelope, cream pages, silver and
lace photo frames). He wants it **the same as the video**. It is a real
invitation for his own guests, opened on phones from a WhatsApp link.

Success: a guest taps the link, sees the dark lily cover with the couple's
names, taps the envelope, scrolls a cream page that looks and moves like the
video, finds the venue in Maps or Waze, and sends an RSVP with a wish.

## Reference

The reference is Ruzzidan's screen recording (65 s, 576x1024, WhatsApp video, 2026-12-04).
Stills every 2 s are in `docs/reference/sheet_01-03.png`. Motion (envelope opening, fades,
menu switching) is the builder's interpretation of what the recording shows.

## Goals

- Look and flow match the reference video section for section (below).
- Phone-first (360-430 px wide); still usable on a desktop (centered column, max ~480 px).
- RSVP and wishes saved to the existing Supabase project.
- Real couple photos and a new song dropped in later by Ruzzidan without code changes.

## Non-goals

- No Gifts / DuitNow section (dropped on purpose).
- No public wishes wall (the video has none).
- No admin page; RSVPs are read in the Supabase dashboard as today.
- No `?to=` personalised guest name (not in the video). Builder's call to keep if trivial; default: leave out.

## Anti-goals

- Anything that looks like a generic template or the old kampung design.
- A slow first load on mobile data (keep total initial payload small; lazy-load photos).
- Broken RSVPs: a guest must never think they RSVP'd when the save failed.

## Content (fixed facts)

- Couple: **Ruzzidan & Husnina**. Full names: Muhammad Ruzzidan bin Mohd Ali & Siti Nur Husnina Nisa binti Mustaza.
- Monogram: **R H** in the reference's interlocking script style (replaces "A H").
- Date: Saturday, 3 July 2027, 11:00 AM - 4:00 PM (Asia/Kuala_Lumpur). Countdown target: 2027-07-03T11:00+08:00.
- Venue: No. 201, Lorong TSR 48, Taman Sri Rembau Fasa 2, 71300 Rembau, Negeri Sembilan.
  Google Maps and Waze buttons open search links for that address.
- Contact section: **two contacts, not parents**: Ruzzidan's sister and Husnina's auntie.
  Labels under the script names: "Groom's Sister" and "Bride's Auntie". One WhatsApp pill button each
  (opens `https://wa.me/<number>`). Names and numbers **to be supplied**; until then buttons are hidden.
  (Parents' names are not shown on this page.)
  (Builder's call) Names, labels, numbers and RSVP deadline live in one `CONFIG` block at the top of
  `index.html`, so filling them in later is a one-line edit.
- Language: **English**, matching the video.

## Page structure (match the video)

Top: slim cream text menu, three items: `Ruzzidan & Husnina` (cover/home),
`The Invitation` (main scroll), `RSVP` (RSVP view). Active item bold. Serif type.

1. **Cover** (full screen, dark): photographic calla lilies on near-black,
   "WE'RE GETTING MARRIED" small caps, names in large script ("Ruzzidan / & Husnina"),
   lace-edged cream envelope with the R H monogram, caption "CLICK ENVELOPE TO OPEN".
   Tapping the envelope: envelope flap/fade animation, music starts, goes to The Invitation.
2. **Opening card** (dark lily background): translucent lace card with names in script
   and "Are getting married!", then "CLICK TO PLAY OUR SONG" with a small player
   (prev / play-pause / next / progress). Small home icon top-left returns to cover.
3. **Story**: cream background, ornate silver oval frame holding photo #1,
   short love-story paragraph, a second line "Written by Allah...", "With Love,"
   then names in script.
4. **Countdown**: green grass photo band, "The countdown is on!" in script,
   `DDD : HH : MM : SS` with small labels (Days Hours Minutes Seconds).
5. **Reception Location**: script heading, DATE, date, venue name/address, two pill buttons
   Google Map / Waze.
6. **Kindly RSVP**: dark lily background, envelope with a red heart card holding photo #2
   ("Kindly Rsvp / click here"); tap opens the RSVP view.
7. **Our Timeline**: script heading, line-drawn icons in a 3 + 2 grid:
   11:00 AM Guests Arrival · 12:30 PM Arrival of Bride & Groom · 1:00 PM Ceremony / Dining ·
   1:40 PM Photography Session · 4:00 PM Farewells.
8. **Du'a**: dark lily background, cream lace square frame holding photo #3,
   "May Allah SWT bless our marriage with Love, Mercy, Patience, and Barakah and make them a means to Jannah. Aamiin".
9. **Contact**: R H monogram, "If you have any questions, please do not hesitate to contact us",
   the two contacts (sister, auntie) in script with role labels and WhatsApp pill buttons, "BACK TO TOP".

**RSVP view** (separate screen, same file): script "Rsvp" heading, two hearts with R and H,
intro "We love for you to be part of our celebration...", "PLEASE RSVP BEFORE <deadline>" (date from `CONFIG`),
fields: Your name · Your phone number · Will you be attending? (two stacked choice buttons
"Definitely, yes!" / "Sorry, can't make it") · How many guests including you? (shown only for yes) ·
Wishes & Du'a (optional) · [RSVP] button · "BACK TO HOME".

Motion: sections fade/slide up gently on scroll (respect `prefers-reduced-motion`).

## RSVP deadline

The deadline date lives in `CONFIG` (date **to be supplied**). After the end of that day
(Asia/Kuala_Lumpur), the RSVP form is **closed**: fields hidden, replaced by
"RSVPs are now closed. Please contact us if you have any questions." The Kindly RSVP card still
opens the view so guests see that message. Unit test covers before / on / after the deadline.
This is a page-level close only; the database keeps accepting inserts.

## Data

Reuse Supabase project `cgzgjpptvwliyuqfigzd` and its existing tables and RLS unchanged
(`rsvps`: name, phone, attendance `hadir|tidak_hadir`, pax 1-10; `wishes`: name, message, approved).
Publishable key only, never `service_role`.

- RSVP submit inserts one `rsvps` row. Phone stays required (table requires it).
- If Wishes & Du'a is non-empty, also insert one `wishes` row (name + message).
  RSVP row success is what the guest is told about; a failed wish insert is retried once, then
  shown as "wish not sent" without undoing the RSVP.
- Success state replaces the form with a thank-you. Failure keeps the form filled and shows an error.

## Approaches considered

- **A. One static `index.html`, no build (chosen by Ruzzidan: "make like the previous one").**
  Plain HTML/CSS/JS, Supabase via REST `fetch` as in v1, Vercel static deploy. Fast, familiar,
  reuses v1's tested logic (countdown, phone/RSVP validation, postRow). Cost: one long file.
- B. Astro static site: tidier components, but a build step and deps for one page.
- C. Next.js/React: server features not needed; heaviest load.

## Assets

Every asset is a file in `assets/`; missing files fall back to a neutral stand-in so the page
works before art arrives. (Builder's call) Stand-ins are for development only; the link goes to
guests once the real art, photos and song are in, so effort goes into prompts and drop-in, not
polished CSS imitations.

- **Photos (Ruzzidan supplies later):** `photo-story.jpg` (silver oval), `photo-rsvp.jpg` (heart card),
  `photo-dua.jpg` (lace square). Until then: soft cream/grey placeholder inside each frame.
- **Song (Ruzzidan supplies later):** `song.mp3`. Player works with one track; prev/next restart it.
  Missing file: player hidden.
- **Decorative art:** calla-lily dark backgrounds, lace envelope, lace card, silver oval frame,
  lace square frame, red heart card, grass band, timeline line icons, monogram.
  Plan: builder writes ChatGPT image prompts in `ART-PROMPTS.md` (Ruzzidan generates, as for v1);
  frames/envelope/heart ship as transparent PNG/WebP. Until then use CSS/SVG stand-ins
  (timeline icons and monogram can be SVG for good).

## Constraints

- Mobile Safari and Chrome on Android; works over slow 4G. Lazy-load below-the-fold images.
- Autoplay: audio only starts from the envelope tap (user gesture).
- Hosting: new Vercel project connected to the new repo, deploy on push; old site stays live.
- Do not copy the reference's artwork or Canva assets; recreate the look with Ruzzidan's own art.

## Left to the builder

- Fonts (a romantic script similar to the reference + a classic serif; Google Fonts OK).
- Exact animations, timings, spacing.
- Love-story text: write a short placeholder in the reference's tone, clearly marked for Ruzzidan to replace.
- Port and adapt v1's `tests/logic.test.js` and `tests/e2e.py` (mocked Supabase).
- README covering asset drop-in, deploy, managing RSVPs.
