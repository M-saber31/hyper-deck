# slide-forge 🎬

A **multi-agent AI pipeline** that turns a one-line prompt into a fully animated HTML presentation — complete with real stock photos, GSAP motion graphics, a browser-based slideshow UI, and an optional MP4 render.

Built with **LangGraph** + **Claude Sonnet 4.6** + **Hyperframes**.

---

## Demo — "Zinedine Zidane Football Career"

> Prompt: `"Create a 10-slide presentation summarizing Zinedine Zidane football career"`

### Slideshow preview

**Slide 1 — The Boy from La Castellane**

![Slide 1](docs/screenshots/zidane-slide-01.png)

**Slide 5 — The Best in the World**

![Slide 5](docs/screenshots/zidane-slide-05.png)

**Slide 8 — The Final Act**

![Slide 8](docs/screenshots/zidane-slide-08.png)

### Rendered video

<video src="hyperframes-orchestrator/presentations/zinedine-zidane-football-career/renders/presentation.mp4" controls width="100%"></video>

> **Note for GitHub viewers:** if the video doesn't play inline, download it directly:
> [`renders/presentation.mp4`](hyperframes-orchestrator/presentations/zinedine-zidane-football-career/renders/presentation.mp4)

> To generate your own video: `python main.py "your topic here"` — the MP4 lands in `presentations/{name}/renders/presentation.mp4`

---

## What it does

1. You type a prompt.
2. Eight specialised AI agents collaborate through a LangGraph pipeline.
3. You get a `presentation.html` (interactive slideshow, opens in any browser) and optionally a rendered `presentation.mp4`.

Each agent has a distinct skill set — researcher, visual designer, scriptwriter, storyboard artist, image curator, HTML/GSAP developer, QA engineer, and video renderer. They share a single typed state object and hand off cleanly through the pipeline.

---

## Features

- **One-prompt to full presentation** — research, design, script, and code all handled automatically
- **Real stock photos** — Pexels API fetches a relevant landscape photo for every slide
- **Animated slides** — GSAP timelines with slide-ins, counters, fade-ups, exit animations
- **Browser slideshow UI** — prev/next buttons, dot indicators, keyboard navigation, fullscreen mode
- **MP4 export** — Hyperframes CLI renders the HTML to video via Puppeteer + FFmpeg
- **Validation loop** — automatic lint → fix → retry cycle (up to 3×) before presenting
- **Human review gates** — optional `--review` flag pauses for approval before composition and render
- **Parallel agents** — research and design run concurrently, cutting wall-clock time
- **Configurable** — `--beats N` to set slide count, `--no-render` to skip MP4

---

## Architecture

```
User Prompt
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│  plan_agent   — parse prompt → project name, beat count, style  │
└──────────────────────────────┬──────────────────────────────────┘
                               │
            ┌──────────────────┴──────────────────┐
            │  (parallel)                         │
            ▼                                     ▼
┌────────────────────────┐         ┌────────────────────────────┐
│  research_agent        │         │  design_agent              │
│  → RESEARCH.md         │         │  → DESIGN.md               │
│  facts · narrative arc │         │  palette · typography      │
│  beat breakdown        │         │  animation style · mood    │
└─────────────┬──────────┘         └──────────────┬─────────────┘
              │                                   │
              └──────────────┬────────────────────┘
                             │  (fan-in)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  script_agent  (2 LLM calls)                                    │
│  Call 1 — narration script  → SCRIPT.md   (plain text)         │
│  Call 2 — structured beats  → STORYBOARD.md + beats[]          │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  asset_agent  — Pexels API search + download per beat           │
│  → assets/beat-N-image.jpg                                      │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                  ┌────────────┴────────────┐
                  │  retry loop (max 3×)    │
                  ▼                         │
┌────────────────────────────┐             │
│  composition_agent         │             │
│  one LLM call per beat     │             │
│  → compositions/beat-N.html│             │
│  → index.html              │             │
└────────────────┬───────────┘             │
                 │                         │
                 ▼                         │
┌────────────────────────────┐             │
│  validator_agent           │             │
│  Python lint (no-render)   │  ─ FAIL ───►┘
│  CLI lint+validate (render)│
└────────────────┬───────────┘
                 │ PASS
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│  presentation_agent  — inline all beats → presentation.html     │
│  slideshow UI: prev/next · dots · keyboard · fullscreen         │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                        ┌──────┴──────┐
                   --no-render    (default)
                        │              │
                       END             ▼
                          ┌────────────────────────┐
                          │  renderer_agent        │
                          │  npx hyperframes render│
                          │  → renders/preso.mp4   │
                          └────────────────────────┘
```

---

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.11+ | |
| Node.js | 18+ | for `npx hyperframes` |
| FFmpeg | any | required for MP4 render only |
| Chrome / Chromium | any | required for MP4 render only |

---

## Installation

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/slide-forge.git
cd slide-forge/hyperframes-orchestrator

# 2. Create virtual environment
python -m venv venv

# Windows
.\venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt
```

Create a `.env` file in `hyperframes-orchestrator/`:

```env
ANTHROPIC_API_KEY=sk-ant-...
PEXELS_API_KEY=your-pexels-key-here
```

- **Anthropic key** → [console.anthropic.com](https://console.anthropic.com) (free $5 credit on signup)
- **Pexels key** → [pexels.com/api](https://www.pexels.com/api) (completely free, no card required)

---

## Usage

All commands run from the `hyperframes-orchestrator/` directory with the venv active.

```bash
# Fastest — generates slideshow only, no MP4 (~2-4 min)
python main.py "Create a 10-slide presentation summarizing Zinedine Zidane football career" --no-render

# Full run — slideshow + MP4 render (~10-20 min depending on slide count)
python main.py "Investor deck on Q2 SaaS metrics" --beats 6

# Override slide count
python main.py "Brief intro to quantum computing" --beats 4 --no-render

# Interactive review — pause before composition and before render
python main.py "Product launch for our new API" --review --no-render
```

### After the run

```bash
cd presentations/zinedine-zidane-football-career

# Open the browser slideshow
npm run dev
# → open http://localhost:3002/presentation.html

# Render to MP4 (if you used --no-render but want video later)
npx hyperframes@0.4.43 render --output renders/presentation.mp4
```

### Slideshow controls

| Key / Action | Effect |
|---|---|
| `→` or `Space` | Next slide |
| `←` | Previous slide |
| Click dot | Jump to that slide |
| `F` | Toggle fullscreen |
| `Esc` | Exit fullscreen |

---

## Example output

Running the Zidane prompt produces:

```
presentations/zinedine-zidane-football-career/
├── package.json
├── hyperframes.json
├── meta.json
│
├── RESEARCH.md          ← career facts, stats, narrative arc
├── DESIGN.md            ← cinematic dark palette, typography, animation style
├── SCRIPT.md            ← beat-by-beat narration
├── STORYBOARD.md        ← visual descriptions per beat
│
├── assets/
│   ├── beat-01-image.jpg   ← Pexels: Marseille neighbourhood
│   ├── beat-02-image.jpg   ← Pexels: youth football training
│   ├── beat-03-image.jpg   ← Pexels: Juventus stadium
│   ├── beat-04-image.jpg   ← Pexels: World Cup trophy
│   ├── beat-05-image.jpg   ← Pexels: Ballon d'Or
│   ├── beat-06-image.jpg   ← Pexels: Real Madrid Bernabeu
│   ├── beat-07-image.jpg   ← Pexels: Champions League final
│   ├── beat-08-image.jpg   ← Pexels: 2006 World Cup
│   ├── beat-09-image.jpg   ← Pexels: coaching training ground
│   └── beat-10-image.jpg   ← Pexels: football legacy
│
├── compositions/
│   ├── beat-01-the-boy-from-la-castellane.html
│   ├── beat-02-first-steps-cannes-bordeaux.html
│   ├── beat-03-the-black-and-white-years.html
│   ├── beat-04-1998-a-nation-united.html
│   ├── beat-05-the-best-in-the-world.html
│   ├── beat-06-the-galactic-real-madrid.html
│   ├── beat-07-the-greatest-moments.html
│   ├── beat-08-the-final-act.html
│   ├── beat-09-the-manager.html
│   └── beat-10-the-legacy-of-zidane.html
│
├── index.html              ← hyperframes root composition
├── presentation.html       ← ✅ open this in the browser
│
└── renders/
    └── presentation.mp4    ← final video (if rendered)
```

Terminal output:

```
[plan]        Project: zinedine_zidane_football_career
[plan]        Beats: 10 | Duration: 150.0s | Style: dynamic, bold, cinematic, dark
[plan]        Directory: presentations\zinedine-zidane-football-career

[research]    Written RESEARCH.md (7384 chars)
[design]      Written DESIGN.md (6108 chars)

[script]      Written SCRIPT.md + STORYBOARD.md
[script]      10 beats | 92.0s total
  beat-01 — The Boy from La Castellane    (8.0s @ 0.0s)
  beat-02 — First Steps Cannes Bordeaux   (8.0s @ 8.0s)
  beat-03 — The Black and White Years     (10.0s @ 16.0s)
  beat-04 — 1998 A Nation United          (10.0s @ 26.0s)
  beat-05 — The Best in the World         (9.0s @ 36.0s)
  beat-06 — The Galactic Real Madrid      (10.0s @ 45.0s)
  beat-07 — The Greatest Moments         (9.0s @ 55.0s)
  beat-08 — The Final Act                 (8.0s @ 64.0s)
  beat-09 — The Manager                   (10.0s @ 72.0s)
  beat-10 — The Legacy of Zidane          (10.0s @ 82.0s)

[asset]       Fetching images for 10 beats…
  [beat-01]   ✓  saved (Pexels)
  [beat-02]   ✓  saved (Pexels)
  ...
[asset]       10/10 images downloaded

[composition] Building 10 beats (retry=0)
  ✓ compositions/beat-01-the-boy-from-la-castellane.html    [image]
  ✓ compositions/beat-02-first-steps-cannes-bordeaux.html   [image]
  ...
  ✓ index.html (bg=#0a0e1a)

[validator]   Python lint on 10 composition(s)…
[validator]   PASSED

[presentation] Written presentation.html (10 slides)

══════════════════════════════════════════
COMPLETE
Project dir  : presentations\zinedine-zidane-football-career
Beats        : 10 slides
Validation   : PASSED

To open the slideshow:
  cd presentations\zinedine-zidane-football-career
  npm run dev
  # then open  http://localhost:3002/presentation.html
══════════════════════════════════════════
```

---

## Project structure

```
slide-forge/
├── hyperframes-orchestrator/       ← main Python package
│   ├── main.py                     ← CLI entry point
│   ├── config.py                   ← LLM initialisation (Claude Sonnet 4.6)
│   ├── requirements.txt
│   ├── .env.example
│   │
│   ├── graph/
│   │   ├── state.py                ← ProjectState TypedDict
│   │   └── orchestrator.py         ← LangGraph StateGraph (full pipeline)
│   │
│   ├── agents/
│   │   ├── prompts.py              ← all system prompts
│   │   ├── plan_agent.py           ← parse prompt → project scaffold
│   │   ├── research_agent.py       ← content & narrative research
│   │   ├── design_agent.py         ← visual design language
│   │   ├── script_agent.py         ← narration + structured beats
│   │   ├── asset_agent.py          ← Pexels image fetch per beat
│   │   ├── composition_agent.py    ← HTML/GSAP generation per beat
│   │   ├── validator_agent.py      ← lint + fix loop
│   │   ├── presentation_agent.py   ← assemble slideshow HTML
│   │   └── renderer_agent.py       ← MP4 render via Hyperframes CLI
│   │
│   └── tools/
│       └── hyperframes_tools.py    ← CLI wrappers, file helpers, scaffolding
│
└── my-preso/                       ← example Hyperframes project (reference)
    ├── index.html
    ├── compositions/
    └── .agents/skills/             ← embedded Hyperframes agent skills
```

---

## Agent skills

| Agent | Prompt / Skill | LLM call |
|---|---|---|
| `plan_agent` | `PLAN_SYSTEM_PROMPT` — presentation strategist | structured → `ProjectPlan` |
| `research_agent` | `RESEARCH_SYSTEM_PROMPT` — content specialist | plain text → `RESEARCH.md` |
| `design_agent` | `DESIGN_SYSTEM_PROMPT` — visual design director | plain text → `DESIGN.md` |
| `script_agent ①` | `SCRIPT_NARRATIVE_PROMPT` — script writer | plain text → `SCRIPT.md` |
| `script_agent ②` | `SCRIPT_BEATS_PROMPT` — storyboard artist | structured → `BeatList` |
| `composition_agent` | `COMPOSITION_SYSTEM_PROMPT` — Hyperframes HTML developer | raw HTML `<template>` |
| `validator_agent` | `VALIDATOR_SYSTEM_PROMPT` — QA engineer | JSON `{passed, errors, fix}` |
| `presentation_agent` | — no LLM — | Python assembly → `presentation.html` |
| `asset_agent` | — no LLM — | Pexels REST API → JPEG images |
| `renderer_agent` | — no LLM — | Hyperframes CLI → `.mp4` |

The composition agent knows the full **Hyperframes composition ruleset**:
- `window.__timelines["id"] = tl` registration
- GSAP `{ paused: true }` timelines
- `fromTo()` only (deterministic animations)
- Scoped CSS selectors per composition
- 1920×1080 canvas, `position: absolute` layout
- No `repeat:-1`, no `Math.random()`, no `setTimeout`

---

## Configuration

| Variable | File | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | `.env` | Claude API key — all LLM calls |
| `PEXELS_API_KEY` | `.env` | Pexels API key — stock photos per beat |

If `PEXELS_API_KEY` is missing, the asset agent is skipped silently and compositions are built with LLM-generated SVG graphics only.

---

## Tech stack

| Layer | Technology |
|---|---|
| Orchestration | LangGraph 1.1 (StateGraph, parallel fan-out, conditional edges) |
| LLM | Claude Sonnet 4.6 via `langchain-anthropic` |
| Image search | Pexels REST API |
| Animation | GSAP 3.14.2 (CDN, embedded per composition) |
| Video render | Hyperframes CLI 0.4.43 (Puppeteer + FFmpeg) |
| Validation | Python regex lint (fast) + Hyperframes CLI lint (render mode) |
| Runtime | Python 3.11+ · Node.js 18+ |

---

## Cost estimate

| Run type | Approx cost |
|---|---|
| 5-slide `--no-render` | ~$0.08 – $0.15 |
| 10-slide `--no-render` | ~$0.15 – $0.30 |
| 5-slide full render | ~$0.10 – $0.18 |

Costs are for Anthropic API usage only. Pexels is free. Hyperframes CLI is free.

---

## License

MIT
