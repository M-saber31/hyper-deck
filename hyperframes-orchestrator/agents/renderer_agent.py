from pathlib import Path

from graph.state import ProjectState
from tools.hyperframes_tools import run_render


def renderer_node(state: ProjectState) -> dict:
    """Run hyperframes render to produce the final MP4."""
    project_dir = state["project_dir"]
    output_path = str(Path(project_dir) / "renders" / "presentation.mp4")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    print(f"\n[renderer] Rendering → {output_path}")
    print("[renderer] This may take several minutes…")

    result = run_render(project_dir, output_path)

    if result["success"]:
        print(f"[renderer] Done → {output_path}")
        return {"render_output": output_path, "phase": "render_done"}

    print(f"[renderer] FAILED:\n{result['stderr']}")
    return {
        "render_output": "",
        "phase": "render_failed",
        "lint_errors": [result["stderr"]],
    }
