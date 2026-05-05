from langchain_core.messages import HumanMessage, SystemMessage

from agents.prompts import DESIGN_SYSTEM_PROMPT
from config import get_llm
from graph.state import ProjectState
from tools.hyperframes_tools import write_file


def design_node(state: ProjectState) -> dict:
    """Define the visual design language and produce DESIGN.md."""
    llm = get_llm(temperature=0.4)

    response = llm.invoke(
        [
            SystemMessage(content=DESIGN_SYSTEM_PROMPT),
            HumanMessage(
                content=f"Design the visual style for this presentation:\n\n{state['prompt']}"
            ),
        ]
    )

    content = response.content
    write_file(state["project_dir"], "DESIGN.md", content)

    print(f"[design] Written DESIGN.md ({len(content)} chars)")

    return {"design_spec": content}
