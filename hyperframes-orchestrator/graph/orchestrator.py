from langgraph.graph import END, START, StateGraph

from agents.asset_agent import asset_node
from agents.composition_agent import composition_node
from agents.design_agent import design_node
from agents.plan_agent import plan_node
from agents.presentation_agent import presentation_node
from agents.renderer_agent import renderer_node
from agents.research_agent import research_node
from agents.script_agent import script_node
from agents.validator_agent import validator_node
from graph.state import ProjectState

MAX_RETRIES = 3


def _route_after_validation(state: ProjectState) -> str:
    if state.get("validation_passed") or (state.get("retry_count") or 0) >= MAX_RETRIES:
        return "presentation"
    return "composition"


def _route_after_presentation(state: ProjectState) -> str:
    if state.get("skip_render"):
        return END
    return "renderer"


def build_graph(human_checkpoints: bool = False) -> StateGraph:
    """
    Full pipeline:

      plan
        ├─ research  ─┐
        └─ design    ─┤  (parallel)
                      ▼
                    script
                      ▼
                    asset          ← Pexels image fetch (new)
                      ▼
                 composition  ◄──┐
                      ▼         │ (retry loop, max 3)
                  validator ────┘
                      ▼
                 presentation      ← slideshow HTML
                      ▼
                  renderer         ← MP4 (skipped if --no-render)
                      ▼
                     END
    """
    builder = StateGraph(ProjectState)

    builder.add_node("plan", plan_node)
    builder.add_node("research", research_node)
    builder.add_node("design", design_node)
    builder.add_node("script", script_node)
    builder.add_node("asset", asset_node)
    builder.add_node("composition", composition_node)
    builder.add_node("validator", validator_node)
    builder.add_node("presentation", presentation_node)
    builder.add_node("renderer", renderer_node)

    builder.add_edge(START, "plan")
    builder.add_edge("plan", "research")
    builder.add_edge("plan", "design")
    builder.add_edge("research", "script")
    builder.add_edge("design", "script")
    builder.add_edge("script", "asset")
    builder.add_edge("asset", "composition")
    builder.add_edge("composition", "validator")
    builder.add_conditional_edges(
        "validator",
        _route_after_validation,
        {"presentation": "presentation", "composition": "composition"},
    )
    builder.add_conditional_edges(
        "presentation",
        _route_after_presentation,
        {"renderer": "renderer", END: END},
    )
    builder.add_edge("renderer", END)

    interrupts = ["composition", "renderer"] if human_checkpoints else []
    return builder.compile(interrupt_before=interrupts)
