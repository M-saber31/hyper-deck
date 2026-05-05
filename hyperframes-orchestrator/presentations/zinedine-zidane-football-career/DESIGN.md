# DESIGN.md

## Visual Design Language: Zinedine Zidane — A Football Legend

---

## 1. Palette

| Role | Hex | Notes |
|---|---|---|
| **Primary Background** | `#0d0d0d` | Deep black — cinematic, elite |
| **Primary Text** | `#f0ece0` | Warm off-white — readable, premium |
| **Accent 1** | `#c9a96e` | Gold — glory, trophies, legacy |
| **Accent 2** | `#1a3a6b` | French Navy Blue — national identity, Real Madrid nod |
| **Accent 3** | `#ffffff` | Pure white — contrast highlights, stat callouts |

> **Archetype base:** `dark-premium` — elevated with French navy to honor Zidane's identity as a French icon and his Real Madrid era.

---

## 2. Typography

| Role | Font | Weight | Size |
|---|---|---|---|
| **Heading** | Playfair Display | 700 (Bold) | 96px |
| **Sub-heading** | Playfair Display | 400 (Italic) | 52px |
| **Body** | Inter | 400 (Regular) | 28px |
| **Stat / Number Callout** | Inter | 800 (ExtraBold) | 120px |
| **Caption / Label** | Inter | 300 (Light) | 20px |

**Font Import URL:**
```
https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,400&family=Inter:wght@300;400;800&display=swap
```

> **Rationale:** Playfair Display brings editorial gravitas and old-world prestige to headings. Inter provides clean, modern contrast for data and body copy — mirroring Zidane's blend of artistry and precision.

---

## 3. Layout Principles

- **Canvas:** 1920 × 1080px
- **Margins:** 100px left/right, 80px top/bottom — generous breathing room
- **Safe Zone:** All critical content within a 1720 × 920px inner frame
- **Grid:** 12-column grid, 20px gutters — allows flexible asymmetric layouts
- **Visual Hierarchy:**
  1. Full-bleed background image (player photography, desaturated/darkened with overlay)
  2. Gold accent line or rule (4px height) as a section divider
  3. Heading anchored left or center depending on slide type
  4. Body text never exceeds 60% of slide width — avoids wall-of-text
- **Stat Slides:** Single large number centered, label below in caption size, gold color on the number
- **Image Treatment:** All photos converted to high-contrast black & white, overlaid with `#0d0d0d` at 50–60% opacity — maintains cinematic unity
- **Accent Line:** A 4px horizontal gold rule (`#c9a96e`) used consistently beneath every main heading as a signature element

---

## 4. Animation Style

| Property | Value |
|---|---|
| **Pace** | Measured and deliberate — not rushed |
| **Default Ease** | `power2.out` — smooth, confident deceleration |
| **Heading Entrance** | Fade up from +30px, duration 0.7s |
| **Body Text Entrance** | Fade in, staggered 0.15s per line, delay after heading |
| **Stat Number** | Count-up animation from 0, duration 1.2s, `power3.out` |
| **Image Entrance** | Slow Ken Burns zoom (scale 1.0 → 1.05), duration 6s, ease linear |
| **Slide Transition** | Cross-dissolve or horizontal wipe left — no bouncy or elastic effects |
| **Gold Rule** | Draws left-to-right, width 0 → full, duration 0.5s, after heading lands |
| **Exit** | Simple fade out, 0.4s — clean, no drama |

> **Guiding principle:** Every animation should feel like a slow-motion replay — purposeful, weighty, and worthy of the subject.

---

## 5. Mood

> **Legendary · Cinematic · Elegant · Nostalgic · Reverent**

This presentation should feel like a museum retrospective or a high-end sports documentary — the visual equivalent of watching Zidane's Marseille turn in slow motion. It honors the man as both an athlete and a cultural icon.

---

## 6. Do's ✅

- **Use full-bleed black & white photography** as background on key slides — action shots, trophy lifts, the 2006 World Cup
- **Highlight stats in gold** — goals, assists, trophies, Ballon d'Or wins — make numbers feel monumental
- **Include a timeline slide** using a horizontal gold line with navy nodes marking career milestones (Cannes → Bordeaux → Juventus → Real Madrid → Retirement)
- **Use chapter-style slide titles** (e.g., *"Chapter I: The Boy from La Castellane"*) to give the presentation a narrative arc
- **Incorporate subtle French and Algerian cultural references** in section openers — acknowledging his full identity
- **Dedicate one slide to the technique** — the Zidane roulette, the chest control — with a visual diagram or freeze-frame style graphic
- **End with a quote slide** — his own words, large Playfair italic, gold, centered on black
- **Maintain consistent left-alignment** on text-heavy slides for readability

---

## 7. Don'ts ❌

- **Don't use bright, saturated colors** — no neon, no gradients with pink or orange; this is not a hype reel
- **Don't use more than 3 typefaces** — Playfair Display and Inter are sufficient; do not introduce a third
- **Don't crowd slides with bullet points** — maximum 3 lines of body text per slide; let white space breathe
- **Don't reference the 2006 headbutt as a punchline** — treat it with the same gravity as every other moment; it is part of the story, not a meme
- **Don't use stock-style clip art or flat icons** — if iconography is needed, use thin-line monochrome icons only
- **Don't animate everything** — static elements on some slides create intentional pause and emphasis
- **Don't use auto-play transitions faster than 0.5s** — rushing dishonors the subject
- **Don't use white backgrounds** — even "lighter" slides should use `#1a1a1a` or a dark photo overlay, never pure white

---

*Design direction by Visual Design Studio — crafted for a 1920×1080 video presentation format.*