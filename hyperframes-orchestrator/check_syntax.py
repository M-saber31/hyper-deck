import ast
import sys
from pathlib import Path

base = Path(__file__).parent
files = [
    "config.py",
    "graph/state.py",
    "tools/hyperframes_tools.py",
    "agents/prompts.py",
    "agents/plan_agent.py",
    "agents/research_agent.py",
    "agents/design_agent.py",
    "agents/script_agent.py",
    "agents/composition_agent.py",
    "agents/validator_agent.py",
    "agents/renderer_agent.py",
    "graph/orchestrator.py",
    "main.py",
]

errors = []
for f in files:
    path = base / f
    try:
        src = path.read_text(encoding="utf-8")
        ast.parse(src, filename=str(path))
        print(f"  OK  {f}")
    except SyntaxError as e:
        print(f"  ERR {f}: {e}")
        errors.append(f)

if errors:
    print(f"\n{len(errors)} syntax error(s) found.")
    sys.exit(1)
else:
    print("\nAll files OK.")
