"""Persistent intelligence and planning tools."""
from __future__ import annotations
import json
from core.intelligence import engine


def handler(params: dict, **_) -> str:
    op = str(params.get("operation") or "context").lower().strip()
    brain = engine()
    if op == "goal_add":
        title = str(params.get("title") or "").strip()
        if not title:
            return "status=failed goal title is required"
        goal = brain.add_goal(title, str(params.get("notes") or ""))
        return json.dumps({"status": "done", "goal": goal.__dict__}, ensure_ascii=False)
    if op == "goal_update":
        ok = brain.update_goal(str(params.get("goal_id") or ""), params.get("status"), params.get("notes"))
        return "status=done" if ok else "status=failed goal not found"
    if op == "context":
        return json.dumps(brain.context(), ensure_ascii=False, indent=2)
    if op == "plan":
        objective = str(params.get("objective") or "").strip()
        if not objective:
            return "status=failed objective is required"
        return json.dumps(brain.plan(objective), ensure_ascii=False, indent=2)
    if op == "decision":
        subject = str(params.get("subject") or "").strip()
        decision = str(params.get("decision") or "").strip()
        if not subject or not decision:
            return "status=failed subject and decision are required"
        brain.record_decision(subject, decision, str(params.get("reason") or ""))
        return "status=done decision recorded"
    return "status=failed unsupported operation"


TOOL = {
    "name": "jarvis_intelligence",
    "description": (
        "Persistent JARVIS intelligence layer. Add/update goals, inspect persistent "
        "goals/decisions/outcomes, record decisions, or create a structured plan for "
        "a complex objective. Planning is read-only and does not execute commands."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "operation": {"type": "STRING", "enum": ["context", "goal_add", "goal_update", "decision", "plan"]},
            "title": {"type": "STRING"},
            "goal_id": {"type": "STRING"},
            "status": {"type": "STRING", "enum": ["active", "paused", "completed", "cancelled"]},
            "notes": {"type": "STRING"},
            "objective": {"type": "STRING"},
            "subject": {"type": "STRING"},
            "decision": {"type": "STRING"},
            "reason": {"type": "STRING"},
        },
        "required": ["operation"],
    },
    "handler": handler,
    "tier": "core",
    "brief": "Persistent goals, decisions, context and structured planning.",
}
