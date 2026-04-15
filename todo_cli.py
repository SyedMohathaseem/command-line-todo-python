"""Command-line To-Do List application with JSON persistence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


TASKS_FILE = Path("tasks.json")


def load_tasks(file_path: Path) -> list[dict[str, str]]:
    """Load tasks from a JSON file. Return an empty list if file is missing/invalid."""
    if not file_path.exists():
        return []

    try:
        with file_path.open("r", encoding="utf-8") as file:
            data: Any = json.load(file)
    except (json.JSONDecodeError, OSError):
        print("Warning: Could not read tasks file. Starting with an empty list.")
        return []

    # Validate loaded data to keep runtime behavior predictable.
    if not isinstance(data, list):
        print("Warning: Invalid tasks format. Starting with an empty list.")
        return []

    valid_tasks: list[dict[str, str]] = []
    for item in data:
        if not isinstance(item, dict):
            continue

        name = item.get("name")
        status = item.get("status")
        if isinstance(name, str) and status in {"Pending", "Completed"}:
            valid_tasks.append({"name": name, "status": status})

    return valid_tasks


def save_tasks(file_path: Path, tasks: list[dict[str, str]]) -> None:
    """Save tasks to a JSON file."""
    try:
        with file_path.open("w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=2)
    except OSError:
        print("Error: Unable to save tasks to file.")


def show_menu() -> None:
    """Display the main menu."""
    print("\n===== TO-DO LIST MENU =====")
    print("1. Add task")
    print("2. View all tasks")
    print("3. Mark task as completed")
    print("4. Delete task")
    print("5. Exit")


def view_tasks(tasks: list[dict[str, str]]) -> None:
    """Print all tasks with their status."""
    if not tasks:
        print("No tasks found.")
        return

    print("\nYour tasks:")
    for index, task in enumerate(tasks, start=1):
        print(f"{index}. {task['name']} [{task['status']}]")


def add_task(tasks: list[dict[str, str]], file_path: Path) -> None:
    """Add a new task and save changes."""
    task_name = input("Enter task name: ").strip()
    if not task_name:
        print("Task name cannot be empty.")
        return

    tasks.append({"name": task_name, "status": "Pending"})
    save_tasks(file_path, tasks)
    print("Task added successfully.")


def get_task_index(tasks: list[dict[str, str]], prompt: str) -> int | None:
    """Get a valid 0-based task index from user input."""
    if not tasks:
        print("No tasks available.")
        return None

    view_tasks(tasks)
    choice = input(prompt).strip()

    if not choice.isdigit():
        print("Invalid input. Please enter a valid number.")
        return None

    index = int(choice) - 1
    if index < 0 or index >= len(tasks):
        print("Invalid task number.")
        return None

    return index


def mark_task_completed(tasks: list[dict[str, str]], file_path: Path) -> None:
    """Mark an existing task as completed and save changes."""
    index = get_task_index(tasks, "Enter task number to mark as completed: ")
    if index is None:
        return

    if tasks[index]["status"] == "Completed":
        print("Task is already completed.")
        return

    tasks[index]["status"] = "Completed"
    save_tasks(file_path, tasks)
    print("Task marked as completed.")


def delete_task(tasks: list[dict[str, str]], file_path: Path) -> None:
    """Delete an existing task and save changes."""
    index = get_task_index(tasks, "Enter task number to delete: ")
    if index is None:
        return

    removed = tasks.pop(index)
    save_tasks(file_path, tasks)
    print(f"Deleted task: {removed['name']}")


def main() -> None:
    """Run the menu-driven to-do list program."""
    tasks = load_tasks(TASKS_FILE)

    while True:
        show_menu()
        option = input("Choose an option (1-5): ").strip()

        if option == "1":
            add_task(tasks, TASKS_FILE)
        elif option == "2":
            view_tasks(tasks)
        elif option == "3":
            mark_task_completed(tasks, TASKS_FILE)
        elif option == "4":
            delete_task(tasks, TASKS_FILE)
        elif option == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please select a number from 1 to 5.")


if __name__ == "__main__":
    main()
