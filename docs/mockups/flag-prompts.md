# Flag icons (the language dropdown)

Three small painted flags for the language dropdown (`.lang-switch`, owner 2026-12-07): English, French,
Spanish. Shown about 16 px tall in the button and the menu, by day and in the night edition, so they follow
the chapter icons (`chapter-icon-prompts.md`): painted, cut out to transparency.

## Setup (same for all three)

- OpenGen > **Image**, model **Nano Banana Pro**, aspect ratio **1:1**, largest size offered.
- **Reference:** chapter VIII's icon, `site/icons/ch08.png` (the champagne), uploaded as `@image1`, so the
  flags match the icons they sit beside.
- One at a time; check each before the next; originals to `assets-source/flags/` (gitignored) as
  `en.png`, `fr.png`, `es.png`.
- Check before keeping: one flag only, its whole rectangle visible, correct colours and layout, no pole
  finial lettering, **no letters, numbers or writing anywhere**, no signature, plain flat background.

## The shared ending (paste after every prompt)

```
A single small cloth flag, seen straight on, gently rippled by a light breeze, its whole rectangle visible and filling about three quarters of the frame's width, no flagpole. Painted in the style of @image1: oil on canvas in the manner of Sir John Lavery, loose confident brushwork, warm rich colour, slightly faded 1912 dyes, soft light from the upper left. Plain flat cream background, colour #F3E9D2, with no shadow, no texture and nothing else in the frame. Strong simple silhouette and clear colour fields that stay readable when shown very small, as an icon. No text, no letters, no numbers, no readable writing, no signature or artist's name in any corner, no border, no frame.
```

## The three prompts (each followed by the shared ending)

1. **English** (`en`): `@image1 The Union Flag of the United Kingdom as flown in 1912: dark navy blue field, white saltire with a thin red counterchanged saltire, and the red cross of St George edged in white, in proportion 2:1.`
2. **French** (`fr`): `@image1 The French tricolour: three equal vertical bands of blue, white and red, blue at the hoist, in proportion 3:2.`
3. **Spanish** (`es`): `@image1 The Spanish civil flag of 1912: three horizontal bands, red, a yellow band twice as tall in the middle, red, plain with no coat of arms, in proportion 3:2.`

## What was made (2026-12-07, Claude driving OpenGen in Chrome)

Nano Banana Pro, 1:1, 36 credits each; four sends, 144 credits (6,708 -> 6,564). The French flag came from
prompt 2 as written. The Spanish one from prompt 3 came out near-square with the top red faded to pink, so
Spain and the Union Flag were made from the French result instead (picked from Creations as `@image1`), which
also keeps the three alike:

- Spain: `@image1 Exactly the same rippled cloth flag as @image1: same size, same wide 3:2 shape, same angle, same folds, same light and the same oil brushwork, on the same plain cream background colour #F3E9D2, no flagpole. Only the colours change: it is now the Spanish flag, three horizontal bands, a deep crimson red band at the top, a golden yellow band twice as tall in the middle, and an equally deep crimson red band at the bottom. Both red bands the same strong saturated red, clearly darker than the background. Plain, with no coat of arms. No text, no letters, no numbers, no readable writing, no signature, no border, no frame.`
- Union Flag: the same opening (`same kind of rippled cloth flag ... no flagpole. Only the design changes:`), then `the Union Flag of the United Kingdom as flown in 1912, in a wide 2:1 shape: a dark navy blue field, a broad white diagonal saltire from corner to corner with a thin red diagonal saltire on it, and a broad upright red cross of St George edged in white across the middle. Correct and clearly readable layout, the crosses running exactly from the corners and the centre.` and the same closing line.

## What Claude does with them

`assets-source/flags/cut.py` (gitignored, with the originals; needs Pillow and numpy) flood-fills the cream
background from the corners to transparency (a colour key would eat the French white band), trims to the flag and
fits it in 72x48, saved as `site/flags/en.png`, `fr.png`, `es.png` (the page shows them at 24x16).
