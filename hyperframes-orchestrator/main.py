"""
Hyperframes Multi-Agent Orchestrator
=====================================
Usage:
  python main.py "Create a 5-slide presentation about AI in football"
  python main.py "Investor deck on Q2 metrics" --beats 6 --review

Options:
  --beats N      Override number of beats (default: auto from LLM)
  --review       Pause before composition and before render for human approval
  --no-render    Stop after presentation.html (skip the MP4 render step)
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from graph.orchestrator import build_graph
from graph.state import ProjectState


def main():
    parser = argparse.ArgumentParser(description="Hyperframes multi-agent presentation builder")
    parser.add_argument("prompt", nargs="?", help="Presentation description")
    parser.add_argument("--beats", type=int, default=None)
    parser.add_argument("--review", action="store_true", help="Pause for human review at key stages")
    parser.add_argument("--no-render", action="store_true", help="Skip MP4 render, stop after presentation.html")
    args = parser.parse_args()

    prompt = args.prompt
    if not prompt:
        print("Hyperframes Multi-Agent Orchestrator")
        print("=" * 40)
        prompt = input("Describe your presentation: ").strip()
        if not prompt:
            print("No prompt provided. Exiting.")
            sys.exit(1)

    print(f"\nPrompt  : {prompt}")
    print(f"Beats   : {args.beats or 'auto'}")
    print(f"Render  : {'no (presentation.html only)' if args.no_render else 'yes'}")
    print()

    graph = build_graph(human_checkpoints=args.review)

    initial_state: ProjectState = {
        "messages": [],
        "prompt": prompt,
        "project_dir": "",
        "num_beats": args.beats or 5,
        "research_content": "",
        "design_spec": "",
        "script": "",
        "storyboard": "",
        "beats": [],
        "beat_assets": {},
        "compositions_built": [],
        "lint_errors": [],
        "validation_passed": False,
        "retry_count": 0,
        "presentation_output": "",
        "render_output": "",
        "phase": "init",
        "skip_render": args.no_render,
    }

    if args.review:
        thread = {"configurable": {"thread_id": "hf-session-1"}}
        _run_with_review(graph, initial_state, thread)
    else:
        final = graph.invoke(initial_state)
        _print_summary(final)


def _run_with_review(graph, initial_state, thread):
    for _ in graph.stream(initial_state, thread, stream_mode="values"):
        pass  # run until first interrupt

    state = graph.get_state(thread).values
    print("\n" + "=" * 60)
    print("STORYBOARD REVIEW — approve to continue")
    print("=" * 60)
    for b in state.get("beats", []):
        print(f"  {b['id']} ({b['duration']}s) — {b['title']}")
        print(f"    {b['visual_description'][:90]}…")
    ans = input("\nProceed with composition? [Y/n]: ").strip().lower()
    if ans == "n":
        print("Aborted.")
        sys.exit(0)

    for _ in graph.stream(None, thread, stream_mode="values"):
        pass  # run until second interrupt (before renderer)

    state = graph.get_state(thread).values
    if not state.get("skip_render"):
        print("\n" + "=" * 60)
        print("COMPOSITION REVIEW — approve to render")
        print("=" * 60)
        for f in state.get("compositions_built", []):
            print(f"  {f}")
        print(f"\nPresentation UI : {state.get('presentation_output')}")
        print(f"Lint passed     : {state.get('validation_passed')}")
        ans = input("\nProceed with render? [Y/n]: ").strip().lower()
        if ans == "n":
            print("\nStopped after presentation.html.")
            _print_summary(state)
            sys.exit(0)

        for _ in graph.stream(None, thread, stream_mode="values"):
            pass

    _print_summary(graph.get_state(thread).values)


def _print_summary(state: dict):
    project_dir = state.get("project_dir", "")
    print("\n" + "=" * 60)
    print("COMPLETE")
    print("=" * 60)
    print(f"Project dir     : {project_dir}")
    print(f"Beats           : {len(state.get('compositions_built', []))} slides")
    print(f"Validation      : {'PASSED' if state.get('validation_passed') else 'issues (check lint)'}")
    print()

    if state.get("presentation_output"):
        print("To open the slideshow:")
        print(f"  cd {project_dir}")
        print(f"  npm run dev")
        print(f"  # then open  http://localhost:3002/presentation.html")

    if state.get("render_output"):
        print(f"\nMP4 render      : {state['render_output']}")
    print()


if __name__ == "__main__":
    main()
