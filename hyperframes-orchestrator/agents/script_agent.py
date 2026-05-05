import json

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, field_validator

from agents.prompts import SCRIPT_BEATS_PROMPT, SCRIPT_NARRATIVE_PROMPT
from config import get_llm
from graph.state import ProjectState
from tools.hyperframes_tools import write_file


class Beat(BaseModel):
    id: str
    title: str
    start: float
    duration: float
    narration: str
    visual_description: str
    design_notes: str


class BeatList(BaseModel):
    total_duration: float
    beats: list[Beat]

    @field_validator("beats", mode="before")
    @classmethod
    def coerce_from_string(cls, v):
        """Handle the rare case where the LLM returns beats as a JSON string."""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                # Try to salvage by stripping trailing garbage after the last }
                import re
                cleaned = re.sub(r"\}\s*\].*$", "}]", v, flags=re.DOTALL)
                return json.loads(cleaned)
        return v


def script_node(state: ProjectState) -> dict:
    """
    Two-call approach to avoid JSON corruption on large beat counts:
      Call 1 — plain text narrative (SCRIPT.md)  — no structured output risk
      Call 2 — structured beats list only         — small, focused, reliable
    """
    llm = get_llm(temperature=0.3, max_tokens=4096)

    context = f"""Original prompt: {state['prompt']}
Requested beats: {state['num_beats']}

Research:
{state['research_content']}

Design spec:
{state['design_spec']}"""

    # ---- Call 1: plain text narration script --------------------------------
    narrative_resp = llm.invoke(
        [
            SystemMessage(content=SCRIPT_NARRATIVE_PROMPT),
            HumanMessage(content=context),
        ]
    )
    script_md: str = narrative_resp.content.strip()
    write_file(state["project_dir"], "SCRIPT.md", script_md)
    print(f"[script] Written SCRIPT.md ({len(script_md)} chars)")

    # ---- Call 2: structured beats only --------------------------------------
    beats_llm = get_llm(temperature=0.2, max_tokens=8000).with_structured_output(BeatList)

    beat_result: BeatList = beats_llm.invoke(
        [
            SystemMessage(content=SCRIPT_BEATS_PROMPT),
            HumanMessage(
                content=f"{context}\n\nNarration script already written:\n{script_md}"
            ),
        ]
    )

    # Build a simple storyboard markdown from the structured beats
    storyboard_lines = ["# STORYBOARD\n"]
    for b in beat_result.beats:
        storyboard_lines.append(f"## {b.id} — {b.title} ({b.duration}s @ {b.start}s)")
        storyboard_lines.append(f"**Visual:** {b.visual_description}")
        storyboard_lines.append(f"**Design:** {b.design_notes}\n")
    storyboard_md = "\n".join(storyboard_lines)
    write_file(state["project_dir"], "STORYBOARD.md", storyboard_md)

    beats_dicts = [b.model_dump() for b in beat_result.beats]

    print(f"[script] Written STORYBOARD.md — {len(beats_dicts)} beats | {beat_result.total_duration:.1f}s total")
    for b in beats_dicts:
        print(f"  {b['id']} — {b['title']} ({b['duration']}s @ {b['start']}s)")

    return {
        "script": script_md,
        "storyboard": storyboard_md,
        "beats": beats_dicts,
        "phase": "script_done",
    }
