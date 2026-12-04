# Ruzzidan & Husnina: Wedding Invitation (v2)

Phone-first digital wedding invitation in the calla-lily style. One file (`index.html`), no build step.

## Files
- `index.html`: the whole invitation (cover, The Invitation, RSVP)
- `assets/`: artwork, photos and the song. Every file is optional. Names, sizes and ChatGPT prompts: `ART-PROMPTS.md`
- `tests/logic.test.js`: logic tests, `node tests/logic.test.js`
- `tests/e2e.py`: browser tests with Supabase mocked, `python3 tests/e2e.py /tmp/shots` (needs Python Playwright; screenshots go to the folder you name)
- `docs/`: design, build plan and reference stills

## Edit the details
Everything that may change is in the `CONFIG` block near the top of the script in `index.html`:
- `rsvpDeadline`: set to `'2027-07-03'`; exactly `'2027-06-01'` style (a mistyped date is ignored and the form stays open), or `null`. After the end of that day (Malaysia time) the form closes and says RSVPs are closed. While it is set, the RSVP page shows "PLEASE RSVP BEFORE …".
- `contacts`: name, label and phone for your sister and her auntie. A WhatsApp button appears once a phone number is filled in (any Malaysian format, e.g. `012-345 6789`).
- `story`, `storyLine2`: the love-story text (the current text is a placeholder).

## Add art, photos and song
Drop the files into `assets/` with the names in `ART-PROMPTS.md`, commit and push. No code changes needed.

## Publish
1. Create the repo `ruzzidanali/ruzzidan-husnina-v2` on GitHub and push this folder.
2. In Vercel: Add New, Project, import the repo. Framework preset "Other", no build command, output directory `.` (root).
3. Every push to `main` redeploys.
4. The WhatsApp preview picture is `assets/og.jpg` (1200 x 630). Live site: https://ruzzidan-husnina-v2.vercel.app/ (if the address changes, update the `og:url` and `og:image` lines near the top of `index.html`).

## Guests' answers
RSVPs and wishes go to the same Supabase project as the first invitation (`cgzgjpptvwliyuqfigzd`), tables `rsvps` and `wishes`.
- Read them in the Supabase dashboard, Table Editor. Export to CSV for Excel.
- Wishes are written from the RSVP form's "Wishes & Du'a" box (only when the guest writes one).
- Before sending the link to guests, delete the test rows from both tables.
- The page only holds the public publishable key. Never put the `service_role` key in this repo.
