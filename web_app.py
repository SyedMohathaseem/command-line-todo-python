"""Flask web UI for the to-do list with JSON persistence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request


TASKS_FILE = Path("tasks.json")
VALID_STATUS = {"Pending", "Completed"}

app = Flask(__name__)


def load_tasks(file_path: Path) -> list[dict[str, str]]:
    """Load and validate tasks from disk."""
    if not file_path.exists():
        return []

    try:
        with file_path.open("r", encoding="utf-8") as file:
            data: Any = json.load(file)
    except (json.JSONDecodeError, OSError):
        return []

    if not isinstance(data, list):
        return []

    valid_tasks: list[dict[str, str]] = []
    for item in data:
        if not isinstance(item, dict):
            continue

        name = item.get("name")
        status = item.get("status")
        if isinstance(name, str) and status in VALID_STATUS:
            valid_tasks.append({"name": name, "status": status})

    return valid_tasks


def save_tasks(file_path: Path, tasks: list[dict[str, str]]) -> bool:
    """Persist tasks to disk and report success state."""
    try:
        with file_path.open("w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=2)
        return True
    except OSError:
        return False


def sanitize_task_name(name: Any) -> str | None:
    """Return a cleaned task name or None when invalid."""
    if not isinstance(name, str):
        return None

    cleaned = name.strip()
    if not cleaned:
        return None

    return cleaned


@app.route("/")
def home() -> str:
    """Serve the main frontend page."""
    return render_template("index.html")


@app.get("/api/tasks")
def get_tasks():
    """Return all tasks."""
    return jsonify(load_tasks(TASKS_FILE))


@app.post("/api/tasks")
def add_task():
    """Create a new pending task."""
    payload = request.get_json(silent=True) or {}
    task_name = sanitize_task_name(payload.get("name"))
    if task_name is None:
        return jsonify({"error": "Task name is required."}), 400

    tasks = load_tasks(TASKS_FILE)
    tasks.append({"name": task_name, "status": "Pending"})

    if not save_tasks(TASKS_FILE, tasks):
        return jsonify({"error": "Failed to save task."}), 500

    return jsonify({"message": "Task added.", "tasks": tasks}), 201


@app.patch("/api/tasks/<int:task_index>/complete")
def complete_task(task_index: int):
    """Mark a task as completed by index."""
    tasks = load_tasks(TASKS_FILE)
    if task_index < 0 or task_index >= len(tasks):
        return jsonify({"error": "Task not found."}), 404

    tasks[task_index]["status"] = "Completed"
    if not save_tasks(TASKS_FILE, tasks):
        return jsonify({"error": "Failed to save task."}), 500

    return jsonify({"message": "Task completed.", "tasks": tasks})


@app.delete("/api/tasks/<int:task_index>")
def remove_task(task_index: int):
    """Delete a task by index."""
    tasks = load_tasks(TASKS_FILE)
    if task_index < 0 or task_index >= len(tasks):
        return jsonify({"error": "Task not found."}), 404

    tasks.pop(task_index)
    if not save_tasks(TASKS_FILE, tasks):
        return jsonify({"error": "Failed to save task."}), 500

    return jsonify({"message": "Task deleted.", "tasks": tasks})


if __name__ == "__main__":
    app.run(debug=True)
