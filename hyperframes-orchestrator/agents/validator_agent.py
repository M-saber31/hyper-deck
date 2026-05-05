import json
import re
import subprocess
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage

from agents.prompts import VALIDATOR_SYSTEM_PROMPT
from config import get_llm
from graph.state import ProjectState
from tools.hyperframes_tools import run_lint, run_validate


# ---------------------------------------------------------------------------
# Fast Python-based lint (no subprocess, no Node.js)
# ---------------------------------------------------------------------------

def _python_lint(project_dir: str, compositions: list[str]) -> tuple[bool, list[str]]:
    """
    Lightweight Python checks for the most critical hyperframes rules.
    Used in --no-render mode to avoid the slow npx CLI call.
    """
    errors = []

    for comp_file in compositions:
        path = Path(project_dir) / comp_file
        if not path.exists():
            errors.append(f"Missing file: {comp_file}")
            continue

        html = path.read_text(encoding="utf-8")
        name = comp_file

        if "window.__timelines" not in html:
            errors.append(f"{name}: missing window.__timelines registration")

        if not re.search(r'gsap\.timeline\(\s*\{\s*paused\s*:\s*true', html):
            errors.append(f"{name}: GSAP timeline must be {{ paused: true }}")

        if re.search(r'repeat\s*:\s*-1', html):
            errors.append(f"{name}: repeat:-1 found — infinite loops break the renderer")

        if "setTimeout" in html or "setInterval" in html:
            errors.append(f"{name}: setTimeout/setInterval found — use GSAP timeline positions instead")

        if "Math.random()" in html or "Date.now()" in html:
            errors.append(f"{name}: non-deterministic code (Math.random/Date.now) found")

        if "data-composition-id" not in html:
            errors.append(f"{name}: missing data-composition-id attribute")

    passed = len(errors) == 0
    return passed, errors


# ---------------------------------------------------------------------------
# CLI lint with a hard process-tree kill (fixes Windows shell=True hang)
# ---------------------------------------------------------------------------

def _run_lint_safe(project_dir: str, timeout: int = 30) -> dict:
    """
    Run `npx hyperframes lint --json` with a guaranteed kill on timeout.
    Uses Popen + taskkill to avoid the shell=True zombie hang on Windows.
    """
    cmd = "npx hyperframes@0.4.43 lint --json"
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=project_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            shell=True,
        )
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
            return {"success": proc.returncode == 0, "stdout": stdout, "stderr": stderr}
        except subprocess.TimeoutExpired:
            # Kill the entire process tree on Windows
            subprocess.call(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            proc.kill()
            try:
                proc.communicate(timeout=5)
            except Exception:
                pass
            return {"success": False, "stdout": "", "stderr": f"lint timed out after {timeout}s"}
    except Exception as e:
        return {"success": False, "stdout": "", "stderr": str(e)}


# ---------------------------------------------------------------------------
# Validator node
# ---------------------------------------------------------------------------

def validator_node(state: ProjectState) -> dict:
    project_dir = state["project_dir"]
    retry_count = state.get("retry_count") or 0
    skip_render = state.get("skip_render", False)
    compositions = state.get("compositions_built") or []

    if skip_render:
        # Fast path: pure Python checks, no subprocess, instant
        print(f"\n[validator] Python lint on {len(compositions)} composition(s)…")
        passed, errors = _python_lint(project_dir, compositions)

        if passed:
            print("[validator] PASSED")
        else:
            print(f"[validator] FAILED — {len(errors)} issue(s)")
            for e in errors:
                print(f"  • {e}")

        return {
            "validation_passed": passed,
            "lint_errors": errors,
            "retry_count": retry_count + (0 if passed else 1),
            "phase": "validation_passed" if passed else "validation_failed",
        }

    # Full path (render mode): use CLI lint with a 30s hard timeout, then validate
    print(f"\n[validator] CLI lint + validate on {project_dir}")

    lint_result = _run_lint_safe(project_dir, timeout=30)

    raw_output = ""
    if lint_result["stdout"]:
        raw_output += f"LINT STDOUT:\n{lint_result['stdout']}\n"
    if lint_result["stderr"] and "timed out" not in lint_result["stderr"]:
        raw_output += f"LINT STDERR:\n{lint_result['stderr']}\n"

    cli_passed = lint_result["success"]

    validate_result = run_validate(project_dir)
    if validate_result["stdout"]:
        raw_output += f"VALIDATE STDOUT:\n{validate_result['stdout']}\n"
    if validate_result["stderr"]:
        raw_output += f"VALIDATE STDERR:\n{validate_result['stderr']}\n"
    cli_passed = cli_passed and validate_result["success"]

    if cli_passed and not raw_output.strip():
        print("[validator] PASSED (clean output)")
        return {
            "validation_passed": True,
            "lint_errors": [],
            "retry_count": retry_count,
            "phase": "validation_passed",
        }

    # LLM interprets the output
    llm = get_llm(temperature=0.1)
    try:
        response = llm.invoke(
            [
                SystemMessage(content=VALIDATOR_SYSTEM_PROMPT),
                HumanMessage(
                    content=f"CLI lint/validate output:\n\n{raw_output or '(no output — CLI exited non-zero)'}"
                ),
            ]
        )
        analysis = json.loads(response.content)
        passed = analysis.get("passed", cli_passed)
        errors = analysis.get("errors", [])
        fix_instructions = analysis.get("fix_instructions", "")
    except Exception:
        passed = cli_passed
        errors = [raw_output] if raw_output else []
        fix_instructions = raw_output

    if passed:
        print("[validator] PASSED")
    else:
        print(f"[validator] FAILED — {len(errors)} error(s)")
        for e in errors:
            print(f"  • {e}")

    error_messages = errors + ([fix_instructions] if fix_instructions and not passed else [])

    return {
        "validation_passed": passed,
        "lint_errors": error_messages,
        "retry_count": retry_count + (0 if passed else 1),
        "phase": "validation_passed" if passed else "validation_failed",
    }
