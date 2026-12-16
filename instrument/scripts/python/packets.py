#!/usr/bin/env python3
"""Deterministic session-budget packet planner for excavation.

Units are semantic (decided by survey); packets are budget. This script
bin-packs each unit's files into work packets whose estimated source tokens
fit the per-session context budget, so no excavation subagent overflows its
context. Estimates come from retrospec/ledger/inventory.json (size in bytes
/ 4) - the LLM never measures.

Usage:
  packets.py plan [--budget N] [--overhead N] [--unit NAME ...] [--out FILE]
      Write the packet plan (default: retrospec/ledger/packets.json) and
      print a per-unit summary.
        --budget    whole-session token target
                    (config analysis.session_budget_tokens, default 150000)
        --overhead  reserve for everything that is not source reading:
                    host system prompt, briefs, tool chatter, written
                    artifacts, reasoning
                    (config analysis.session_overhead_tokens, default 90000)
      Packet capacity = budget - overhead. A single file larger than the
      capacity becomes its own packet, flagged "windowed" (read it with the
      windowed protocol in references/excavation-protocol.md).
  packets.py check [FILE]
      Re-validate a (possibly rebalanced) plan against units.json and
      inventory.json: every unit file in exactly one packet of its unit, no
      ghost files, every packet within the capacity stored in the plan
      (single-file windowed packets exempt).
  packets.py judge [--budget N] [--overhead N] [--out FILE]
      Group the interpret anomaly-judging work by UNIT so the fan-out pays the
      per-session overhead once per unit instead of once per (unit x class).
      Reads retrospec/ledger/anomaly-candidates.json (the deterministic
      recall floor) + units.json + inventory.json and writes a judge plan
      (default retrospec/ledger/judge-plan.json): for each unit, its scanned
      anomaly classes bin-packed into judge-packets whose union of candidate
      files fits the session budget - never merging two units (the narrow,
      single-unit context is what small models judge well). One worker judges
      one judge-packet's classes. Prints workers-saved vs the per-class shape.

Exit code 0 = pass, 1 = violations found, 2 = usage/missing input.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint  # noqa: E402  (same-directory sibling, no package)
from lint import ensure_project_root  # noqa: E402

FALLBACK_BUDGET = 150_000
FALLBACK_OVERHEAD = 90_000
DEFAULT_OUT = "retrospec/ledger/packets.json"
BYTES_PER_TOKEN = 4


def budget_defaults():
    """Config first, hardcoded fallback second - CLI flags still win.

    These two numbers are the whole point of the planner, and until now they
    were constants: the config keys existed, the template described them as
    what "drives the excavate packet plan", this script's own usage text and
    its capacity error named them - and nothing read them. Every plan was
    plotted at 150k/90k whatever the config said, which is exactly wrong for
    the case the keys exist to serve: a small local model whose context is a
    fraction of a frontier host's, silently handed packets it cannot hold.
    """
    cfg = lint.load_config()
    return (lint.cfg_int(cfg, "analysis.session_budget_tokens", FALLBACK_BUDGET),
            lint.cfg_int(cfg, "analysis.session_overhead_tokens", FALLBACK_OVERHEAD))


def load_ledgers():
    inv = Path("retrospec/ledger/inventory.json")
    units = Path("retrospec/ledger/units.json")
    if not inv.is_file() or not units.is_file():
        print("packets: missing retrospec/ledger/inventory.json or units.json",
              file=sys.stderr)
        return None, None
    sizes = {f["path"]: f["size"]
             for f in json.loads(inv.read_text(encoding="utf-8"))["files"]}
    return sizes, json.loads(units.read_text(encoding="utf-8"))


def est_tokens(sizes, path, warnings):
    if path in sizes:
        return sizes[path] // BYTES_PER_TOKEN
    p = Path(path)
    if p.is_file():
        warnings.append(f"{path}: not in inventory, estimated from filesystem")
        return p.stat().st_size // BYTES_PER_TOKEN
    warnings.append(f"{path}: not in inventory and not on disk, estimated 0")
    return 0


def pack_unit(unit, sizes, capacity, warnings):
    """First-fit decreasing, deterministic (ties broken by path)."""
    files = sorted(unit.get("files", []),
                   key=lambda p: (-est_tokens(sizes, p, []), p))
    critical = set(unit.get("critical_paths", []))
    bins = []
    for path in files:
        tokens = est_tokens(sizes, path, warnings)
        if tokens > capacity:
            bins.append({"files": [path], "est_source_tokens": tokens,
                         "windowed": [path]})
            continue
        for b in bins:
            if not b["windowed"] and b["est_source_tokens"] + tokens <= capacity:
                b["files"].append(path)
                b["est_source_tokens"] += tokens
                break
        else:
            bins.append({"files": [path], "est_source_tokens": tokens,
                         "windowed": []})
    packets = []
    for i, b in enumerate(bins, 1):
        packets.append({
            "id": f"{unit['name']}.p{i}",
            "files": sorted(b["files"]),
            "est_source_tokens": b["est_source_tokens"],
            "critical": sorted(critical & set(b["files"])),
            "windowed": b["windowed"],
        })
    return packets


def plan(args):
    budget, overhead = budget_defaults()
    out, only = DEFAULT_OUT, []
    it = iter(args)
    for a in it:
        if a == "--budget":
            budget = int(next(it))
        elif a == "--overhead":
            overhead = int(next(it))
        elif a == "--out":
            out = next(it)
        elif a == "--unit":
            only.append(next(it))
        else:
            print(f"packets plan: unknown argument '{a}'", file=sys.stderr)
            return 2
    capacity = budget - overhead
    if capacity <= 0:
        print(f"packets plan: budget ({budget}) minus overhead ({overhead}) "
              "leaves no room for source. Fix the config "
              "(analysis.session_budget_tokens / session_overhead_tokens).",
              file=sys.stderr)
        return 2
    if capacity < 20_000:
        print(f"packets plan: WARNING capacity {capacity} tokens is very "
              "small; expect many packets and windowed reads")

    sizes, udata = load_ledgers()
    if sizes is None:
        return 2
    warnings, result_units = [], []
    for unit in udata.get("units", []):
        if only and unit["name"] not in only:
            continue
        packets = pack_unit(unit, sizes, capacity, warnings)
        result_units.append({
            "name": unit["name"],
            "est_source_tokens": sum(p["est_source_tokens"] for p in packets),
            "packets": packets,
        })
    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "session_budget_tokens": budget,
        "session_overhead_tokens": overhead,
        "packet_capacity_tokens": capacity,
        "units": result_units,
    }
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False),
                        encoding="utf-8")

    for w in warnings:
        print(f"  WARN {w}")
    print(f"{'unit':<34} {'files':>5} {'est.src':>9} {'packets':>7} windowed")
    for u in result_units:
        nfiles = sum(len(p["files"]) for p in u["packets"])
        win = sum(len(p["windowed"]) for p in u["packets"])
        print(f"{u['name']:<34} {nfiles:>5} {u['est_source_tokens']:>8}t "
              f"{len(u['packets']):>7} {win if win else '-':>8}")
    total_packets = sum(len(u["packets"]) for u in result_units)
    print(f"packets plan: {len(result_units)} units, {total_packets} packets, "
          f"capacity {capacity} tokens/packet -> {out}")
    return 0


def check(args):
    plan_path = Path(args[0] if args else DEFAULT_OUT)
    if not plan_path.is_file():
        print(f"packets check: plan not found: {plan_path}", file=sys.stderr)
        return 2
    sizes, udata = load_ledgers()
    if sizes is None:
        return 2
    data = json.loads(plan_path.read_text(encoding="utf-8"))
    capacity = data.get("packet_capacity_tokens")
    if not isinstance(capacity, int) or capacity <= 0:
        print("packets check: plan has no valid packet_capacity_tokens",
              file=sys.stderr)
        return 2
    declared = {u["name"]: set(u.get("files", []))
                for u in udata.get("units", [])}
    errors, checked, warnings = [], 0, []
    for u in data.get("units", []):
        name = u["name"]
        if name not in declared:
            errors.append(f"{name}: unit not in units.json")
            continue
        seen = {}
        for p in u.get("packets", []):
            checked += 1
            est = sum(est_tokens(sizes, f, warnings) for f in p["files"])
            windowed = len(p["files"]) == 1 and est > capacity
            if est > capacity and not windowed:
                errors.append(f"{p['id']}: {est} tokens exceeds capacity "
                              f"{capacity} (split or rebalance)")
            for f in p["files"]:
                if f in seen:
                    errors.append(f"{name}: {f} in both {seen[f]} and {p['id']}")
                seen[f] = p["id"]
        missing = declared[name] - set(seen)
        ghost = set(seen) - declared[name]
        errors += [f"{name}: {f} in units.json but in no packet"
                   for f in sorted(missing)]
        errors += [f"{name}: {f} packed but not in the unit's files"
                   for f in sorted(ghost)]
    for w in warnings:
        print(f"  WARN {w}")
    for e in errors[:50]:
        print(f"  FAIL {e}")
    if len(errors) > 50:
        print(f"  ... and {len(errors) - 50} more")
    status = "PASS" if not errors else "FAIL"
    print(f"packets check: {status} ({checked} packets checked, "
          f"{len(errors)} violations)")
    return 0 if not errors else 1


def judge(args):
    budget, overhead = budget_defaults()
    out = "retrospec/ledger/judge-plan.json"
    it = iter(args)
    for a in it:
        if a == "--budget":
            budget = int(next(it))
        elif a == "--overhead":
            overhead = int(next(it))
        elif a == "--out":
            out = next(it)
        else:
            print(f"packets judge: unknown argument '{a}'", file=sys.stderr)
            return 2
    capacity = budget - overhead
    if capacity <= 0:
        print(f"packets judge: budget ({budget}) minus overhead ({overhead}) "
              "leaves no room for source. Fix the config.", file=sys.stderr)
        return 2
    sizes, udata = load_ledgers()
    if sizes is None:
        return 2
    cand_path = Path("retrospec/ledger/anomaly-candidates.json")
    if not cand_path.is_file():
        print("packets judge: retrospec/ledger/anomaly-candidates.json not found "
              "(run anomaly-scan first)", file=sys.stderr)
        return 2
    cand = json.loads(cand_path.read_text(encoding="utf-8"))

    # Invert the scanned candidates: unit -> class -> {files}, plus counts.
    per_unit_files, per_unit_counts = {}, {}
    for cid, entry in cand.get("classes", {}).items():
        if entry.get("coverage") != "scanned":
            continue
        for c in entry.get("candidates", []):
            unit = c.get("unit", "_unassigned")
            per_unit_files.setdefault(unit, {}).setdefault(cid, set())
            if c.get("file"):
                per_unit_files[unit][cid].add(c["file"])
            per_unit_counts.setdefault(unit, {})
            per_unit_counts[unit][cid] = per_unit_counts[unit].get(cid, 0) + 1

    ordered_units = [u["name"] for u in udata.get("units", [])]
    ordered_units += [u for u in sorted(per_unit_files) if u not in ordered_units]

    warnings, result_units, total_packets, total_class_tasks = [], [], 0, 0
    for unit in ordered_units:
        classes = per_unit_files.get(unit)
        if not classes:
            continue
        # First-fit decreasing over classes; a bin's cost is the union of its
        # classes' candidate files (classes share files - grouping is the win).
        def class_tokens(cid):
            return sum(est_tokens(sizes, f, []) for f in classes[cid])
        ordered = sorted(classes, key=lambda cid: (-class_tokens(cid), cid))
        bins = []
        for cid in ordered:
            total_class_tasks += 1
            cfiles = classes[cid]
            for b in bins:
                if b["windowed"]:
                    continue
                union = b["files"] | cfiles
                est = sum(est_tokens(sizes, f, warnings) for f in union)
                if est <= capacity:
                    b["classes"].append(cid)
                    b["files"], b["est"] = union, est
                    break
            else:
                est = sum(est_tokens(sizes, f, warnings) for f in cfiles)
                windowed = sorted(f for f in cfiles
                                  if est_tokens(sizes, f, []) > capacity)
                bins.append({"classes": [cid], "files": set(cfiles),
                             "est": est, "windowed": windowed})
        packets = []
        for i, b in enumerate(bins, 1):
            packets.append({
                "id": f"{unit}.j{i}",
                "classes": sorted(b["classes"]),
                "files": sorted(b["files"]),
                "candidate_count": sum(per_unit_counts[unit][cid]
                                       for cid in b["classes"]),
                "est_source_tokens": b["est"],
                "windowed": b["windowed"],
            })
        total_packets += len(packets)
        result_units.append({
            "name": unit,
            "classes": len(classes),
            "candidate_count": sum(per_unit_counts[unit].values()),
            "est_source_tokens": sum(p["est_source_tokens"] for p in packets),
            "judge_packets": packets,
        })

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "session_budget_tokens": budget,
        "session_overhead_tokens": overhead,
        "packet_capacity_tokens": capacity,
        "grouping": "unit",
        "unit_x_class_tasks": total_class_tasks,
        "judge_packets": total_packets,
        "units": result_units,
    }
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False),
                        encoding="utf-8")

    for w in dict.fromkeys(warnings):
        print(f"  WARN {w}")
    print(f"{'unit':<34} {'classes':>7} {'cand':>6} {'est.src':>9} {'workers':>7}")
    for u in result_units:
        print(f"{u['name']:<34} {u['classes']:>7} {u['candidate_count']:>6} "
              f"{u['est_source_tokens']:>8}t {len(u['judge_packets']):>7}")
    saved = total_class_tasks - total_packets
    print(f"packets judge: grouping by unit -> {total_packets} judge-packets "
          f"(vs {total_class_tasks} unit x class tasks, {saved} fewer workers), "
          f"capacity {capacity} tokens/packet -> {out}")
    return 0


def main():
    ensure_project_root()
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "plan":
        return plan(args)
    if cmd == "check":
        return check(args)
    if cmd == "judge":
        return judge(args)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
