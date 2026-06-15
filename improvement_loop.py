"""
Part 5 — Self-Improvement Loop
Runs every 15 minutes, reviews the project, appends suggestions to IMPROVEMENT_NOTES.md.
Stop by deleting LOOP_RUNNING.flag or pressing Ctrl+C.
"""
import time
import os
import sys
import anthropic
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

FLAG_FILE = "LOOP_RUNNING.flag"
NOTES_FILE = "IMPROVEMENT_NOTES.md"
INTERVAL_SECONDS = 15 * 60  # 15 minutes

SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", "memory"}

TOOLS = [
    {
        "name": "list_files",
        "description": "List all relevant project files (excludes .git, caches, venvs).",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "read_file",
        "description": "Read the contents of a project file (capped at 8000 chars).",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relative file path within the project"}
            },
            "required": ["path"]
        }
    },
    {
        "name": "append_improvement_note",
        "description": "Append a concrete improvement suggestion to IMPROVEMENT_NOTES.md.",
        "input_schema": {
            "type": "object",
            "properties": {
                "note": {"type": "string", "description": "The improvement suggestion to record"}
            },
            "required": ["note"]
        }
    }
]


def list_files():
    results = []
    root = os.path.abspath(".")
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            rel = os.path.relpath(full, root)
            results.append(rel)
    return "\n".join(results) if results else "No files found."


def read_file(path):
    root = os.path.abspath(".")
    full = os.path.abspath(os.path.join(root, path))
    if not full.startswith(root):
        return "Error: path outside project root."
    if not os.path.isfile(full):
        return f"Error: file not found: {path}"
    size = os.path.getsize(full)
    if size > 50_000:
        return f"File too large ({size} bytes). Skipping."
    with open(full, "r", encoding="utf-8", errors="replace") as f:
        return f.read(8000)


def append_improvement_note(note):
    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n{note}\n")
    return f"Note appended to {NOTES_FILE}."


def handle_tool_call(name, inp):
    if name == "list_files":
        return list_files()
    elif name == "read_file":
        return read_file(inp.get("path", ""))
    elif name == "append_improvement_note":
        return append_improvement_note(inp.get("note", ""))
    return f"Unknown tool: {name}"


def run_iteration(iteration_number):
    print(f"\n[Iteration {iteration_number}] Starting at {datetime.now().strftime('%H:%M:%S')}")
    messages = [
        {
            "role": "user",
            "content": (
                "You are a code reviewer. Review this project by listing its files, "
                "reading the most important ones, then appending ONE concrete, actionable "
                "improvement suggestion to the notes file. Be specific about what to change and why."
            )
        }
    ]

    for turn in range(8):
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            tools=TOOLS,
            messages=messages
        )

        if response.stop_reason == "end_turn":
            print(f"  Agent finished after {turn + 1} turns.")
            break

        if response.stop_reason == "tool_use":
            tool_blocks = [b for b in response.content if b.type == "tool_use"]
            if not tool_blocks:
                break
            # Build one tool_result for every tool_use in this response
            tool_results = []
            for tb in tool_blocks:
                print(f"  Tool call: {tb.name}")
                result = handle_tool_call(tb.name, tb.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tb.id,
                    "content": result
                })
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})


def main():
    interval = INTERVAL_SECONDS
    max_iterations = None

    for arg in sys.argv[1:]:
        if arg.startswith("--interval="):
            interval = int(arg.split("=")[1])
        elif arg.startswith("--max="):
            max_iterations = int(arg.split("=")[1])

    # Initialize notes file
    if not os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, "w", encoding="utf-8") as f:
            f.write("# Improvement Notes\n\nGenerated by improvement_loop.py\n")

    # Create flag file to signal the loop is running
    with open(FLAG_FILE, "w") as f:
        f.write("Delete this file to stop the loop.\n")

    print(f"Improvement loop started (interval: {interval}s).")
    print(f"To stop: delete '{FLAG_FILE}' or press Ctrl+C.\n")

    iteration = 0
    try:
        while os.path.exists(FLAG_FILE):
            iteration += 1
            run_iteration(iteration)

            if max_iterations and iteration >= max_iterations:
                print(f"\nReached max iterations ({max_iterations}). Stopping.")
                break

            print(f"\nWaiting {interval}s until next iteration...")
            for _ in range(interval):
                if not os.path.exists(FLAG_FILE):
                    print("Flag file removed — stopping loop.")
                    break
                time.sleep(1)

    except KeyboardInterrupt:
        print("\nCtrl+C received — stopping loop.")
    finally:
        if os.path.exists(FLAG_FILE):
            os.remove(FLAG_FILE)
        print("Loop stopped cleanly.")


if __name__ == "__main__":
    main()
