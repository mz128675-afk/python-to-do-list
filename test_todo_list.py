#!/usr/bin/env python3
"""Checks for todo_list.py — run: python3 test_todo_list.py"""

import json
import os
import tempfile

from todo_list import (
    SAMPLE_TASKS, add_task, clear_completed, delete_task, edit_task,
    filter_tasks, load_sample_tasks, load_tasks, sanitise_tasks,
    save_tasks, search_tasks, sort_tasks, task_stats, toggle_task,
    validate_title,
)

passed = failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}")


print("Sample data + stats")
tasks = []
check("loads 5 sample tasks", load_sample_tasks(tasks) == 5)
check("sample ids are 1-5", [t["id"] for t in tasks] == [1, 2, 3, 4, 5])
s = task_stats(tasks)
check("stats 5 total / 3 active / 2 done / 40%",
      (s["total"], s["active"], s["done"], s["percent"]) == (5, 3, 2, 40))
check("loading sample twice adds nothing", load_sample_tasks(tasks) == 0
      and len(tasks) == 5)
check("empty stats are zero", task_stats([]) ==
      {"total": 0, "active": 0, "done": 0, "percent": 0})

print("Validation")
check("empty title rejected", validate_title("   ", tasks) is not None)
check("2-char title rejected", validate_title("ab", tasks) is not None)
check("121-char title rejected", validate_title("x" * 121, tasks) is not None)
check("120-char title accepted", validate_title("x" * 120, tasks) is None)
check("duplicate active title rejected (any case)",
      validate_title(SAMPLE_TASKS[0]["title"].upper(), tasks) is not None)
check("duplicate of a DONE title is allowed",
      validate_title(SAMPLE_TASKS[2]["title"], tasks) is None)

print("Add / toggle / edit / delete")
task, err = add_task(tasks, "  Prepare WebVerse stall  ", "Work", "High")
check("add trims title, id 6, active",
      err is None and task["id"] == 6 and task["title"] == "Prepare WebVerse stall"
      and task["done"] is False)
check("bad category rejected", add_task(tasks, "Valid title", "Home")[1] is not None)
check("bad priority rejected",
      add_task(tasks, "Valid title", "Work", "Urgent")[1] is not None)
task, err = toggle_task(tasks, 6)
check("toggle marks done", err is None and task["done"] is True)
check("stats now 50%", task_stats(tasks)["percent"] == 50)
task, _ = toggle_task(tasks, 6)
check("toggle again reactivates", task["done"] is False)
check("toggle missing id errors", toggle_task(tasks, 999)[1] is not None)
task, err = edit_task(tasks, 6, "Prepare WebVerse stall and QR card")
check("edit renames", err is None and "QR card" in task["title"])
check("edit to own title is fine",
      edit_task(tasks, 6, "Prepare WebVerse stall and QR card")[1] is None)
check("edit to another active title rejected",
      edit_task(tasks, 6, SAMPLE_TASKS[1]["title"])[1] is not None)
check("edit missing id errors", edit_task(tasks, 999, "New title")[1] is not None)
removed, err = delete_task(tasks, 6)
check("delete removes", err is None and len(tasks) == 5)
check("delete missing id errors", delete_task(tasks, 999)[1] is not None)

print("Filter / search / sort")
check("active filter = 3", len(filter_tasks(tasks, "active")) == 3)
check("done filter = 2", len(filter_tasks(tasks, "done")) == 2)
check("all filter = 5", len(filter_tasks(tasks, "all")) == 5)
check("search title 'python' = 1", len(search_tasks(tasks, "python")) == 1)
check("search category 'study' = 2", len(search_tasks(tasks, "STUDY")) == 2)
check("search priority 'high' = 2", len(search_tasks(tasks, "high")) == 2)
check("blank search = all", len(search_tasks(tasks, "  ")) == 5)
check("search no match = 0", len(search_tasks(tasks, "zzzz")) == 0)
check("newest sort ids 5..1",
      [t["id"] for t in sort_tasks(tasks, "newest")] == [5, 4, 3, 2, 1])
check("oldest sort ids 1..5",
      [t["id"] for t in sort_tasks(tasks, "oldest")] == [1, 2, 3, 4, 5])
prio = sort_tasks(tasks, "priority")
check("priority sort: active High first, done last",
      prio[0]["priority"] == "High" and not prio[0]["done"]
      and all(t["done"] for t in prio[-2:]))

print("Clear completed")
check("clear removes 2 done", clear_completed(tasks) == 2 and len(tasks) == 3)
check("clear again removes 0", clear_completed(tasks) == 0)

print("Save / load / damaged data")
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "tasks.json")
    check("missing file loads empty", load_tasks(path) == [])
    save_tasks(tasks, path)
    check("save/load round-trip", load_tasks(path) == tasks)
    with open(path, "w", encoding="utf-8") as f:
        f.write("{not json")
    check("damaged JSON loads empty", load_tasks(path) == [])
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"not": "a list"}, f)
    check("wrong-shape JSON loads empty", load_tasks(path) == [])

dirty = sanitise_tasks([
    {"id": 1, "title": "Good task", "category": "Study",
     "priority": "High", "done": False, "created": "2026-12-14"},
    {"id": 1, "title": "Duplicate id task", "category": "Nope",
     "priority": "Nope", "done": "yes"},
    {"title": "ab"},
    "not a dict",
    {"id": "x", "title": "Missing id task"},
])
check("sanitise keeps 3 repairable rows", len(dirty) == 3)
check("sanitise ids unique", len({t["id"] for t in dirty}) == 3)
check("sanitise defaults category/priority",
      dirty[1]["category"] == "Other" and dirty[1]["priority"] == "Medium")
check("sanitise non-list = empty", sanitise_tasks("nope") == [])

print(f"\n{passed}/{passed + failed} checks passed")
raise SystemExit(1 if failed else 0)
