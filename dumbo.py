#!/usr/bin/env python3
import inspect
import json
import os
import sys
from pathlib import Path

from google import genai
from google.genai import types


ROOT = Path.cwd().resolve()


def load_env():
    for env_path in (Path(__file__).resolve().parent / ".env", ROOT / ".env"):
        if not env_path.exists():
            continue
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def resolve(path: str) -> Path:
    p = Path(path).expanduser()
    p = p.resolve() if p.is_absolute() else (ROOT / p).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError(f"path escapes working directory: {path}")
    return p


def list_files(path: str = "."):
    """List files and directories at path, relative to the current working directory."""
    p = resolve(path)
    return {"path": str(p), "files": sorted(x.name + ("/" if x.is_dir() else "") for x in p.iterdir())}


def read_file(path: str):
    """Read a UTF-8 text file by path, relative to the current working directory."""
    p = resolve(path)
    text = p.read_text(encoding="utf-8")
    return {"path": str(p), "content": text[:20000], "truncated": len(text) > 20000}


def edit_file(path: str, old: str, new: str):
    """Replace the first occurrence of old with new. If old is empty, create or overwrite the file."""
    p = resolve(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if old == "":
        p.write_text(new, encoding="utf-8")
        return {"path": str(p), "action": "written"}
    text = p.read_text(encoding="utf-8")
    if old not in text:
        return {"path": str(p), "action": "old_not_found"}
    p.write_text(text.replace(old, new, 1), encoding="utf-8")
    return {"path": str(p), "action": "edited"}


TOOLS = {f.__name__: f for f in (list_files, read_file, edit_file)}

SYSTEM = """You are a tiny coding agent. You can inspect and edit files under the current working directory only.

Tools:
{tools}

To use a tool, reply with exactly one line:
tool: tool_name({{"arg": "value"}})

Use compact JSON with double quotes. After a tool_result message, continue.
When the task is complete, answer normally and summarize what changed."""


def tool_docs():
    return "\n".join(f"{name}{inspect.signature(fn)} - {inspect.getdoc(fn)}" for name, fn in TOOLS.items())


def tool_calls(text: str):
    calls = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("tool:"):
            continue
        try:
            name, args = line[5:].strip().split("(", 1)
            if not args.endswith(")"):
                continue
            calls.append((name.strip(), json.loads(args[:-1])))
        except Exception:
            continue
    return calls


def ask(chat, message: str):
    reply = chat.send_message(message).text or ""
    for _ in range(20):
        calls = tool_calls(reply)
        if not calls:
            return reply
        results = []
        for name, args in calls:
            print(f"$ {name}({json.dumps(args)})")
            try:
                results.append({"tool": name, "result": TOOLS[name](**args)})
            except Exception as e:
                results.append({"tool": name, "error": str(e)})
        reply = chat.send_message("tool_result: " + json.dumps(results)).text or ""
    return "Stopped after 20 tool rounds."


def main():
    load_env()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        sys.exit("Set GEMINI_API_KEY in .env first.")
    client = genai.Client(api_key=api_key)
    chat = client.chats.create(
        model=os.getenv("GEMINI_MODEL", "gemini-3.1-pro-preview"),
        config=types.GenerateContentConfig(system_instruction=SYSTEM.format(tools=tool_docs())),
    )
    first = " ".join(sys.argv[1:]).strip()
    if first:
        print(ask(chat, first))
        return
    while True:
        try:
            msg = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if msg in {"exit", "quit"}:
            return
        if msg:
            print("agent>", ask(chat, msg))


if __name__ == "__main__":
    main()

