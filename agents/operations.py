"""Local operations layer: tracks suggested work, never executes external actions."""
import json
from datetime import datetime, timezone
from pathlib import Path

STATE_PATH = Path("data/company_state.json")


def load_state():
    if not STATE_PATH.exists():
        return {"created_at": datetime.now(timezone.utc).isoformat(), "completed_tasks": []}
    try:
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"created_at": datetime.now(timezone.utc).isoformat(), "completed_tasks": []}


def save_state(state):
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(
        json.dumps(state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def build_operations_dashboard(plan):
    state = load_state()
    completed = set(state.get("completed_tasks", []))
    rows = []
    for index, task in enumerate(plan["steps"], start=1):
        task_id = f"T{index:02d}"
        rows.append({
            "id": task_id,
            "title": task["title"],
            "status": "completed" if task_id in completed else "pending",
            "reason": task["reason"],
        })
    state["last_dashboard_at"] = datetime.now(timezone.utc).isoformat()
    state["last_task_ids"] = [row["id"] for row in rows]
    save_state(state)
    return rows


def complete_task(task_id):
    """Mark a known task complete locally; this does not contact external services."""
    state = load_state()
    known = set(state.get("last_task_ids", []))
    if task_id not in known:
        return False
    completed = set(state.get("completed_tasks", []))
    completed.add(task_id)
    state["completed_tasks"] = sorted(completed)
    save_state(state)
    return True
