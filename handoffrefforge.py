"""Local-first project analysis and CLI."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "HandoffRefForge"
TAGLINE = "Validate a machine-readable handoff against declared artifact producers."


def analyze(data, base_dir):
    def string(x):
        if not isinstance(x, str) or not x:
            raise ValueError("invalid identifier")
        return x

    def unique(key, field):
        out = {}
        for r in rows(data, key):
            k = string(r[field])
            if k in out:
                raise ValueError("duplicate " + key)
            out[k] = r
        return out

    runs = unique("runs", "id")
    arts = unique("artifacts", "id")
    req = unique("required", "slot")
    bound = unique("bindings", "slot")
    if not req:
        raise ValueError("need required slots")
    for r in runs.values():
        if r["status"] not in ("completed", "failed", "running"):
            raise ValueError("invalid run status")
    for r in arts.values():
        for f in ("version", "kind", "run"):
            string(r[f])
    errors = []
    resolved = []
    for k, r in sorted(req.items()):
        kind = string(r["kind"])
        if k not in bound:
            errors.append({"slot": k, "reason": "unbound"})
            continue
        b = bound[k]
        aid = string(b["artifact"])
        v = string(b["version"])
        a = arts.get(aid)
        if a is None:
            reason = "unknown_artifact"
        elif a["version"] != v:
            reason = "version_mismatch"
        elif a["kind"] != kind:
            reason = "kind_mismatch"
        elif a["run"] not in runs:
            reason = "unknown_producer"
        elif runs[a["run"]]["status"] != "completed":
            reason = "producer_not_complete"
        else:
            reason = None
        if reason:
            errors.append({"slot": k, "artifact": aid, "reason": reason})
        else:
            resolved.append({"slot": k, "artifact": aid, "version": v, "run": a["run"]})
    for k in sorted(bound.keys() - req.keys()):
        errors.append({"slot": k, "reason": "unexpected_binding"})
    return report(
        not errors,
        {"required_slots": len(req), "resolved": len(resolved), "violations": len(errors)},
        {"resolved": resolved, "violations": errors},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
