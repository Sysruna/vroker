# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

VALID_MODES = {"paid", "volunteer", "credit"}
ID_RE = re.compile(r"^[a-z0-9-]+$")


def validate_task_manifest(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if data.get("spec_version") != "0.1.0-alpha":
        errors.append("spec_version must be '0.1.0-alpha'")

    task_id = data.get("task_id", "")
    if not isinstance(task_id, str) or not ID_RE.match(task_id):
        errors.append(f"Invalid task_id: {task_id!r}")

    settlement = data.get("settlement")
    if not isinstance(settlement, dict):
        errors.append("Missing settlement object")
        return errors

    mode = settlement.get("mode")
    cap = settlement.get("budget_cap")
    currency = settlement.get("currency")

    if mode not in VALID_MODES:
        errors.append(f"Unsupported settlement.mode: {mode!r}")
    if not isinstance(cap, int) or cap < 0:
        errors.append("settlement.budget_cap must be a non-negative integer")
    elif mode == "volunteer" and cap != 0:
        errors.append("volunteer mode requires budget_cap == 0")
    elif mode in {"paid", "credit"} and cap <= 0:
        errors.append(f"{mode} mode requires budget_cap > 0")

    if mode == "volunteer" and currency != "NONE":
        errors.append("volunteer mode requires currency == 'NONE'")
    if mode == "credit" and currency != "CREDIT":
        errors.append("credit mode requires currency == 'CREDIT'")

    milestones = data.get("milestones")
    if not isinstance(milestones, list) or not milestones:
        errors.append("milestones must be a non-empty list")
        return errors

    total_pct = 0
    seen_ids: set[str] = set()
    for m in milestones:
        mid = m.get("id", "")
        if not mid or mid in seen_ids:
            errors.append(f"Duplicate or empty milestone id: {mid!r}")
        seen_ids.add(mid)
        w = m.get("weight_pct", 0)
        if not isinstance(w, int) or not (1 <= w <= 100):
            errors.append(f"Milestone {mid!r} weight_pct must be 1..100")
        else:
            total_pct += w
        if not m.get("verification_cmd"):
            errors.append(f"Milestone {mid!r} missing verification_cmd")

    if total_pct != 100:
        errors.append(f"Milestone weight_pct sum must equal 100, got {total_pct}")

    return errors


def validate_examples_dir(examples_dir: Path) -> tuple[int, list[str]]:
    all_errors: list[str] = []
    files = sorted(examples_dir.glob("*.json"))
    if not files:
        return 0, ["No example JSON files found"]
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        for err in validate_task_manifest(data):
            all_errors.append(f"{f.name}: {err}")
    return len(files), all_errors
