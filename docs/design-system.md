# Design system v3 — "Industrial brochure" (current)

Chosen by the owner on 2026-12-15 from three rendered direction samples (`output/design_options/`: A brochure, B keynote dark, C colour block) after v2 was judged too plain.
Implementation: `presentation/css/deck.css` and `presentation/css/slides.css`.

- **Look:** an industrial equipment brochure. White pages, half-page or full-height renders and photos, black bold headlines, grey tint panels for diagrams and data.
- **One accent:** safety yellow #FFC400 (factory floor marking). It is used as tag squares, the yellow bar, highlighter underlines on key figures and punch lines, and solid yellow panels for the one thing that matters on a slide (Overkill, AI model, the bridge alarm row, the closing question).
- **Status:** green #1F8A4C pass · yellow review · red #D0342C defect. The video (slide 10) and the live demo (slide 12) stay dark, as machine screens.
- **Type:** Barlow (SIL OFL, google/fonts). Headlines Semi Condensed Bold 84–150 px, key figures Condensed Bold 150–280 px, body Regular/Medium ≥ 24 px.
- **Blueprint production line (current default; owner chose style B from a two-style direction demo):** the deck is one long isometric line drawn as an engineering blueprint (deep blue grid, white line art, translucent machines, mint/coral/yellow/sky accents). The camera drives station to station; each station pops its slides out as a card (88 % since 2026-12-16, raised from 80 % after classmates said the text was too small; the dashed tether to the machine was dropped because the larger card covers the station), swaps sheets in place, and pulls the card back before driving on. Title and thank-you sit on the blueprint without a card. Each card is drawn as a blueprint drawing sheet (2026-12-16, after the owner called the dark navy cards ugly): blueprint-blue paper with a 24/96 px grid, sheet trim plus an inner frame hairline, zone ticks along the top edge, and a title block strip (station, drawing name, speaker, sheet n of 23) that replaces the station plate the card used to cover. Inside the sheet, filled tint blocks become 2 px line boxes, photos are inset and framed with an offset hairline, the cost bars are outlined (only the customer-side cost is filled), and the attention curve uses a yellow hatch. Same-station page changes slide the old sheet out once and the new one in once. Slide content uses the dark theme (`css/dark.css`) tuned to blueprint colours in `css/line.css`. Earlier experiments (motion choreography, framed stations, web scroll, 3D scroll film) were removed.
- **Kept from v2:** sentence case, no mono caps chrome, no icon cards, no staggered animations, footer with section and page only, the assembly-drawing callouts on slide 9.

---

(Previous version, for reference)

# Design system v2 — "QA report"

Implementation: `presentation/css/deck.css` (tokens, type, engine UI) and `presentation/css/slides.css` (layouts).
v1 ("Inspection Line", navy + neon teal, mono caps chrome) was replaced on 2026-12-15 after the owner said it looked AI-generated; the owner then asked for a different typeface (Archivo → Barlow), and slides 13, 14 and 19 were rebuilt from our own renders because D's photos looked AI-generated. v1 files are kept only in this session's scratch backup.

## Why v1 read as AI-generated (audit with the frontend-design / design-taste skills)
| v1 trait | Why it is a tell | v2 change |
|---|---|---|
| Mono, tracked ALL-CAPS labels on every slide ("B · PROBLEM · FALSE ALARMS"), eyebrow kickers above headings | Template chrome that appears whatever the subject | Removed. A quiet sentence-case footer gives section + page only |
| One phrase per headline in a different colour | Most common generated-headline treatment | Headlines are one colour; emphasis comes from size and weight |
| Navy background with one neon teal accent | Default "tech" palette | Colour comes only from the factory **stack light**: green pass, amber review, red defect |
| Icons in rounded squares, identical cards, chips with dots used as decoration | SaaS card kit | Plain lists, tables, figure captions, annotated images |
| Staggered fade-and-rise on every element | Generic motion | Only a slide crossfade and the two reveals the speakers click |
| Em-dash fragments, "→" in copy, middle-dot meta strings | Generated copy patterns | Plain sentences in active voice |
| Inter / Inter Tight / JetBrains Mono, then Archivo | Default families | One family: **Barlow** (regular, semi condensed, condensed), a grotesk modelled on industrial and road signage |

## Direction
The deck should read like the engineering proposal a quality team would actually hand to its managers: figures with captions and sources, a drawing to scale, a process diagram, a metrics table. One memorable element: the rendered pilot line **annotated like an assembly drawing** (leader lines on slide 9), echoed by the inspection markers on the opening defect and in D's before/after beat.

## Tokens
| Role | Value |
|---|---|
| Night (render backdrop, photo slides) | #0B1620, raised #13222E, rule #2A3B48 |
| Paper (fact slides) | #F4F5F3, rule #CDD3D6 |
| Ink / steel (text on paper) | #121619 / #5A666E |
| Snow / haze (text on night) | #EEF1F2 / #9AA8B2 |
| Stack light, on paper | green #2E9B5F · amber #B97F00 · red #CC362D |
| Stack light, on night | green #57CC8F · amber #F2B42A · red #FF5E52 |

## Type
**Barlow** superfamily (SIL OFL 1.1, downloaded 2026-12-15 from the official google/fonts GitHub repository; TTF in `presentation/fonts/`, originals in `assets/fonts/barlow_ttf/`).
Declared as one CSS family with three widths: normal (100 %), Semi Condensed (87.5 %), Condensed (75 %).
Headlines: Semi Condensed SemiBold/Bold, sentence case. Key figures: Condensed Bold. Body: Barlow Regular/Medium.
Scale on the 1920 × 1080 stage: H1 112–150, H2 74–92, H3 32–44, lead 34–44, body ≥ 24. Footer/captions 17–18 px only.
JetBrains Mono appears only in machine readouts: the inspection screen (slide 11: clock, counters, recipe line) and the 3D station monitor.

## Layout
Left-aligned on a 120 px margin; headline at a fixed top (104 px) so slides line up when advancing.
Evidence (image, diagram, figure) takes most of the frame; text columns stay under ~45 characters.
Numbers only where content is a real sequence (the scenario timeline, the talk agenda, the pilot phases).

## Components
`.lamp.go/.wait/.stop` (status word with a lamp dot) · `.mark` (AOI-style corner brackets, with optional `<b>` label) ·
`.caption` (figure credit) · footer (from `data-label`) · `data-step` reveals.

## D's section
Same eight beats, order, images and headline wording as D's PDF. D's own body text restored on p5 ("We also need to set it up, label images and update the software."). Big figures use the stack-light green instead of D's teal. "That's a false alarm" is amber and "More time for real problems" green, so D's repeated image becomes a before/after (AOI flag → AI double-check).

## Projector checks
Text on night ≥ 12:1 contrast (snow), haze ≈ 7:1; steel on paper ≈ 5.6:1. Colour is always paired with a word.
Reduced motion disables the crossfade.

## Part C (slides 9–12, 2026-12-16)
- **Slide 9** is a drawing sheet like the others: the flow diagram reuses slide 5's grammar (boxes, arrows, the yellow "alarm" chip) and inserts one new yellow box, *AI double-check*, between the AOI and the inspector. Mint = back to the line, coral = to a person.
- **Slides 10–12 are full-screen views that zoom out of station 3** (`#world.full`): the card frame, title block and station dots are hidden so the 3D render and the screen get the whole stage.
- **3D labels:** navy plate, 1.5 px light keyline, 2.5 px leader with a ring dot on the 3D point; result labels carry a solid status bar (mint "Back to the line", coral "To an inspector"). A four-step strip at the bottom shows where the story is.
- **Inspection screen:** a plausible industrial HMI (title bar, tabs, board queue, image viewer, alarm list, route buttons, status bar) on slate #0B131B. Status colours: AOI alarm waiting = yellow #FFE27A (same yellow as the AOI alarm chip), false alarm = mint #4FD6A0, defect = coral #FF6B57, not sure = amber #FFB238. Colour is always paired with a word.
- **Honesty markers are part of the design:** amber outlined "Concept demo · simulated results" in the title bar, "No AI model is running here" in the status bar, "(simulated)" on the counters.
