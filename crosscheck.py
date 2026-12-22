"""Evaluate binary claims against explicitly grouped observations."""
import argparse
import json
from pathlib import Path
import sys


def check(record, minimum=2):
    if type(minimum) is not int or minimum < 1:
        raise ValueError("minimum must be positive")
    if type(record) is not dict or set(record) != {"id", "claim", "observations"}:
        raise ValueError("expected id, claim, observations")
    if not all(isinstance(record[k], str) and record[k].strip() for k in ("id", "claim")):
        raise ValueError("claim and id must be nonempty strings")
    if type(record["observations"]) is not list:
        raise ValueError("expected a list of observations")
    seen = set()
    roots = {True: set(), False: set()}
    unavailable = []
    for obs in record["observations"]:
        if type(obs) is not dict or set(obs) != {"source", "root", "supports"}:
            raise ValueError("malformed observation")
        source, root, vote = obs["source"], obs["root"], obs["supports"]
        if not all(isinstance(s, str) and s.strip() == s and s for s in (source, root)):
            raise ValueError("use nonempty, trimmed identifiers")
        if source in seen:
            raise ValueError("duplicate source")
        seen.add(source)
        if vote is None:
            unavailable.append(source)
        elif type(vote) is bool:
            roots[vote].add(root)
        else:
            raise ValueError("supports must be true, false or null")
    positive, negative = roots[True], roots[False]
    if positive and negative:
        status = "CONFLICT"
    elif len(positive) >= minimum:
        status = "SUPPORTED"
    elif len(negative) >= minimum:
        status = "REFUTED"
    else:
        status = "INSUFFICIENT"
    return {"id": record["id"], "status": status, "for": sorted(positive),
            "against": sorted(negative), "missing": sorted(unavailable)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--minimum", type=int, default=2)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data, list) or not data:
            raise ValueError("expected a nonempty array")
        results = [check(row, args.minimum) for row in data]
        if len(results) != len({r["id"] for r in results}):
            raise ValueError("duplicate claim ID")
        print(json.dumps(results, indent=2))
    except (OSError, ValueError) as exc:
        print(f"crosscheck: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
