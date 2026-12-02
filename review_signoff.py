"""Reviewer sign-off for the engineering conflict register (CONF-01..08).

A conflict closes only when a qualified reviewer records a disposition in
reviews.json. The software never closes a conflict by itself. Not certified
for construction use.
"""

from __future__ import annotations

import copy
import json
from datetime import date
from pathlib import Path

from conflicts import KNOWN_CONFLICTS

REVIEWS_FILE = Path(__file__).with_name("reviews.json")
REQUIRED = ("reviewer", "registration", "date", "candidate", "disposition")
DISPOSITIONS = ("accepted", "accepted_alternative", "rejected")


class ReviewError(ValueError):
    pass


def validate(entry: dict, conflict: dict) -> None:
    missing = [key for key in REQUIRED
               if not isinstance(entry.get(key), str) or not entry[key].strip()]
    if missing:
        raise ReviewError(f"{conflict['id']}: missing {', '.join(missing)}")
    if entry["disposition"] not in DISPOSITIONS:
        raise ReviewError(f"{conflict['id']}: disposition must be one of {DISPOSITIONS}")
    if entry["disposition"] == "accepted_alternative":
        choice = entry.get("alternative")
        if choice not in conflict["alternatives"]:
            raise ReviewError(f"{conflict['id']}: alternative must match a listed alternative")
    try:
        date.fromisoformat(entry["date"])
    except ValueError as exc:
        raise ReviewError(f"{conflict['id']}: date must be YYYY-MM-DD") from exc


def load_reviews(path: Path = REVIEWS_FILE) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def reviewed_register(reviews: dict | None = None) -> list[dict]:
    """Return the register with reviewer dispositions applied (copies; source untouched)."""
    reviews = load_reviews() if reviews is None else reviews
    known = {c["id"] for c in KNOWN_CONFLICTS}
    unknown = set(reviews) - known
    if unknown:
        raise ReviewError(f"unknown conflict ids: {sorted(unknown)}")
    out = []
    for conflict in KNOWN_CONFLICTS:
        item = copy.deepcopy(conflict)
        entry = reviews.get(item["id"])
        if entry:
            validate(entry, item)
            item["review"] = dict(entry)
            if entry["disposition"] == "rejected":
                item["status"] = "open"
                item["decision_status"] = "rejected_by_reviewer"
            else:
                item["status"] = "closed"
                item["decision_status"] = "reviewed"
                if entry["disposition"] == "accepted_alternative":
                    item["decision"] = entry["alternative"]
        out.append(item)
    return out


def release_state(reviews: dict | None = None, candidate: str | None = None) -> dict:
    register = reviewed_register(reviews)
    stale = [c["id"] for c in register
             if candidate and c.get("review") and c["review"]["candidate"] != candidate]
    open_ids = [c["id"] for c in register if c["status"] != "closed" or c["id"] in stale]
    return {
        "closed": len(register) - len(open_ids),
        "total": len(register),
        "open": open_ids,
        "stale_reviews": stale,
        "all_conflicts_closed": bool(candidate) and not open_ids,
        "construction_ready": False,
    }


def shear_verdict(tau_v: float, tau_c: float) -> str:
    """CONF-05: computed wording that replaces the fixed legacy D65 text."""
    if tau_v <= 0 or tau_c <= 0:
        raise ValueError("shear stresses must be positive")
    if tau_v < tau_c:
        return (f"Tc = {tau_c:.3f} N/mm² > actual shear stress {tau_v:.3f} N/mm², "
                "hence shear reinforcement is not required")
    return (f"Tc = {tau_c:.3f} N/mm² ≤ actual shear stress {tau_v:.3f} N/mm², "
            "hence shear reinforcement should be provided")


def reconcile_totals(items: list[float], stated_totals: dict[str, float],
                     tolerance: float = 0.01) -> dict:
    """CONF-07: compare line-item sum with each stated total (same units)."""
    computed = round(sum(items), 2)
    return {
        "computed": computed,
        "matches": {name: abs(value - computed) <= tolerance
                    for name, value in stated_totals.items()},
        "differences": {name: round(value - computed, 2)
                        for name, value in stated_totals.items()},
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, help="Commit ID or package SHA-256 under review")
    args = parser.parse_args()
    print(json.dumps(release_state(candidate=args.candidate), indent=2))
