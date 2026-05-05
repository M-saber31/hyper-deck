from langchain_core.messages import HumanMessage, SystemMessage

from agents.prompts import RESEARCH_SYSTEM_PROMPT
from config import get_llm
from graph.state import ProjectState
from tools.hyperframes_tools import write_file


def research_node(state: ProjectState) -> dict:
    """Gather content and produce RESEARCH.md."""
    llm = get_llm(temperature=0.5)

    response = llm.invoke(
        [
            SystemMessage(content=RESEARCH_SYSTEM_PROMPT),
            HumanMessage(
                content=f"Create a research brief for this presentation:\n\n{state['prompt']}"
            ),
        ]
    )

    content = response.content
    write_file(state["project_dir"], "RESEARCH.md", content)

    print(f"[research] Written RESEARCH.md ({len(content)} chars)")

    return {"research_content": content}
