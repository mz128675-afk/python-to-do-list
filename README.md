# Python To-Do List (CLI)

A to-do list in the terminal — add tasks, list them (all, active or done), mark them complete, edit, search, delete and clear finished tasks. Everything is saved to `tasks.json`, so your list is still there the next time you run it. This is the terminal version of the React To-Do App (Project #27): same categories, priorities and sample tasks, in plain Python.

## Features

- **Add a task** — title, one of 4 categories (Study, Work, Personal, Other), one of 3 priorities (High, Medium, Low)
- **List tasks** — all, active only or done only, newest first, with a stats line (total / active / done / % complete + progress bar)
- **Mark done / active** — pick a task by number to tick it off, or pick it again to reopen it
- **Edit a task title**, **search** by title, category or priority, **delete** a task (with confirmation), **clear completed** tasks (with confirmation)
- **Load sample tasks** — the same 5 sample tasks as the React To-Do App (Project #27): 3 active, 2 done, 40% complete; loading twice never duplicates them
- **Validation on every input** — a wrong menu choice, an empty / too-short / too-long title, a duplicate active title, or a task number that does not exist is re-asked or refused, never crashes; a damaged `tasks.json` starts a fresh empty list with a warning, and hand-edited rows are cleaned up (bad rows dropped, duplicate ids renumbered) instead of crashing

## Tech used

- Python 3 — standard library only (`json`, `os`, `datetime`), no extra packages to install
- Lists, dictionaries, functions, loops and conditionals — the same ideas as the React to-do app (Project #27), in Python

## How to run

```bash
python3 todo_list.py
```

Pick from the menu: add, list, mark done/active, edit, search, delete, clear completed, or load the sample tasks. Tasks are saved automatically to `tasks.json` after every change.

To check the code works:

```bash
python3 test_todo_list.py
```

## Sample run

Load the sample tasks, list the active ones, try adding a duplicate (rejected), add "Prepare WebVerse stall and QR card", mark it done (50%), search "python", then delete it again (back to 40%). Full terminal output is in [`sample_run.txt`](sample_run.txt).

```
$ python3 todo_list.py

Welcome to the To-Do List!
Add tasks, tick them off, and keep your day organised.

  1. Add a task
  2. List tasks (all / active / done)
  3. Mark a task done / active
  4. Edit a task title
  5. Search tasks
  6. Delete a task
  7. Clear completed tasks
  8. Load sample tasks (5 tasks, 40% done)
  0. Exit
Choose an option:
Loaded 5 sample task(s).

Your tasks (newest first):
    5. [x] Back up university files  (Other · Medium · 2026-12-11)
    4. [ ] Buy a new notebook for lectures  (Personal · Low · 2026-12-12)
    3. [x] Practise Python loops for 30 minutes  (Study · Medium · 2026-12-12)
    2. [ ] Upload React To-Do App to GitHub  (Work · High · 2026-12-13)
    1. [ ] Revise ADBMS joins and set operations  (Study · High · 2026-12-13)

  Total 5 · Active 3 · Done 2 · 40% complete  [####------]
```
