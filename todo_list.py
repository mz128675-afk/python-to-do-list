#!/usr/bin/env python3
"""Python To-Do List (CLI) — Project #28.

Add tasks, list them (all / active / done), mark them complete,
edit, search, delete and clear finished tasks. Everything is saved
to tasks.json, so your list is still there next time you run it.

This is the terminal version of the React To-Do App (Project #27) —
same categories, priorities and sample tasks, in plain Python.

Run it with:
    python3 todo_list.py

Check the code works with:
    python3 test_todo_list.py

Only the Python standard library is used (json, os, datetime) —
nothing to install.
"""

import json
import os
from datetime import date

DATA_FILE = "tasks.json"

CATEGORIES = ["Study", "Work", "Personal", "Other"]
PRIORITIES = ["High", "Medium", "Low"]
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

MIN_TITLE = 3
MAX_TITLE = 120

# The same 5 sample tasks as the React To-Do App (Project #27),
# so the two projects tell the same story: 3 active, 2 done, 40%.
SAMPLE_TASKS = [
    {"title": "Revise ADBMS joins and set operations", "category": "Study",
     "priority": "High", "done": False, "created": "2026-12-13"},
    {"title": "Upload React To-Do App to GitHub", "category": "Work",
     "priority": "High", "done": False, "created": "2026-12-13"},
    {"title": "Practise Python loops for 30 minutes", "category": "Study",
     "priority": "Medium", "done": True, "created": "2026-12-12"},
    {"title": "Buy a new notebook for lectures", "category": "Personal",
     "priority": "Low", "done": False, "created": "2026-12-12"},
    {"title": "Back up university files", "category": "Other",
     "priority": "Medium", "done": True, "created": "2026-12-11"},
]


# ---------------------------------------------------------------------------
# Data: loading, saving and cleaning
# ---------------------------------------------------------------------------

def sanitise_tasks(data):
    """Keep only well-shaped tasks; repair what can be repaired.

    A hand-edited or damaged tasks.json must never crash the program:
    bad rows are dropped, missing fields get safe defaults, and
    duplicate ids are renumbered.
    """
    if not isinstance(data, list):
        return []
    tasks = []
    seen_ids = set()
    next_id = 1
    for row in data:
        if not isinstance(row, dict):
            continue
        title = str(row.get("title", "")).strip()
        if len(title) < MIN_TITLE:
            continue
        category = row.get("category") if row.get("category") in CATEGORIES else "Other"
        priority = row.get("priority") if row.get("priority") in PRIORITIES else "Medium"
        created = str(row.get("created", "")).strip() or date.today().isoformat()
        task_id = row.get("id")
        if not isinstance(task_id, int) or task_id < 1 or task_id in seen_ids:
            while next_id in seen_ids:
                next_id += 1
            task_id = next_id
        seen_ids.add(task_id)
        next_id = max(next_id, task_id + 1)
        tasks.append({
            "id": task_id,
            "title": title[:MAX_TITLE],
            "category": category,
            "priority": priority,
            "done": bool(row.get("done", False)),
            "created": created,
        })
    return tasks


def load_tasks(path=DATA_FILE):
    """Load the saved tasks. Missing or broken file -> empty list."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"Warning: {path} is damaged — starting with an empty list.")
        return []
    if not isinstance(data, list):
        print(f"Warning: {path} has the wrong shape — starting empty.")
        return []
    return sanitise_tasks(data)


def save_tasks(tasks, path=DATA_FILE):
    """Save the tasks to a JSON file."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Task logic (kept separate from input/print so it can be tested)
# ---------------------------------------------------------------------------

def validate_title(title, tasks, ignore_id=None):
    """Return an error message, or None when the title is fine."""
    title = (title or "").strip()
    if not title:
        return "Please type a task first."
    if len(title) < MIN_TITLE:
        return f"A task needs at least {MIN_TITLE} characters."
    if len(title) > MAX_TITLE:
        return f"Keep it under {MAX_TITLE} characters."
    for task in tasks:
        if task["id"] == ignore_id:
            continue
        if not task["done"] and task["title"].lower() == title.lower():
            return "That task is already on your active list."
    return None


def next_task_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1


def add_task(tasks, title, category="Other", priority="Medium", created=None):
    """Add a task. Returns (task, error)."""
    error = validate_title(title, tasks)
    if error:
        return None, error
    if category not in CATEGORIES:
        return None, f"Category must be one of: {', '.join(CATEGORIES)}."
    if priority not in PRIORITIES:
        return None, f"Priority must be one of: {', '.join(PRIORITIES)}."
    task = {
        "id": next_task_id(tasks),
        "title": title.strip(),
        "category": category,
        "priority": priority,
        "done": False,
        "created": created or date.today().isoformat(),
    }
    tasks.append(task)
    return task, None


def find_task(tasks, task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def toggle_task(tasks, task_id):
    """Mark done <-> active. Returns (task, error)."""
    task = find_task(tasks, task_id)
    if task is None:
        return None, "No task with that number."
    task["done"] = not task["done"]
    return task, None


def edit_task(tasks, task_id, new_title):
    task = find_task(tasks, task_id)
    if task is None:
        return None, "No task with that number."
    error = validate_title(new_title, tasks, ignore_id=task_id)
    if error:
        return None, error
    task["title"] = new_title.strip()
    return task, None


def delete_task(tasks, task_id):
    task = find_task(tasks, task_id)
    if task is None:
        return None, "No task with that number."
    tasks.remove(task)
    return task, None


def clear_completed(tasks):
    """Remove every done task. Returns how many were removed."""
    before = len(tasks)
    tasks[:] = [t for t in tasks if not t["done"]]
    return before - len(tasks)


def filter_tasks(tasks, view="all"):
    """view: 'all', 'active' or 'done'."""
    if view == "active":
        return [t for t in tasks if not t["done"]]
    if view == "done":
        return [t for t in tasks if t["done"]]
    return list(tasks)


def search_tasks(tasks, query):
    """Match title, category or priority (case-insensitive)."""
    q = (query or "").strip().lower()
    if not q:
        return list(tasks)
    return [t for t in tasks
            if q in t["title"].lower()
            or q in t["category"].lower()
            or q in t["priority"].lower()]


def sort_tasks(tasks, mode="newest"):
    """newest / oldest by id; priority = active High first, done last."""
    if mode == "oldest":
        return sorted(tasks, key=lambda t: t["id"])
    if mode == "priority":
        return sorted(tasks, key=lambda t: (t["done"],
                                            PRIORITY_ORDER[t["priority"]],
                                            -t["id"]))
    return sorted(tasks, key=lambda t: -t["id"])  # newest first


def task_stats(tasks):
    total = len(tasks)
    done = sum(1 for t in tasks if t["done"])
    active = total - done
    percent = round(done * 100 / total) if total else 0
    return {"total": total, "active": active, "done": done, "percent": percent}


def load_sample_tasks(tasks):
    """Add the 5 sample tasks. Loading twice never duplicates them."""
    added = 0
    existing = {t["title"].lower() for t in tasks}
    for sample in SAMPLE_TASKS:
        if sample["title"].lower() in existing:
            continue
        task = dict(sample)
        task["id"] = next_task_id(tasks)
        tasks.append(task)
        existing.add(task["title"].lower())
        added += 1
    return added


# ---------------------------------------------------------------------------
# Terminal display + input helpers
# ---------------------------------------------------------------------------

def format_task(task):
    box = "[x]" if task["done"] else "[ ]"
    return (f"  {task['id']:>3}. {box} {task['title']}"
            f"  ({task['category']} · {task['priority']} · {task['created']})")


def print_tasks(tasks, heading):
    print(f"\n{heading}")
    if not tasks:
        print("  Nothing here yet.")
        return
    for task in tasks:
        print(format_task(task))


def print_stats(tasks):
    s = task_stats(tasks)
    bar_filled = round(s["percent"] / 10)
    bar = "#" * bar_filled + "-" * (10 - bar_filled)
    print(f"\n  Total {s['total']} · Active {s['active']} · Done {s['done']}"
          f" · {s['percent']}% complete  [{bar}]")


def ask(prompt):
    """input() that treats Ctrl-C / end-of-file as a clean exit."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye! Your tasks are saved.")
        raise SystemExit(0)


def ask_choice(prompt, options):
    """Ask until the user picks one of the numbered options."""
    while True:
        for i, option in enumerate(options, start=1):
            print(f"  {i}. {option}")
        raw = ask(prompt)
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print(f"  Please type a number from 1 to {len(options)}.")


def ask_task_id(tasks, action):
    """Show the list and ask which task number to act on."""
    if not tasks:
        print("\n  Your list is empty — add a task first.")
        return None
    print_tasks(sort_tasks(tasks, "newest"), "Your tasks (newest first):")
    raw = ask(f"\nTask number to {action} (0 to cancel): ")
    if raw == "0":
        return None
    if not raw.isdigit() or find_task(tasks, int(raw)) is None:
        print("  No task with that number — nothing changed.")
        return None
    return int(raw)


def ask_yes_no(prompt):
    while True:
        raw = ask(prompt + " (y/n): ").lower()
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("  Please type y or n.")


# ---------------------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------------------

def action_add(tasks):
    title = ask("\nTask title: ")
    error = validate_title(title, tasks)
    if error:
        print(f"  {error}")
        return
    print("Category:")
    category = ask_choice("Choose a category: ", CATEGORIES)
    print("Priority:")
    priority = ask_choice("Choose a priority: ", PRIORITIES)
    task, error = add_task(tasks, title, category, priority)
    if error:
        print(f"  {error}")
        return
    save_tasks(tasks)
    print(f"\nAdded: {format_task(task).strip()}")
    print_stats(tasks)


def action_list(tasks):
    print("\nShow:")
    view = ask_choice("Choose a view: ",
                      ["All tasks", "Active only", "Done only"]).split()[0].lower()
    shown = sort_tasks(filter_tasks(tasks, view), "newest")
    print_tasks(shown, f"{view.capitalize()} tasks (newest first):")
    print_stats(tasks)


def action_toggle(tasks):
    task_id = ask_task_id(tasks, "mark done / active")
    if task_id is None:
        return
    task, error = toggle_task(tasks, task_id)
    if error:
        print(f"  {error}")
        return
    save_tasks(tasks)
    state = "done" if task["done"] else "active again"
    print(f"\nMarked {state}: {task['title']}")
    print_stats(tasks)


def action_edit(tasks):
    task_id = ask_task_id(tasks, "edit")
    if task_id is None:
        return
    task = find_task(tasks, task_id)
    new_title = ask(f"New title (now: {task['title']}): ")
    _, error = edit_task(tasks, task_id, new_title)
    if error:
        print(f"  {error}")
        return
    save_tasks(tasks)
    print(f"\nUpdated: {format_task(task).strip()}")


def action_search(tasks):
    if not tasks:
        print("\n  Your list is empty — add a task first.")
        return
    query = ask("\nSearch title, category or priority: ")
    results = sort_tasks(search_tasks(tasks, query), "newest")
    print_tasks(results, f"Matches for '{query}':")


def action_delete(tasks):
    task_id = ask_task_id(tasks, "delete")
    if task_id is None:
        return
    task = find_task(tasks, task_id)
    if not ask_yes_no(f"Delete '{task['title']}'?"):
        print("  Kept — nothing deleted.")
        return
    delete_task(tasks, task_id)
    save_tasks(tasks)
    print(f"\nDeleted: {task['title']}")
    print_stats(tasks)


def action_clear_completed(tasks):
    done = task_stats(tasks)["done"]
    if done == 0:
        print("\n  No completed tasks to clear.")
        return
    if not ask_yes_no(f"Clear all {done} completed task(s)?"):
        print("  Kept — nothing cleared.")
        return
    removed = clear_completed(tasks)
    save_tasks(tasks)
    print(f"\nCleared {removed} completed task(s).")
    print_stats(tasks)


def action_load_sample(tasks):
    added = load_sample_tasks(tasks)
    if added == 0:
        print("\n  Sample tasks are already on your list — nothing added.")
        return
    save_tasks(tasks)
    print(f"\nLoaded {added} sample task(s).")
    print_tasks(sort_tasks(tasks, "newest"), "Your tasks (newest first):")
    print_stats(tasks)


MENU = [
    ("Add a task", action_add),
    ("List tasks (all / active / done)", action_list),
    ("Mark a task done / active", action_toggle),
    ("Edit a task title", action_edit),
    ("Search tasks", action_search),
    ("Delete a task", action_delete),
    ("Clear completed tasks", action_clear_completed),
    ("Load sample tasks (5 tasks, 40% done)", action_load_sample),
]


def main():
    tasks = load_tasks()
    print("\nWelcome to the To-Do List!")
    print("Add tasks, tick them off, and keep your day organised.")
    if tasks:
        print_stats(tasks)
    while True:
        print()
        for i, (label, _) in enumerate(MENU, start=1):
            print(f"  {i}. {label}")
        print("  0. Exit")
        choice = ask("Choose an option: ")
        if choice == "0":
            print("\nGoodbye! Your tasks are saved in tasks.json.")
            return
        if not choice.isdigit() or not (1 <= int(choice) <= len(MENU)):
            print(f"  Please type a number from 0 to {len(MENU)}.")
            continue
        MENU[int(choice) - 1][1](tasks)


if __name__ == "__main__":
    main()
