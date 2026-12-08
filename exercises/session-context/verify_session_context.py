"""DRIFT by MINDS — reproducible, synthetic session-context exercise.

Scope: associate eligible source records with a scheduled session and check
their timing, availability and reuse. Input eligibility and collection windows
are supplied. No questionnaire scoring, alerts or production software are used.

Run: python verify_session_context.py
"""

import argparse
import difflib
import json
from datetime import date, datetime, timedelta
from pathlib import Path


HERE = Path(__file__).resolve().parent
INSTRUMENTS = ("BRUMS", "RESTQ-Sport-36", "ACSI-28BR", "GSE-10", "PMCSQ-2BR", "CBSS")


def source_for_session(records, instrument, session_id, start):
    candidates = [
        record for record in records
        if record["instrument"] == instrument
        and record["eligible"]
        and datetime.fromisoformat(record["collected"]) <= start
        and (instrument != "BRUMS" or record["session"] == session_id)
    ]
    if not candidates:
        return None, "no_eligible_source"

    latest = max(candidates, key=lambda r: datetime.fromisoformat(r["collected"]))
    if instrument == "BRUMS":
        return latest, "session_specific"
    if start > datetime.fromisoformat(latest["next_closes"]):
        return None, "expired"
    if start >= datetime.fromisoformat(latest["next_opens"]):
        return latest, "current_next_window_open"
    return latest, "current"


def run_exercise(fixture):
    sessions = {}
    used = {instrument: set() for instrument in INSTRUMENTS}
    days = {}
    day = date.fromisoformat(fixture["period_start"])
    end = date.fromisoformat(fixture["period_end"])
    while day <= end:
        days[day.isoformat()] = {"scheduled_sessions": 0, "sessions_without_eligible_brums": 0}
        day += timedelta(days=1)

    for session in fixture["sessions"]:
        session_id = session["id"]
        start = datetime.fromisoformat(session["start"])
        sources, statuses = [], []
        weekly_balance = None
        for instrument in INSTRUMENTS:
            source, status = source_for_session(fixture["responses"], instrument, session_id, start)
            statuses.append(status)
            sources.append(source["id"] if source else None)
            if source:
                used[instrument].add(source["id"])
                if instrument == "RESTQ-Sport-36":
                    weekly_balance = source["weekly_balance"]
        sessions[session_id] = {
            "eligible_source_ids": sources, "status": statuses, "weekly_balance": weekly_balance
        }
        daily = days[start.date().isoformat()]
        daily["scheduled_sessions"] += 1
        if sources[0] is None:
            daily["sessions_without_eligible_brums"] += 1

    return {
        "component_order": list(INSTRUMENTS),
        "sessions": sessions,
        "days": days,
        "distinct_eligible_sources_used": [len(used[instrument]) for instrument in INSTRUMENTS]
    }


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=HERE / "session_context_inputs.json")
    parser.add_argument("--expected", type=Path, default=HERE / "session_context_expected.json")
    parser.add_argument("--json", action="store_true", help="Print all calculated fields.")
    args = parser.parse_args()
    actual = run_exercise(read_json(args.inputs))
    expected = read_json(args.expected)
    if actual != expected:
        reference = json.dumps(expected, sort_keys=True, indent=2).splitlines()
        observed = json.dumps(actual, sort_keys=True, indent=2).splitlines()
        print("\n".join(difflib.unified_diff(reference, observed, "expected", "actual", lineterm="")))
        return 1
    if args.json:
        print(json.dumps(actual, ensure_ascii=False, indent=2))
    else:
        for session_id, result in actual["sessions"].items():
            ids = ", ".join(source or "-" for source in result["eligible_source_ids"])
            balance = json.dumps(result["weekly_balance"])
            print(f"{session_id}: [{ids}] | RESTQ: {result['status'][1]} | weekly_balance: {balance}")
        for day, summary in actual["days"].items():
            print(f"{day}: {summary['scheduled_sessions']} sessions; "
                  f"{summary['sessions_without_eligible_brums']} without eligible BRUMS")
        print("Distinct eligible sources used:", actual["distinct_eligible_sources_used"])
        print("PASS: calculated results match the expected synthetic exercise.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
