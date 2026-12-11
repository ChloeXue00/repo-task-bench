"""Ask an InfiniLM endpoint for a patch to the bundled feature fixture."""

import argparse
import json
import os
import sys
from difflib import unified_diff
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
FILES = ("inventory.py", "inventory_cli.py")
TOOL_NAME = "propose_file_changes"


def proposal(endpoint, model, token):
    source = {
        name: (ROOT / "fixture" / name).read_text(encoding="utf-8")
        for name in FILES
    }
    task = (ROOT / "task.txt").read_text(encoding="utf-8")
    function = {
        "name": TOOL_NAME,
        "description": "Return complete Python source for each editable file.",
        "parameters": {
            "type": "object",
            "properties": {name: {"type": "string"} for name in FILES},
            "required": list(FILES),
            "additionalProperties": False,
        },
    }
    request_body = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Implement the requested feature. Use the supplied tool to return updated source files."},
            {"role": "user", "content": json.dumps({"task": task, "sources": source}, ensure_ascii=False)},
        ],
        "tools": [{"type": "function", "function": function}],
        "tool_choice": {"type": "function", "function": {"name": TOOL_NAME}},
        "parallel_tool_calls": False,
        "stream": False,
    }
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(endpoint, json.dumps(request_body).encode("utf-8"), headers)
    with urlopen(request, timeout=120) as response:
        result = json.load(response)
    choice = result["choices"][0]
    calls = choice["message"].get("tool_calls") or []
    if choice["finish_reason"] != "tool_calls" or len(calls) != 1:
        raise ValueError("Expected one complete tool call.")
    call = calls[0]["function"]
    if call["name"] != TOOL_NAME:
        raise ValueError("Received an unexpected tool call.")
    changes = json.loads(call["arguments"])
    if not isinstance(changes, dict) or set(changes) != set(FILES):
        raise ValueError("Expected one replacement per fixture file.")
    patch = []
    for name in FILES:
        code = changes[name]
        if not isinstance(code, str) or not code.strip():
            raise ValueError(f"Empty or invalid source for {name}.")
        code = code.rstrip("\n") + "\n"
        compile(code, name, "exec")
        patch.extend(
            unified_diff(
                source[name].splitlines(keepends=True),
                code.splitlines(keepends=True),
                f"a/{name}",
                f"b/{name}",
            )
        )
    if not patch:
        raise ValueError("The model returned unchanged files.")
    return "".join(patch)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", required=True, help="InfiniLM Chat Completions URL")
    parser.add_argument("--model", required=True, help="Model ID supplied by the organizer")
    args = parser.parse_args()
    try:
        sys.stdout.write(proposal(args.endpoint, args.model, os.getenv("INFINILM_API_KEY")))
    except (OSError, ValueError, KeyError, IndexError, TypeError, SyntaxError) as error:
        raise SystemExit(f"Unable to produce patch: {error}") from error


if __name__ == "__main__":
    main()
