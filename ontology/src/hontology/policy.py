"""Who may run which action where, as data.

Cedar-style: a request is denied unless a permit rule matches, and any matching forbid
rule wins over every permit. Rules are plain dictionaries so a reviewer can read them
in one place; this is not the Cedar engine.
"""

from __future__ import annotations

ROLES = ("agent", "owner", "reviewer")

RULES: list[dict] = [
    {"effect": "permit", "roles": ["agent", "owner"], "actions": ["*"], "where": "branch",
     "why": "Agents and the owner stage actions on a branch."},
    {"effect": "forbid", "roles": ["*"], "actions": ["*"], "except": ["merge"], "where": "main",
     "why": "Nothing writes to main directly; main changes only by merging a branch."},
    {"effect": "forbid", "roles": ["agent", "reviewer"], "actions": ["approve_post"], "where": "*",
     "why": "Only the owner approves a post for publication. Publishing itself is never an action here."},
    {"effect": "permit", "roles": ["owner", "reviewer"], "actions": ["merge"], "where": "main",
     "why": "A branch merges into main after review."},
]


def _hit(rule: dict, role: str, action: str, where: str) -> bool:
    return ((role in rule["roles"] or "*" in rule["roles"])
            and (action in rule["actions"] or "*" in rule["actions"])
            and action not in rule.get("except", [])
            and rule["where"] in (where, "*"))


def decide(role: str, action: str, where: str) -> tuple[bool, str]:
    """where is "branch" or "main". Returns (allowed, reason)."""
    if role not in ROLES:
        return False, f"unknown role {role!r}"
    for rule in RULES:
        if rule["effect"] == "forbid" and _hit(rule, role, action, where):
            return False, rule["why"]
    for rule in RULES:
        if rule["effect"] == "permit" and _hit(rule, role, action, where):
            return True, rule["why"]
    return False, "no rule permits it"
