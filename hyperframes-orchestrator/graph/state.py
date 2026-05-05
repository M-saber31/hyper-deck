from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class ProjectState(TypedDict):
    # Conversation history (LangGraph-managed reducer)
    messages: Annotated[list, add_messages]

    # Input
    prompt: str

    # Resolved by plan_agent
    project_dir: str
    num_beats: int

    # Phase 1 outputs (parallel)
    research_content: str   # written by research_agent → RESEARCH.md
    design_spec: str        # written by design_agent   → DESIGN.md

    # Phase 2 output
    script: str             # SCRIPT.md content
    storyboard: str         # STORYBOARD.md content
    beats: list[dict]       # [{id, title, start, duration, narration, visual_description, design_notes}]

    # Phase 2b output — asset agent
    beat_assets: dict   # {beat_id: "../assets/beat-id-image.jpg"} (relative to compositions/)

    # Phase 3 output
    compositions_built: list[str]   # relative filenames, e.g. ["compositions/beat-01-intro.html"]

    # Phase 4 output
    lint_errors: list[str]
    validation_passed: bool
    retry_count: int

    # Phase 5 output (presentation.html)
    presentation_output: str

    # Phase 6 output (MP4 render)
    render_output: str

    # Housekeeping
    phase: str
    skip_render: bool   # if True, stop after presentation.html (no MP4)
