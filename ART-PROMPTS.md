# Artwork for the invitation

Put every file in `assets/`. Each one is optional: until a file exists, the page shows a simple stand-in.
Any of `.webp`, `.png` or `.jpg` works for images (the page tries them in that order), so `lily-bg.jpg` and `lily-bg.webp` are both fine.
Keep each image under about 400 KB (squoosh.app is a quick way to shrink them).

"Transparent" below means a PNG or WebP with a see-through background, so the page colour shows around the object.
In ChatGPT, add "on a transparent background, PNG" to the prompt, or remove the background afterwards.

## Decorative art (you generate)

| File | Size | Used for |
|---|---|---|
| `lily-bg.jpg` | 1080 x 1920 | dark backdrop on the cover, opening card, Kindly RSVP and du'a sections |
| `envelope.png` | 1200 x 800, transparent | the envelope on the cover |
| `lace-card.png` | 1200 x 1200, transparent | the lace napkin on the opening screen (the page writes "Nina & Idan" on it) |
| `frame-silver.png` | 1300 x 1000, transparent centre | oval frame around the story photo (your photo shows through the opening) |
| `frame-lace.png` | 1024 x 1280, on pure black | lace frame around the du'a photo (black background on purpose: the page blends the black away) |
| `heart-card.png` | 1000 x 900, transparent | the red heart in the Kindly RSVP section (the page writes "Kindly Rsvp / Click here" on it) |
| `kindly-envelope.png` | 1200 x 1000, transparent | the open envelope in the Kindly RSVP section (split into `kindly-env-back` and `kindly-env-front` so the heart and polaroid sit inside; the plain paper under the lace was lengthened to fit the logo) |
| `polaroid.png` | 800 x 1000, transparent window | the polaroid frame around your RSVP photo |
| `grass.jpg` | 1440 x 640 | meadow band behind the countdown |
| `tl-arrival.png`, `tl-rings.png`, `tl-dining.png`, `tl-photo.png`, `tl-car.png` | 1024 x 1024, plain white background | the five Our Timeline drawings (the page blends the white into the cream) |
| `lockets.png` | 1024 x 1024, plain white background | the two heart lockets with H and R under "Rsvp" (the page blends the white into the cream) |
| `og.jpg` | 1200 x 630 | the preview picture WhatsApp shows with the link (see README) |

### Prompts

**lily-bg**
> Fine-art still-life photograph in the style of a Dutch master painting: three tall white calla lilies with long, smooth, dark-green stems against a pure deep black background. One large calla bloom in the upper left corner, partly cut off by the frame, its petal curling open and lit softly from the upper left, showing the yellow spadix inside. Two more stems rise from the bottom of the frame and cross diagonally, one with a closed bud near the top right edge. Big wide leaves at the bottom left, almost lost in shadow. Dramatic low-key lighting, rich shadows, velvety texture, photorealistic, sharp focus, subtle film grain. Keep the centre of the image dark and fairly empty (text goes there). Vertical 9:16, 1080 x 1920. No text, no people, no vase, no border.

**envelope**
> Photorealistic product photo of an empty wedding envelope seen straight on and perfectly flat, landscape 4:3. The envelope is made of translucent frosted vellum paper in soft ivory, slightly see-through. The flap is closed and points down to the centre, and both edges of the flap are trimmed with wide, delicate ivory Chantilly lace with a scalloped floral edge. No monogram, no text, no seal, no shadow on the background. Soft even studio light. Transparent background, PNG.

The page puts your RH logo and "Click envelope to open" on the envelope itself, so the image must stay plain.

**lace-card** (the napkin)
> Photorealistic top-down photo of a single square vintage lace handkerchief lying perfectly flat, seen straight on and centred. Ivory-white Chantilly lace border about one fifth of the width, with a floral pattern of roses and leaves, and a deeply scalloped, wavy outer edge with rounded lobes at each corner. The centre is plain, sheer ivory tulle, see-through and empty. Delicate and airy, soft even light, no shadow. No text, no monogram, no embroidery in the centre. On a transparent background, PNG, square 1:1.

The page writes "Nina & Idan" on the napkin and lets the lily show through its sheer centre, so ask for an empty centre and a transparent background.

**frame-silver**
> Photorealistic product photo of an ornate antique silver baroque picture frame, horizontal oval, seen perfectly straight on. Heavy cast silver with deep scrolls, acanthus leaves, small flowers and a beaded inner rim, polished highlights and darker tarnish in the recesses, like a Victorian mirror frame. The frame is a thick band about one tenth of the width all round, and the oval opening takes up most of the inside. The opening is completely empty and transparent, with no glass, photo, mirror or background inside it. Soft studio light from the upper left, no shadow on the background. Transparent background, PNG, landscape 4:3, 1300 x 1000.

**frame-lace**
> Photorealistic top-down photo of an ornate antique ivory lace photo frame lying flat, portrait 4:5. The outer edge is a wavy, scalloped Victorian outline with rounded lobes and soft curved corners, like a vintage lace doily cut into a frame shape. The lace band is wide and filled with a floral pattern of roses, leaves and small flowers in fine ivory-white thread, delicate and slightly see-through. In the centre is a plain tall rectangular opening, about 60% of the width and 64% of the height, completely empty and pure black. The whole frame lies on a solid pure black background (#000000), with nothing else in the image. Soft even light, no shadow, no text, no photo inside. 1024 x 1280.

The black background and black opening are deliberate: the page blends the black away, so the lace stays see-through over the lilies like in the video, and your photo shows through the opening.

**heart-card**
> Photorealistic photo of a single heart-shaped card cut from thick deep burgundy-red cotton paper, the colour of dried roses (#8c3b38), with a soft matte texture and slightly rounded, clean edges. Seen perfectly straight on, flat, upright, symmetrical, plain with nothing printed on it. Soft even light, no shadow. No text, no lace, no decoration. Transparent background, PNG, 1000 x 900.

**kindly-envelope**
> Photorealistic product photo of an open ivory wedding envelope seen straight on from the front. The top flap is folded open and points straight up behind the envelope. The front pocket has a V-shaped opening dipping to the middle, and both edges of the V are trimmed with delicate ivory Chantilly lace with a scalloped floral edge; the open flap has the same lace along its edges. The envelope is empty, and the inside back panel is plain ivory. Soft matte paper texture, soft even light, no shadow. No monogram, no text, no seal. Transparent background, PNG, 1200 x 1000.

**polaroid**
> Photorealistic instant-film photo frame, the classic polaroid shape: warm off-white card border, thin on the top and sides and thick at the bottom, slightly matte with a faint paper texture. Seen straight on, upright, flat. The photo window is completely empty and transparent, with no picture inside. No text, no tape, no shadow. Transparent background, PNG, portrait 800 x 1000.

**grass**
> Photorealistic wide landscape photo of a wild meadow at dusk, seen from eye level close to the ground. Tall soft green grass fills the whole frame, dotted with small white wildflowers like Queen Anne's lace and baby's breath, some in sharp focus in the middle and the rest softly blurred in front and behind. Muted, slightly dark sage and olive greens, soft diffused light, calm and romantic, gentle film grain. No sky, no horizon, no people, no buildings, no text. Even tone across the image so white text can sit on top. Horizontal 9:4, 1440 x 640.

### RSVP lockets

**lockets**
> Hand-drawn ink line illustration in the style of a delicate wedding stationery sketch: thin black fine-liner pen lines of even weight, slightly loose like a real pen drawing, no colour, no fill, no shading, no grey, pure black lines on a plain pure white background. Subject: two small heart-shaped lockets side by side, slightly overlapping and tilted towards each other, hanging from thin chains that meet at the top in a small tied ribbon bow. The left locket has a capital letter "H" engraved in the centre and the right locket has a capital letter "R", both in a simple elegant serif. Centred with generous white space around it, square 1024 x 1024, no other text.

### Our Timeline drawings

Generate all five in the same ChatGPT chat so the style matches. Start each with the style line, then add the subject.

Style line (same for all five):
> Hand-drawn ink line illustration in the style of a delicate wedding stationery sketch: thin black fine-liner pen lines of even weight, slightly loose and imperfect like a real pen drawing, no colour, no fill, no shading, no grey, no shadow, pure black lines on a plain pure white background, the drawing centred with generous white space around it, square 1024 x 1024, no text except where stated.

**tl-arrival** (11.00 AM Guests Arrival)
> [style line] Subject: a small A-frame welcome sign board standing on the ground at a three-quarter angle, its front panel showing a little bunch of wild flowers, with the word "WEDDING" hand-lettered along the top edge of the panel.

**tl-rings** (12.30 PM Arrival of Bride & Groom)
> [style line] Subject: two interlocking wedding rings hanging from a soft silk ribbon tied in a big loose bow above them, the long ribbon tails curling and flowing down to both sides.

**tl-dining** (1.00 PM Ceremony & Dining)
> [style line] Subject: a round dinner plate seen from above with a napkin folded and tied across it with a ribbon, a fork on the left, and a knife and spoon on the right, laid out like a formal table setting.

**tl-photo** (1.40 PM Photography Session)
> [style line] Subject: a vertical photo-booth strip of three frames, each frame a simple cute cartoon of a bride and groom smiling cheek to cheek, the strip slightly tilted and overlapping a small card with a tiny heart drawn on it.

**tl-car** (4.00 PM Farewells)
> [style line] Subject: a small vintage convertible wedding car at a three-quarter angle, with a bouquet of flowers on the bonnet and a long flowing ribbon or veil trailing from the back of the car.

The page writes the names, "Kindly Rsvp", the monogram and all other text itself, so ask for images without text.

## Your photos (real)

| File | Shape | Where |
|---|---|---|
| `photo-story.jpg` | landscape, about 4:3 | inside the silver oval (story) |
| `photo-rsvp.jpg` | portrait, about 3:4 | the small photo card on the Kindly RSVP heart |
| `photo-dua.jpg` | square | inside the lace frame (du'a) |

At least 1080 px on the long side, under 400 KB. The centre of each photo is what shows, so keep faces near the middle.

## Song

`song.mp3`: the song guests hear after they tap the envelope. It loops. Keep it under about 4 MB (128 kbps is plenty).
Without the file, the song player is hidden.
