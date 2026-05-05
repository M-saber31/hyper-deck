import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

from graph.state import ProjectState

load_dotenv()

PEXELS_SEARCH_URL = "https://api.pexels.com/v1/search"


# ---------------------------------------------------------------------------
# Pexels helpers
# ---------------------------------------------------------------------------

def _build_query(beat: dict) -> str:
    """Build a focused search query from beat metadata."""
    title = beat.get("title", "")
    narration = beat.get("narration", "")

    # Strip punctuation and take first 6 words of narration
    narration_words = re.sub(r"[^\w\s]", " ", narration).split()[:6]
    query = f"{title} {' '.join(narration_words)}".strip()

    # Collapse whitespace and cap length
    query = re.sub(r"\s+", " ", query)[:80]
    return query


def _search_pexels(query: str, api_key: str) -> dict | None:
    """Return the best landscape photo from Pexels for query, or None."""
    try:
        resp = requests.get(
            PEXELS_SEARCH_URL,
            headers={"Authorization": api_key},
            params={"query": query, "per_page": 3, "orientation": "landscape", "size": "large"},
            timeout=10,
        )
        resp.raise_for_status()
        photos = resp.json().get("photos", [])
        return photos[0] if photos else None
    except Exception as e:
        print(f"    Pexels error: {e}")
        return None


def _download(url: str, dest: Path) -> bool:
    """Download a file from url to dest. Returns True on success."""
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(url, timeout=30, stream=True) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(chunk_size=16384):
                    f.write(chunk)
        return True
    except Exception as e:
        print(f"    Download error: {e}")
        return False


# ---------------------------------------------------------------------------
# Node function
# ---------------------------------------------------------------------------

def asset_node(state: ProjectState) -> dict:
    """
    For each beat, search Pexels and download a relevant image to assets/.
    Returns beat_assets: {beat_id: "../assets/beat-id-image.jpg"}
    (paths relative to compositions/ so <img src="..."> works in beat files)
    """
    beats: list[dict] = state["beats"]
    project_dir: str = state["project_dir"]
    api_key: str = os.environ.get("PEXELS_API_KEY", "")

    if not api_key:
        print("\n[asset] PEXELS_API_KEY not set — skipping image fetch")
        return {"beat_assets": {}, "phase": "assets_skipped"}

    print(f"\n[asset] Fetching images for {len(beats)} beats…")

    beat_assets: dict[str, str] = {}

    for beat in beats:
        beat_id = beat["id"]
        query = _build_query(beat)
        print(f"  [{beat_id}] searching: \"{query[:60]}\"")

        photo = _search_pexels(query, api_key)
        if not photo:
            print(f"  [{beat_id}] no result — slide will use generated graphics only")
            continue

        # Prefer large2x (1880px wide), fall back to large (940px)
        src = photo["src"]
        url = src.get("large2x") or src.get("large") or src["original"]

        dest = Path(project_dir) / "assets" / f"{beat_id}-image.jpg"
        if _download(url, dest):
            # Path relative to compositions/ subfolder
            beat_assets[beat_id] = f"../assets/{beat_id}-image.jpg"
            photographer = photo.get("photographer", "unknown")
            print(f"  [{beat_id}] ✓  saved ({photographer} / Pexels)")
        else:
            print(f"  [{beat_id}] ✗  download failed")

    print(f"[asset] {len(beat_assets)}/{len(beats)} images downloaded\n")
    return {"beat_assets": beat_assets, "phase": "assets_ready"}
