# tiny-agent

> A one-file coding agent for people who believe size is a liability after the demo.

`tiny-agent` is an aggressively small local coding agent built with the Gemini SDK.
It can inspect files, read files, and edit files. That is the whole trick.

No framework parade. No graph-shaped identity crisis. No ten thousand lines of
"agentic architecture" quietly duct-taped to a `while` loop.

Just one Python file, three tools, and enough confidence to touch your repo.

---

## The Pitch

Big things are rare.

In code, they are even rarer when they are still easy to understand.

And outside code, well, many legends have benefited from poor lighting and
generous storytelling.

So this project embraces the opposite philosophy:

> Make it small. Make it clear. Make it useful before it starts wearing a blazer.

---

## What It Is

`tiny_agent.py` is a tiny loop:

1. Send your task to Gemini.
2. Let Gemini request one of three local tools.
3. Run the tool.
4. Send the result back.
5. Repeat until the job is done or dignity runs out.

That is it.

| Tool | What it does |
| --- | --- |
| `list_files` | Looks around without pretending this is groundbreaking. |
| `read_file` | Reads text files so the model has facts instead of vibes. |
| `edit_file` | Replaces text or writes a new file when asked nicely. |

---

## Setup

Put your Gemini key in `.env`:

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.1-pro-preview
```

The key is intentionally blank. Fill it in when you are ready.

---

## Run It

From the project root:

```bash
uv run --project . python dumb-agent/tiny_agent.py
```

Or run a single task:

```bash
uv run --project . python dumb-agent/tiny_agent.py "Create hello.py with a hello function"
```

The agent edits files under the directory where you launch it. Aim it carefully.

---

## Why So Small?

Because large agents often start with ambition and end with a YAML allergy.

This one is small enough that you can read the entire implementation before
your coffee cools down, your meeting starts, or someone says "multi-agent"
with a straight face.

Small code has advantages:

- fewer places for bugs to rent an apartment
- fewer abstractions pretending to be leadership
- fewer diagrams required to explain a function call
- more time spent solving the actual problem

---

## Safety Notes

This agent can edit files.

That is useful.

That is also why `git diff` should be your emotional support command.

Before asking it to do something dramatic, make sure your worktree is clean
enough that regret has a rollback plan.

---

## Project Status

Tiny.

Functional.

Probably too honest for a launch post.

Still, it does the thing: Gemini gets a task, uses local file tools, and makes
changes without dragging an entire software religion into the room.

---

## License

Small enough to understand.

Polite enough to credit.

Dangerous enough to deserve a commit before use.
