#!/usr/bin/env python3
"""Deterministic anomaly-candidate generator for RetroSpec.

Usage: anomaly_scan.py scan [--inventory F] [--units F] [--catalog F]
                             [--stack auto|c1,c2] [--out F]

Turns the recall-hard "find anomalies" into the precision task "judge these
candidates". For each defect/security class in the pattern catalog
(references/anomaly-patterns.json, whose IDs mirror anomaly-checklist.md) it
scans the source universe (exactly the files in inventory.json) and emits
CANDIDATE sites (file:line + snippet). It NEVER decides: every candidate is
for the model to confirm (glyph + anchor) or dismiss (with a reason).

High recall, low precision on purpose - the scanner casts a wide net. Output
is EXHAUSTIVE (no triage cap): each class carries its full candidate list
plus by-strength / by-unit distributions, so triage depth is decided AFTER
the scan, informed by the real volume. `graph` and `manual` classes are
recorded honestly (query to run / must-hunt) - never silently dropped.

Engine: ripgrep (`rg`) as a fast file pre-filter when on PATH, else pure
Python `re`. Both give identical candidates; `rg` only speeds file selection.
Zero third-party dependencies (catalog is JSON, not YAML).
"""
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip", ".jar",
    ".class", ".exe", ".dll", ".so", ".dylib", ".bin", ".woff", ".woff2",
}
SNIPPET_MAX = 200
SAFETY_CEILING = 5000  # per (pattern, file) runaway guard, NOT a triage cap
RG = shutil.which("rg")


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"anomaly-scan: cannot read {path}: {e}", file=sys.stderr)
        return None


def read_text(path: Path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def chunks(seq, n):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def rg_prefilter(pattern, files):
    """Files that contain >=1 match, via ripgrep. None => fall back to re."""
    hits = set()
    for chunk in chunks(files, 400):
        try:
            p = subprocess.run(
                ["rg", "-l", "-U", "--no-ignore", "--no-messages", "-e", pattern,
                 "--", *chunk],
                capture_output=True, text=True,
            )
        except OSError:
            return None
        if p.returncode == 2:  # rg usage/regex error -> let re handle it
            return None
        hits.update(line.strip() for line in p.stdout.splitlines() if line.strip())
    return hits


def extract(pattern, files, truncations):
    """Precise (file, line, snippet) hits via Python re over the given files."""
    try:
        rx = re.compile(pattern, re.MULTILINE)
    except re.error as e:
        print(f"anomaly-scan: bad pattern {pattern!r}: {e}", file=sys.stderr)
        return []
    out = []
    for f in files:
        text = read_text(Path(f))
        if text is None:
            continue
        n = 0
        for m in rx.finditer(text):
            start = m.start()
            line = text.count("\n", 0, start) + 1
            ls = text.rfind("\n", 0, start) + 1
            le = text.find("\n", start)
            le = len(text) if le < 0 else le
            out.append((f, line, text[ls:le].strip()[:SNIPPET_MAX]))
            n += 1
            if n >= SAFETY_CEILING:
                truncations[0] += 1
                break
    return out


def scan_pattern(pattern, files, truncations):
    targets = files
    if RG:
        pre = rg_prefilter(pattern, files)
        if pre is not None:
            targets = [f for f in files if f in pre]
    return extract(pattern, targets, truncations)


def resolve_stacks(arg, present_exts, stacks_map):
    if arg and arg != "auto":
        return [s.strip() for s in arg.split(",") if s.strip()]
    return sorted(
        s for s, exts in stacks_map.items()
        if any(e in present_exts for e in exts)
    )


def scan(argv):
    opt = {"--inventory": "retrospec/ledger/inventory.json",
           "--units": "retrospec/ledger/units.json",
           "--catalog": str(Path(__file__).resolve().parent.parent.parent
                            / "references" / "anomaly-patterns.json"),
           "--stack": "auto",
           "--out": "retrospec/ledger/anomaly-candidates.json"}
    i = 0
    while i < len(argv):
        if argv[i] in opt:
            opt[argv[i]] = argv[i + 1]
            i += 2
        else:
            print(__doc__, file=sys.stderr)
            return 2

    inv = load_json(Path(opt["--inventory"]))
    if not inv or "files" not in inv:
        print("anomaly-scan: inventory.json missing or empty (run init first)",
              file=sys.stderr)
        return 1
    catalog = load_json(Path(opt["--catalog"]))
    if not catalog:
        return 1

    # Source universe = exactly inventory's non-binary files.
    universe = [f["path"] for f in inv["files"]
                if f.get("ext", "").lower() not in BINARY_EXTS]
    present_exts = {f.get("ext", "").lower() for f in inv["files"]}
    stacks_map = catalog.get("stacks", {})
    stack_profile = resolve_stacks(opt["--stack"], present_exts, stacks_map)

    ext_by_file = {f["path"]: f.get("ext", "").lower() for f in inv["files"]}

    def files_for_stack(stack):
        exts = set(stacks_map.get(stack, []))
        return [f for f in universe if ext_by_file.get(f) in exts]

    # file -> unit
    udata = load_json(Path(opt["--units"])) or {}
    unit_of = {}
    for unit in udata.get("units", []):
        name = unit.get("name") or unit.get("id") or "?"
        for f in unit.get("files", []):
            unit_of[f] = name

    out_classes = {}
    totals = {"candidates": 0, "classes_scanned": 0, "classes_manual": 0,
              "classes_graph_pending": 0, "classes_not_scanned": 0}
    truncations = [0]

    for cid, spec in catalog.get("classes", {}).items():
        scan_kind = spec.get("scan", "manual")
        entry = {"title": spec.get("title", ""), "scan": scan_kind,
                 "strength": spec.get("strength")}

        if scan_kind == "manual":
            entry["coverage"] = "manual"
            entry["reason"] = spec.get("reason", "")
            totals["classes_manual"] += 1
            out_classes[cid] = entry
            continue

        if "graph" in scan_kind and spec.get("graph_query"):
            entry["graph_query"] = spec["graph_query"]
            entry["graph_coverage"] = "pending (host runs the substrate lens)"
            totals["classes_graph_pending"] += 1

        candidates, seen = [], set()
        patterns = spec.get("patterns", {})
        pattern_jobs = []  # (pattern, files, stack_label)
        for pat in patterns.get("_default", []):
            pattern_jobs.append((pat, universe, "_default"))
        for stack in stack_profile:
            for pat in patterns.get(stack, []):
                pattern_jobs.append((pat, files_for_stack(stack), stack))

        if not pattern_jobs and "grep" in scan_kind:
            entry["coverage"] = "not_scanned"
            entry["reason"] = "no grep pattern for the detected stacks"
            totals["classes_not_scanned"] += 1
            out_classes[cid] = entry
            continue

        for pat, files, stack_label in pattern_jobs:
            for f, line, snippet in scan_pattern(pat, files, truncations):
                key = (f, line, pat)
                if key in seen:
                    continue
                seen.add(key)
                candidates.append({
                    "file": f, "line": line, "unit": unit_of.get(f, "_unassigned"),
                    "pattern": pat, "snippet": snippet,
                    "strength": spec.get("strength", "medium"), "stack": stack_label,
                })

        by_strength, by_unit = {}, {}
        for c in candidates:
            by_strength[c["strength"]] = by_strength.get(c["strength"], 0) + 1
            by_unit[c["unit"]] = by_unit.get(c["unit"], 0) + 1
        entry["coverage"] = "scanned"
        entry["candidates"] = candidates
        entry["counts"] = {"total": len(candidates), "by_strength": by_strength,
                           "by_unit": by_unit}
        totals["candidates"] += len(candidates)
        totals["classes_scanned"] += 1
        out_classes[cid] = entry

    totals["safety_truncations"] = truncations[0]
    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "engine": "rg+re" if RG else "re",
        "stack_profile": stack_profile,
        "catalog_version": catalog.get("version"),
        "source_universe": {"files": len(inv["files"]), "scanned_files": len(universe)},
        "classes": out_classes,
        "totals": totals,
    }
    out = Path(opt["--out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"anomaly-scan ({result['engine']}): {totals['candidates']} candidates, "
          f"{totals['classes_scanned']} scanned / {totals['classes_graph_pending']} graph "
          f"/ {totals['classes_manual']} manual / {totals['classes_not_scanned']} not-scanned"
          + (f" [{truncations[0]} safety-truncated]" if truncations[0] else ""))
    if not RG:
        print("  tip: install ripgrep (brew/apt/cargo install ripgrep) to speed large scans")
    return 0


def main():
    if len(sys.argv) < 2 or sys.argv[1] != "scan":
        print(__doc__, file=sys.stderr)
        return 2
    return scan(sys.argv[2:])


if __name__ == "__main__":
    sys.exit(main())
