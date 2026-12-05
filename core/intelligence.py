"""Persistent, model-backed JARVIS reasoning helpers.

The goal is not to pretend the model is conscious.  It is to give the
application a durable intelligence layer: goals, plans, decisions and outcomes
can be persisted and reused by later sessions.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any


BASE = Path(__file__).resolve().parent.parent
STATE_DIR = BASE / "data"
STATE_DIR.mkdir(parents=True, exist_ok=True)
STATE_FILE = STATE_DIR / "intelligence_state.json"


@dataclass
class Goal:
    id: str
    title: str
    status: str = "active"
    created_at: float = 0.0
    updated_at: float = 0.0
    notes: str = ""


class IntelligenceEngine:
    def __init__(self):
        self.state = self._load()

    def _load(self) -> dict:
        try:
            data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
        return {"goals": [], "decisions": [], "outcomes": []}

    def _save(self) -> None:
        tmp = STATE_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(STATE_FILE)

    def add_goal(self, title: str, notes: str = "") -> Goal:
        now = time.time()
        goal = Goal(id=f"goal-{int(now * 1000)}", title=str(title).strip(),
                    created_at=now, updated_at=now, notes=str(notes or ""))
        self.state.setdefault("goals", []).append(asdict(goal))
        self._save()
        return goal

    def update_goal(self, goal_id: str, status: str | None = None, notes: str | None = None) -> bool:
        for goal in self.state.get("goals", []):
            if goal.get("id") == goal_id:
                if status:
                    goal["status"] = status
                if notes is not None:
                    goal["notes"] = notes
                goal["updated_at"] = time.time()
                self._save()
                return True
        return False

    def active_goals(self) -> list[dict]:
        return [g for g in self.state.get("goals", []) if g.get("status") == "active"]

    def record_decision(self, subject: str, decision: str, reason: str = "") -> None:
        self.state.setdefault("decisions", []).append({
            "subject": subject, "decision": decision, "reason": reason, "at": time.time()
        })
        self.state["decisions"] = self.state["decisions"][-200:]
        self._save()

    def record_outcome(self, goal: str, result: str, success: bool) -> None:
        self.state.setdefault("outcomes", []).append({
            "goal": goal, "result": result, "success": bool(success), "at": time.time()
        })
        self.state["outcomes"] = self.state["outcomes"][-200:]
        self._save()

    def context(self, limit: int = 12) -> dict:
        return {
            "active_goals": self.active_goals()[:limit],
            "recent_decisions": self.state.get("decisions", [])[-limit:],
            "recent_outcomes": self.state.get("outcomes", [])[-limit:],
        }

    def plan(self, objective: str) -> dict:
        """Ask the configured local/provider model for a structured plan.

        This is intentionally read-only: it produces a plan and does not execute
        commands. Execution remains in the normal tool/permission layer.
        """
        from core.llm_client import call_llm
        system = (
            "You are the planning layer of JARVIS. Produce a concise, practical "
            "execution plan. Do not claim actions were performed. Return JSON with "
            "keys: objective, assumptions, steps, risks, verification. Each step "
            "must contain id, action, reason, and verification."
        )
        context = json.dumps(self.context(), ensure_ascii=False)
        result = call_llm([
            {"role": "system", "content": system},
            {"role": "user", "content": f"Objective:\n{objective}\n\nPersistent context:\n{context}"},
        ], timeout=120)
        text = str(result.get("content") or "").strip()
        try:
            return json.loads(text)
        except Exception:
            return {"objective": objective, "raw_plan": text,
                    "warning": "Model did not return valid JSON."}


_engine = IntelligenceEngine()


def engine() -> IntelligenceEngine:
    return _engine
