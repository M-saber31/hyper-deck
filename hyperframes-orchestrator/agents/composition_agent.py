import json
import re

from langchain_core.messages import HumanMessage, SystemMessage

from agents.prompts import COMPOSITION_SYSTEM_PROMPT
from config import get_llm
from graph.state import ProjectState
from tools.hyperframes_tools import generate_index_html, slugify, write_file

MAX_COMPOSITION_TOKENS = 8192


def _compose_beat(
    llm,
    beat: dict,
    design_spec: str,
    image_path: str = "",
    lint_context: str = "",
) -> str:
    """Call the LLM to generate a single beat's HTML composition."""
    image_section = ""
    if image_path:
        image_section = f"""
## Image available for this beat

A real photograph has been downloaded for you to use:
  <img src="{image_path}" ... />

Use it as one of:
  A) Full-width background with dark overlay (title/hero beats):
       position:absolute; top:0; left:0; width:1920px; height:1080px;
       object-fit:cover; opacity:0.25; z-index:0;
       Add a dark gradient overlay div above it so text stays readable.

  B) Right-side photo panel (content beats):
       position:absolute; right:0; top:0; width:760px; height:1080px;
       object-fit:cover;
       Put text/stats on the left 1100px.

  C) Framed accent image (data/stat beats):
       Smaller, positioned, with border-radius and a subtle box-shadow.

Always place text elements at a higher z-index than the image.
Animate the image with fromTo opacity (0 → 1) in the GSAP timeline.
"""

    fix_section = ""
    if lint_context:
        fix_section = f"\n\nPREVIOUS LINT ERRORS TO FIX:\n{lint_context}"

    response = llm.invoke(
        [
            SystemMessage(content=COMPOSITION_SYSTEM_PROMPT),
            HumanMessage(
                content=f"""Design spec:
{design_spec}

Beat to compose:
{json.dumps(beat, indent=2)}
{image_section}{fix_section}
Output ONLY the <template> HTML. No explanations."""
            ),
        ]
    )
    return response.content.strip()


def composition_node(state: ProjectState) -> dict:
    """Generate one HTML composition file per beat, then write index.html."""
    llm = get_llm(temperature=0.5, max_tokens=MAX_COMPOSITION_TOKENS)

    beats: list[dict] = state["beats"]
    project_dir: str = state["project_dir"]
    design_spec: str = state["design_spec"]
    beat_assets: dict = state.get("beat_assets") or {}
    lint_errors: list[str] = state.get("lint_errors") or []
    retry_count: int = state.get("retry_count") or 0

    lint_context = "\n".join(lint_errors) if lint_errors else ""

    print(f"\n[composition] Building {len(beats)} beats (retry={retry_count})")

    compositions_built = []
    for beat in beats:
        filename = f"compositions/{beat['id']}-{slugify(beat['title'])}.html"
        image_path = beat_assets.get(beat["id"], "")
        html = _compose_beat(llm, beat, design_spec, image_path, lint_context)
        write_file(project_dir, filename, html)
        compositions_built.append(filename)
        img_tag = f" [image: {image_path}]" if image_path else ""
        print(f"  ✓ {filename}{img_tag}")

    # Extract background color from design spec
    bg_color = "#1a1a2e"
    for line in design_spec.splitlines():
        if "primary background" in line.lower() or "background:" in line.lower():
            match = re.search(r"#[0-9a-fA-F]{3,6}", line)
            if match:
                bg_color = match.group(0)
                break

    index_html = generate_index_html(beats, compositions_built, bg_color)
    write_file(project_dir, "index.html", index_html)
    print(f"  ✓ index.html (bg={bg_color})")

    return {
        "compositions_built": compositions_built,
        "validation_passed": False,
        "phase": "composition_done",
    }
