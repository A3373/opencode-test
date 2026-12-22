#!/usr/bin/env python3
"""A tiny command-line to-do list app (standard library only)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT_DB = Path(__file__).with_name("todos.json")


def _empty_data() -> dict:
    return {"next_id": 1, "tasks": []}


def load_data(path: Path) -> dict:
    if not path.exists():
        return _empty_data()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return _empty_data()
    if isinstance(data, list):  # legacy format: just a list of tasks
        data = {"tasks": data}
    if not isinstance(data, dict) or not isinstance(data.get("tasks"), list):
        return _empty_data()
    tasks = data["tasks"]
    lowest_next = max((t["id"] for t in tasks), default=0) + 1
    next_id = data.get("next_id")
    if not isinstance(next_id, int) or next_id < lowest_next:
        next_id = lowest_next
    return {"next_id": next_id, "tasks": tasks}


def save_data(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def load_tasks(path: Path) -> list[dict]:
    return load_data(path)["tasks"]


def add_task(path: Path, text: str) -> dict:
    data = load_data(path)
    task = {"id": data["next_id"], "text": text, "done": False}
    data["tasks"].append(task)
    data["next_id"] += 1
    save_data(path, data)
    return task


def complete_task(path: Path, task_id: int) -> bool:
    data = load_data(path)
    for task in data["tasks"]:
        if task["id"] == task_id:
            task["done"] = True
            save_data(path, data)
            return True
    return False


def remove_task(path: Path, task_id: int) -> bool:
    data = load_data(path)
    remaining = [t for t in data["tasks"] if t["id"] != task_id]
    if len(remaining) == len(data["tasks"]):
        return False
    data["tasks"] = remaining
    save_data(path, data)
    return True


def format_tasks(tasks: list[dict]) -> str:
    if not tasks:
        return 'No tasks yet. Add one with: python3 todo.py add "Buy milk"'
    lines = []
    for task in tasks:
        box = "[x]" if task["done"] else "[ ]"
        lines.append(f"{task['id']:>2}. {box} {task['text']}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="A tiny to-do list app.")
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_DB,
        help="Path to the JSON task file (default: todos.json next to this script)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("text", help="Task description")

    sub.add_parser("list", help="List all tasks")

    p_done = sub.add_parser("done", help="Mark a task as done")
    p_done.add_argument("id", type=int, help="Task ID")

    p_remove = sub.add_parser("remove", help="Delete a task")
    p_remove.add_argument("id", type=int, help="Task ID")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path: Path = args.file

    if args.command == "add":
        task = add_task(path, args.text)
        print(f"Added task {task['id']}: {task['text']}")
    elif args.command == "list":
        print(format_tasks(load_tasks(path)))
    elif args.command == "done":
        if complete_task(path, args.id):
            print(f"Task {args.id} marked as done.")
        else:
            print(f"Task {args.id} not found.", file=sys.stderr)
            return 1
    elif args.command == "remove":
        if remove_task(path, args.id):
            print(f"Task {args.id} removed.")
        else:
            print(f"Task {args.id} not found.", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
