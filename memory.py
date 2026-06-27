# memory.py — EP 4 (continuity across runs) + EP 5 (learn from your own logs).
# Continuity is a FILE, not a feature: read it before acting, write it after.

import json
import os
import datetime

STATE = "state.json"
LESSONS = "lessons.md"


def load_state():
    """EP 4: read memory BEFORE doing anything, so runs compound instead of restarting."""
    if not os.path.exists(STATE):
        return {"run": 0, "done": [], "unfinished": []}
    with open(STATE) as f:
        return json.load(f)


def save_state(state):
    """EP 4: write memory AFTER the run, so the next one picks up where this stopped."""
    state["run"] += 1
    with open(STATE, "w") as f:
        json.dump(state, f, indent=2)


def recall_lessons(task):
    """EP 5: before acting, pull any past lesson relevant to this task."""
    if not os.path.exists(LESSONS):
        return []
    words = task.lower().split()
    return [ln for ln in open(LESSONS) if any(w in ln.lower() for w in words)]


def record_lesson(text):
    """EP 5: after a failure, distil it in one line so the next run can't repeat it."""
    with open(LESSONS, "a") as f:
        f.write(f"- {datetime.date.today()}: {text}\n")
