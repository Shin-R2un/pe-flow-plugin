"""
pe-flow-plugin — Flow Launcher integration for the `pe` snippet launcher.

Communicates with Flow Launcher via single-shot JSON-RPC over argv:

    python main.py '{"method":"query","parameters":["search-text"]}'

Returns a JSON object on stdout, e.g.

    {"result": [{"Title": "...", "SubTitle": "...", "JsonRPCAction": {...}}]}

Two methods are supported:

- `query <text>` — search snippets, surface results
- `copy <key>`  — when a result is selected, copy the snippet to clipboard

The plugin is intentionally a thin adapter; all snippet logic, search,
and clipboard handling live in pe itself
(https://github.com/Shin-R2un/pe). The plugin only translates between
Flow Launcher's JSON-RPC and pe's CLI surface.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from typing import List, Dict, Any

ICON = "Images\\icon.png"

# CREATE_NO_WINDOW prevents a brief console flash on Windows when we
# subprocess pe.exe. No-op outside Windows.
_CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def pe_bin() -> str:
    """Resolve the pe binary on PATH. Prefer pe.exe on Windows."""
    return shutil.which("pe.exe") or shutil.which("pe") or "pe"


def run_pe(args: List[str]) -> tuple[str, str, int]:
    """Run pe with the given args and capture output."""
    try:
        result = subprocess.run(
            [pe_bin(), *args],
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=_CREATE_NO_WINDOW,
        )
        return result.stdout, result.stderr, result.returncode
    except FileNotFoundError:
        return "", f"pe not on PATH (looked for: {pe_bin()})", 127
    except subprocess.TimeoutExpired:
        return "", "pe timed out", 124
    except Exception as exc:  # pragma: no cover
        return "", f"pe call failed: {exc}", 1


def parse_pe_list(raw: str) -> List[tuple[str, str]]:
    """Parse `pe l` / `pe s` output into (key, subtitle) tuples.

    pe formats each line as:

        <key><padding>  <description-or-truncated-value>

    `str.split(None, 1)` collapses any consecutive whitespace, so we
    don't depend on a fixed column width.
    """
    items: List[tuple[str, str]] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        key = parts[0]
        sub = parts[1] if len(parts) > 1 else ""
        items.append((key, sub))
    return items


def query(text: str) -> List[Dict[str, Any]]:
    """Return Flow Launcher result entries for a search query."""
    text = text.strip()
    if text:
        out, err, code = run_pe(["s", text])
    else:
        out, err, code = run_pe(["l"])

    if code != 0:
        message = err.strip() or out.strip() or f"pe exited with {code}"
        return [{
            "Title": "pe error",
            "SubTitle": message,
            "IcoPath": ICON,
        }]

    if "no snippets yet" in out.lower():
        return [{
            "Title": "no snippets yet",
            "SubTitle": "register one with: pe a <key> <text>",
            "IcoPath": ICON,
        }]
    if "no matches for" in out.lower():
        return [{
            "Title": f"no matches for: {text}",
            "SubTitle": "try a shorter query, or `pe a <key> <text>` to add",
            "IcoPath": ICON,
        }]

    results: List[Dict[str, Any]] = []
    for key, sub in parse_pe_list(out):
        results.append({
            "Title": key,
            "SubTitle": sub or "(no description)",
            "IcoPath": ICON,
            "JsonRPCAction": {
                "method": "copy",
                "parameters": [key],
            },
            "score": 100,
        })
    return results


def copy(key: str) -> List[Dict[str, Any]]:
    """Run `pe <key>` to copy the snippet to the clipboard."""
    out, err, code = run_pe([key])
    if code != 0:
        # Surface a follow-up "result" so Flow Launcher can show the error
        # — though normally the user has already dismissed the launcher
        # by the time this runs, so this is mostly defensive.
        return [{
            "Title": f"copy failed: {key}",
            "SubTitle": (err or out).strip()[:200],
            "IcoPath": ICON,
        }]
    return []


def main() -> None:
    if len(sys.argv) < 2:
        sys.stdout.write(json.dumps({"result": []}))
        return

    try:
        request = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        sys.stdout.write(json.dumps({"result": []}))
        return

    method = request.get("method", "")
    params = request.get("parameters") or []
    arg = params[0] if params else ""

    if method == "query":
        results = query(arg)
    elif method == "copy":
        results = copy(arg)
    else:
        results = []

    sys.stdout.write(json.dumps({"result": results}))


if __name__ == "__main__":
    main()
