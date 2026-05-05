import json
import re
import subprocess
import uuid
from pathlib import Path
from typing import Dict, List


# ---------------------------------------------------------------------------
# Internal CLI runner
# ---------------------------------------------------------------------------

def _run_cli(args: list[str], cwd: Path, timeout: int = 180) -> Dict:
    """Run `npx hyperframes@0.4.43 <args>` and return a result dict."""
    cmd = " ".join(["npx", "hyperframes@0.4.43"] + [f'"{a}"' if " " in str(a) else str(a) for a in args])
    try:
        result = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=True,
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "stdout": "", "stderr": "Command timed out"}
    except Exception as e:
        return {"success": False, "stdout": "", "stderr": str(e)}


# ---------------------------------------------------------------------------
# CLI wrappers
# ---------------------------------------------------------------------------

def run_lint(project_dir: str) -> Dict:
    """Run hyperframes lint --json. Returns {success, stdout, stderr}."""
    return _run_cli(["lint", "--json"], Path(project_dir))


def run_validate(project_dir: str) -> Dict:
    """Run hyperframes validate."""
    return _run_cli(["validate"], Path(project_dir))


def run_render(project_dir: str, output_path: str) -> Dict:
    """Run hyperframes render --output <path>. Timeout 10 min."""
    return _run_cli(["render", "--output", output_path], Path(project_dir), timeout=600)


def run_snapshot(project_dir: str) -> Dict:
    """Take frame snapshots of all compositions."""
    return _run_cli(["snapshot"], Path(project_dir))


def run_tts(project_dir: str, script_text: str) -> Dict:
    """Write narration text and run hyperframes tts."""
    script_path = Path(project_dir) / "assets" / "narration.txt"
    script_path.parent.mkdir(parents=True, exist_ok=True)
    script_path.write_text(script_text, encoding="utf-8")
    return _run_cli(["tts", "--input", str(script_path)], Path(project_dir))


def run_hyperframes(command: str, cwd: str = None) -> Dict:
    """Legacy helper: run any hyperframes CLI command given as a string."""
    cwd_path = Path(cwd) if cwd else Path("../my-preso").resolve()
    return _run_cli(command.split(), cwd_path)


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

def read_file(project_dir: str, filename: str) -> str:
    path = Path(project_dir) / filename
    if not path.exists():
        return f"File not found: {filename}"
    return path.read_text(encoding="utf-8")


def write_file(project_dir: str, filename: str, content: str) -> None:
    path = Path(project_dir) / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def list_files(project_dir: str) -> List[str]:
    root = Path(project_dir)
    return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())


# ---------------------------------------------------------------------------
# Project scaffolding
# ---------------------------------------------------------------------------

def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    return text[:50].strip("-")


def create_project(project_dir: str, project_name: str) -> None:
    """Scaffold a minimal hyperframes project directory."""
    root = Path(project_dir)
    (root / "compositions").mkdir(parents=True, exist_ok=True)
    (root / "assets").mkdir(parents=True, exist_ok=True)
    (root / "renders").mkdir(parents=True, exist_ok=True)

    (root / "package.json").write_text(
        json.dumps(
            {
                "name": slugify(project_name),
                "scripts": {
                    "dev": "npx hyperframes@0.4.43 preview",
                    "check": "npx hyperframes@0.4.43 lint && npx hyperframes@0.4.43 validate",
                    "render": "npx hyperframes@0.4.43 render",
                    "publish": "npx hyperframes@0.4.43 publish",
                },
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    (root / "hyperframes.json").write_text(
        json.dumps(
            {
                "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
                "paths": {
                    "blocks": "compositions",
                    "components": "compositions/components",
                    "assets": "assets",
                },
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    (root / "meta.json").write_text(
        json.dumps({"id": str(uuid.uuid4()), "name": project_name}, indent=2),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# index.html generator
# ---------------------------------------------------------------------------

def generate_index_html(
    beats: list[dict],
    compositions_built: list[str],
    background_color: str = "#1a1a2e",
) -> str:
    """Generate the root index.html that references all beat compositions."""
    total_duration = sum(float(b.get("duration", 5)) for b in beats)

    layers = ""
    for i, (beat, filename) in enumerate(zip(beats, compositions_built)):
        # Normalize to forward slashes for HTML src attributes
        src = filename.replace("\\", "/")
        layers += f"""
      <div
        id="{beat['id']}-layer"
        class="comp-layer"
        data-composition-id="{beat['id']}"
        data-composition-src="{src}"
        data-start="{beat['start']}"
        data-duration="{beat['duration']}"
        data-track-index="{i + 1}"
      ></div>"""

    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Presentation</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      body, html {{
        margin: 0;
        padding: 0;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background-color: {background_color};
      }}
      .comp-layer {{
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
      }}
    </style>
  </head>
  <body>
    <div
      id="main-composition"
      data-composition-id="main-video"
      data-width="1920"
      data-height="1080"
      data-start="0"
      data-duration="{total_duration}"
    >
{layers}
      <script>
        const tl = gsap.timeline({{ paused: true }});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["main-video"] = tl;
      </script>
    </div>
  </body>
</html>
"""
