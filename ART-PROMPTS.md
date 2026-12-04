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
| `lace-card.png` | 1000 x 1000, transparent | the translucent lace card on the opening screen |
| `frame-silver.png` | 1200 x 920, transparent centre | oval frame around the story photo |
| `frame-lace.png` | 1000 x 1000, transparent centre | square lace frame around the du'a photo |
| `heart-card.png` | 1000 x 900, transparent | the red heart behind "Kindly Rsvp" |
| `grass.jpg` | 1080 x 400 | green band behind the countdown |
| `og.jpg` | 1200 x 630 | the preview picture WhatsApp shows with the link (see README) |

### Prompts

**lily-bg**
> Fine-art still life photograph, tall white calla lilies with long green stems against a deep black background, soft directional light from the upper left, rich shadows, moody and elegant, lots of dark empty space in the middle and lower half for text, vertical 9:16, no text.

**envelope**
> Photograph of a single cream linen wedding envelope seen straight on, flap closed, a delicate white lace trim along the edge of the flap, soft studio light, centred, on a transparent background, no text, no monogram.

**lace-card**
> A square translucent cream lace doily card with scalloped edges and fine floral lace pattern, slightly see-through, seen straight on, on a transparent background, no text.

**frame-silver**
> An ornate antique silver baroque oval mirror frame with scrolls and leaves, polished metal with soft reflections, seen straight on, the inside of the oval completely empty and transparent, on a transparent background, horizontal.

**frame-lace**
> A square cream lace frame with scalloped floral lace border, like a vintage doily with a square opening, seen straight on, the centre completely empty and transparent, on a transparent background.

**heart-card**
> A deep burgundy-red paper heart card with a slightly textured matte surface, seen straight on, plain with no text, soft shadow, on a transparent background.

**grass**
> Wide photograph of lush green meadow grass with tiny white wildflowers, soft natural light, slightly dark and moody, horizontal panorama, no people, no text.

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
