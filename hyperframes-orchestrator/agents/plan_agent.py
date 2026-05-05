import json
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel

from agents.prompts import PLAN_SYSTEM_PROMPT
from config import get_llm
from graph.state import ProjectState
from tools.hyperframes_tools import create_project, slugify


class ProjectPlan(BaseModel):
    num_beats: int
    topic: str
    duration_seconds: float
    style_keywords: list[str]
    project_name: str


def plan_node(state: ProjectState) -> dict:
    """Parse the user prompt into a structured plan and scaffold the project directory."""
    llm = get_llm(temperature=0.2).with_structured_output(ProjectPlan)

    plan: ProjectPlan = llm.invoke(
        [
            SystemMessage(content=PLAN_SYSTEM_PROMPT),
            HumanMessage(content=state["prompt"]),
        ]
    )

    project_name = slugify(plan.project_name)
    project_dir = str(Path("presentations") / project_name)
    create_project(project_dir, plan.project_name)

    print(f"\n[plan] Project: {plan.project_name}")
    print(f"[plan] Beats: {plan.num_beats} | Duration: {plan.duration_seconds}s")
    print(f"[plan] Style: {', '.join(plan.style_keywords)}")
    print(f"[plan] Directory: {project_dir}\n")

    return {
        "project_dir": project_dir,
        "num_beats": plan.num_beats,
        "phase": "planned",
    }
