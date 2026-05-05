"""Verify that all project modules can be imported without errors."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

modules = [
    "config",
    "graph.state",
    "tools.hyperframes_tools",
    "agents.prompts",
    "agents.plan_agent",
    "agents.research_agent",
    "agents.design_agent",
    "agents.script_agent",
    "agents.composition_agent",
    "agents.validator_agent",
    "agents.renderer_agent",
    "agents.presentation_agent",
    "graph.orchestrator",
]

errors = []
for mod in modules:
    try:
        __import__(mod)
        print(f"  OK  {mod}")
    except Exception as e:
        print(f"  ERR {mod}: {e}")
        errors.append((mod, e))

if errors:
    print(f"\n{len(errors)} import error(s) found.")
    sys.exit(1)
else:
    print("\nAll imports OK.")
