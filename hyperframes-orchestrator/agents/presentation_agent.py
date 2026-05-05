import re
from pathlib import Path

from graph.state import ProjectState
from tools.hyperframes_tools import read_file, write_file

# ---------------------------------------------------------------------------
# HTML / CSS / JS templates  (plain strings — no f-string to avoid brace hell)
# ---------------------------------------------------------------------------

_CSS = """
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 100%; height: 100%; background: #0a0a0a; overflow: hidden; font-family: system-ui, -apple-system, sans-serif; }

  #wrapper {
    width: 100vw;
    height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: stretch;
    background: #0a0a0a;
  }

  #stage-container {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    position: relative;
    min-height: 0;
  }

  #stage {
    width: 1920px;
    height: 1080px;
    position: relative;
    transform-origin: center center;
  }

  .slide {
    position: absolute;
    top: 0; left: 0;
    width: 1920px;
    height: 1080px;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.35s ease;
  }
  .slide.active {
    opacity: 1;
    pointer-events: auto;
  }

  /* ---- nav bar ---- */
  #nav {
    height: 56px;
    flex-shrink: 0;
    background: rgba(0,0,0,0.88);
    backdrop-filter: blur(16px);
    border-top: 1px solid rgba(255,255,255,0.07);
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 0 20px;
    position: relative;
  }

  #progress-bar {
    position: absolute;
    top: 0; left: 0;
    height: 2px;
    background: rgba(255,255,255,0.55);
    transition: width 0.25s ease;
    pointer-events: none;
  }

  .nav-btn {
    background: rgba(255,255,255,0.08);
    color: #fff;
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 8px;
    padding: 5px 14px;
    font-size: 13px;
    cursor: pointer;
    transition: background 0.15s;
    user-select: none;
    white-space: nowrap;
  }
  .nav-btn:hover:not(:disabled) { background: rgba(255,255,255,0.18); }
  .nav-btn:disabled { opacity: 0.28; cursor: default; }

  #dots {
    display: flex;
    gap: 7px;
    align-items: center;
    flex-shrink: 0;
  }
  .dot {
    width: 7px; height: 7px;
    border-radius: 50%;
    background: rgba(255,255,255,0.22);
    border: none;
    cursor: pointer;
    padding: 0;
    transition: background 0.2s, transform 0.2s;
  }
  .dot.active { background: #fff; transform: scale(1.35); }
  .dot:hover:not(.active) { background: rgba(255,255,255,0.5); }

  #slide-title {
    flex: 1;
    color: rgba(255,255,255,0.55);
    font-size: 12px;
    text-align: center;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    letter-spacing: 0.02em;
  }

  #counter {
    color: rgba(255,255,255,0.38);
    font-size: 12px;
    min-width: 42px;
    text-align: right;
    flex-shrink: 0;
  }

  #fs-btn {
    background: none;
    color: rgba(255,255,255,0.55);
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 6px;
    width: 30px; height: 30px;
    cursor: pointer;
    font-size: 13px;
    display: flex; align-items: center; justify-content: center;
    transition: background 0.15s, color 0.15s;
    flex-shrink: 0;
  }
  #fs-btn:hover { background: rgba(255,255,255,0.12); color: #fff; }

  /* hide nav in true fullscreen so the slide fills the screen */
  :fullscreen #nav, :-webkit-full-screen #nav { display: none; }
  :fullscreen #stage-container, :-webkit-full-screen #stage-container { height: 100vh; }
"""

_JS = """
  const beatIds    = __BEAT_IDS__;
  const beatTitles = __BEAT_TITLES__;
  const total      = beatIds.length;
  let current      = 0;

  const stage      = document.getElementById('stage');
  const prevBtn    = document.getElementById('prev-btn');
  const nextBtn    = document.getElementById('next-btn');
  const counter    = document.getElementById('counter');
  const titleEl    = document.getElementById('slide-title');
  const progressBar= document.getElementById('progress-bar');
  const dotsEl     = document.getElementById('dots');
  const fsBtn      = document.getElementById('fs-btn');

  // Build dot indicators
  beatIds.forEach((_, i) => {
    const d = document.createElement('button');
    d.className = 'dot' + (i === 0 ? ' active' : '');
    d.title = beatTitles[i];
    d.onclick = () => goTo(i);
    dotsEl.appendChild(d);
  });

  function updateScale() {
    const availW = window.innerWidth;
    const availH = window.innerHeight - 56; // leave room for nav
    const scale  = Math.min(availW / 1920, availH / 1080);
    stage.style.transform = 'scale(' + scale + ')';
  }

  function goTo(idx) {
    if (idx < 0 || idx >= total) return;

    // Pause old timeline
    const oldTl = (window.__timelines || {})[beatIds[current]];
    if (oldTl && typeof oldTl.pause === 'function') oldTl.pause();

    // Update slide visibility
    document.querySelectorAll('.slide').forEach((s, i) => {
      s.classList.toggle('active', i === idx);
    });

    // Update dots
    document.querySelectorAll('.dot').forEach((d, i) => {
      d.classList.toggle('active', i === idx);
    });

    current = idx;

    // Restart new timeline
    const newTl = (window.__timelines || {})[beatIds[current]];
    if (newTl && typeof newTl.restart === 'function') newTl.restart();

    // Update UI labels
    counter.textContent  = (current + 1) + ' / ' + total;
    titleEl.textContent  = beatTitles[current] || '';
    prevBtn.disabled     = current === 0;
    nextBtn.disabled     = current === total - 1;
    progressBar.style.width = ((current + 1) / total * 100) + '%';
  }

  // Keyboard navigation
  document.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'Enter') { e.preventDefault(); goTo(current + 1); }
    if (e.key === 'ArrowLeft')                                         { e.preventDefault(); goTo(current - 1); }
    if (e.key === 'f' || e.key === 'F')                                toggleFullscreen();
    if (e.key === 'Escape')                                            { if (document.fullscreenElement) document.exitFullscreen(); }
  });

  // Fullscreen
  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(() => {});
    } else {
      document.exitFullscreen();
    }
  }
  fsBtn.onclick = toggleFullscreen;
  document.addEventListener('fullscreenchange', () => {
    fsBtn.title = document.fullscreenElement ? 'Exit fullscreen (F)' : 'Fullscreen (F)';
    fsBtn.textContent = document.fullscreenElement ? '✕' : '⛶';
    if (document.fullscreenElement) updateScale();
  });

  // Responsive scale
  window.addEventListener('resize', updateScale);

  // Init
  updateScale();
  goTo(0);
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_template_inner(html: str) -> str:
    """Pull out the content inside <template ...>…</template>."""
    match = re.search(r"<template[^>]*>(.*?)</template>", html, re.DOTALL | re.IGNORECASE)
    content = match.group(1).strip() if match else html.strip()

    # Remove individual GSAP CDN <script> tags — we load GSAP once in <head>
    content = re.sub(
        r'<script\s+src=["\']https://cdn\.jsdelivr\.net/npm/gsap[^"\']*["\'][^>]*>\s*</script>',
        "",
        content,
        flags=re.IGNORECASE | re.DOTALL,
    )
    return content


def _js_str_list(items: list[str]) -> str:
    escaped = [item.replace("\\", "\\\\").replace('"', '\\"') for item in items]
    return "[" + ", ".join(f'"{e}"' for e in escaped) + "]"


# ---------------------------------------------------------------------------
# HTML assembler
# ---------------------------------------------------------------------------

def _build_html(slides_html: str, beat_ids: list[str], beat_titles: list[str]) -> str:
    js = _JS.replace("__BEAT_IDS__", _js_str_list(beat_ids))
    js = js.replace("__BEAT_TITLES__", _js_str_list(beat_titles))

    return (
        '<!DOCTYPE html>\n'
        '<html lang="en">\n'
        '<head>\n'
        '  <meta charset="UTF-8" />\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        '  <title>Presentation</title>\n'
        '  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>\n'
        '  <style>\n'
        + _CSS +
        '  </style>\n'
        '</head>\n'
        '<body>\n'
        '<div id="wrapper">\n'
        '  <div id="stage-container">\n'
        '    <div id="stage">\n'
        + slides_html +
        '    </div>\n'
        '  </div>\n'
        '  <div id="nav">\n'
        '    <div id="progress-bar"></div>\n'
        '    <button id="prev-btn" class="nav-btn" disabled>&#8592; Prev</button>\n'
        '    <div id="dots"></div>\n'
        '    <span id="slide-title"></span>\n'
        '    <span id="counter">1 / 1</span>\n'
        '    <button id="fs-btn" title="Fullscreen (F)">&#x26F6;</button>\n'
        '    <button id="next-btn" class="nav-btn">Next &#8594;</button>\n'
        '  </div>\n'
        '</div>\n'
        '<script>\n'
        + js +
        '</script>\n'
        '</body>\n'
        '</html>\n'
    )


# ---------------------------------------------------------------------------
# Node function
# ---------------------------------------------------------------------------

def presentation_node(state: ProjectState) -> dict:
    """Read each beat's composition, inline it, and generate presentation.html."""
    beats: list[dict] = state["beats"]
    compositions_built: list[str] = state["compositions_built"]
    project_dir: str = state["project_dir"]

    slides_html = ""
    beat_ids: list[str] = []
    beat_titles: list[str] = []

    for i, (beat, comp_file) in enumerate(zip(beats, compositions_built)):
        raw = read_file(project_dir, comp_file)
        inner = _extract_template_inner(raw)
        active_cls = " active" if i == 0 else ""
        slides_html += (
            f'      <div class="slide{active_cls}" '
            f'data-beat="{beat["id"]}" data-index="{i}">\n'
            f'{inner}\n'
            f'      </div>\n'
        )
        beat_ids.append(beat["id"])
        beat_titles.append(beat["title"])

    html = _build_html(slides_html, beat_ids, beat_titles)
    write_file(project_dir, "presentation.html", html)

    presentation_path = str(Path(project_dir) / "presentation.html")
    print(f"\n[presentation] Written presentation.html ({len(beats)} slides)")

    return {"presentation_output": presentation_path, "phase": "presentation_ready"}
