#!/usr/bin/env python3
"""Gate-aware checkpoint: the ONLY writer of retrospec/state.json phase status.

Usage:
  checkpoint.py PHASE [MESSAGE] [--state PATH] [--dry-run]

A phase is not complete because the agent remembers finishing it. It is
complete because the deterministic gate for that phase passes and a commit
exists. So this script, not the agent, decides and records it:

  1. NORMALISE - recompute every derived counter in state.json from
     claims.json, and demote any phase whose `completed` rests on a checkpoint
     that is not a real commit (observed: "verify-completed-all-steps-
     20260725" written where a sha belongs, while the phase's lints failed
     with 302 violations and the site published "Trust Level: HIGH").
  2. GATE      - run `lint.py gate PHASE`. On FAIL: record `in_progress` plus
     the failing lints and exit 1. Nothing is committed, nothing is marked
     completed, and `status`/`run` resume from exactly there.
  3. COMMIT    - stage retrospec/ + specs/ (never the analysed source) and
     commit.
  4. RECORD    - write status=completed with the REAL sha and a UTC timestamp.

Agents must never edit state.json themselves: every field this script writes
is derived, and a derived field written by hand is narration.

Exit code 0 = checkpointed, 1 = gate failed (phase left in_progress),
2 = usage/environment error.
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint  # noqa: E402  (same-directory sibling, no package)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def git(*argv):
    return subprocess.run(["git", *argv], capture_output=True, text=True)


def in_git_repo():
    try:
        return git("rev-parse", "--git-dir").returncode == 0
    except OSError:
        return False


def load_state(path):
    if not path.is_file():
        return {"version": 1, "phases": {}}
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"checkpoint: {path} is not valid JSON ({e}) - refusing to "
              "overwrite it; repair or delete it first", file=sys.stderr)
        sys.exit(2)
    state.setdefault("phases", {})
    return state


def save_state(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def normalise(state, corrections):
    """Replace hand-written derived values with recomputed ones. Every change
    is reported: a silent correction would hide the same failure it fixes."""
    claims = lint.load_claims()
    if claims is not None:
        truth = lint.recount_claims(claims)
        found = []
        lint._walk_counters(state, found)
        for where, key, value in found:
            expected = truth.get(key)
            if expected is None:
                corrections.append(f"{where}: dropped '{key}' (not a recomputable counter)")
                _unset(state, where)
            elif expected != value:
                corrections.append(f"{where}: {value} -> {expected} (ledger recount)")
                _set(state, where, expected)
        state["ledger"] = {"claims": truth, "recounted_at": now()}

    cfg = lint.load_config()
    want_sha = lint.git_object_exists("HEAD") and \
        lint.cfg_bool(cfg, "output.git_checkpoints", True)
    for name, entry in state["phases"].items():
        if not isinstance(entry, dict) or entry.get("status") != "completed":
            continue
        cp = entry.get("checkpoint")
        if cp is None and not want_sha:
            continue  # this run is configured not to commit
        real = bool(isinstance(cp, str) and re.fullmatch(r"[0-9a-f]{7,40}", cp)) \
            and lint.git_object_exists(cp)
        if not real:
            entry["status"] = "in_progress"
            entry["demoted_reason"] = (
                f"checkpoint '{cp}' is not a commit in this repository - the "
                "phase was marked completed without being checkpointed")
            entry.pop("checkpoint", None)
            corrections.append(
                f"phases.{name}: completed -> in_progress ({entry['demoted_reason']})")


def _split(where):
    """'state.phases.verify.claims_total' -> ['phases', 'verify', 'claims_total']
    (list indices arrive as 'state.batches[2].claims_total')."""
    return [p for p in where.replace("[", ".").replace("]", "").split(".")[1:] if p]


def _resolve(state, parts):
    node = state
    for p in parts:
        node = node[int(p)] if isinstance(node, list) else node[p]
    return node


def _set(state, where, value):
    parts = _split(where)
    node = _resolve(state, parts[:-1])
    key = parts[-1]
    if isinstance(node, list):
        node[int(key)] = value
    else:
        node[key] = value


def _unset(state, where):
    parts = _split(where)
    node = _resolve(state, parts[:-1])
    if isinstance(node, dict):
        node.pop(parts[-1], None)


def main(argv):
    argv = list(argv)
    state_path = Path("retrospec/state.json")
    if "--state" in argv:
        i = argv.index("--state")
        if i + 1 >= len(argv):
            print("checkpoint: --state needs a path", file=sys.stderr)
            return 2
        state_path = Path(argv[i + 1])
        del argv[i:i + 2]
    flags = {a for a in argv if a.startswith("--")}
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__, file=sys.stderr)
        return 2
    phase, message = args[0], (args[1] if len(args) > 1 else "checkpoint")

    cfg = lint.load_config()
    if lint.gate_steps(phase, cfg) is None:
        print(f"checkpoint: unknown phase '{phase}' (expected one of "
              f"{', '.join(lint.PHASE_ORDER)})", file=sys.stderr)
        return 2
    dry = "--dry-run" in flags
    state = load_state(state_path)

    # 1. Normalise before gating: the gate must judge the real numbers, and a
    #    fabricated checkpoint must not block the pipeline forever - it demotes
    #    the phase so the run re-drives it.
    corrections = []
    normalise(state, corrections)
    for c in corrections:
        print(f"checkpoint: CORRECTED {c}")
    if not dry:
        save_state(state_path, state)

    # 2. Gate. The prefix rule is part of it: a phase cannot be completed over
    #    an earlier one that is not - which is also how a pre-0.5 workspace
    #    migrates, since normalise() just demoted every phase that never got a
    #    real commit. Re-checkpoint them in order; each one re-gates the
    #    artifacts already on disk, so a phase that genuinely passed costs
    #    seconds.
    unfinished = [p for p in lint.PHASE_ORDER[:lint.PHASE_ORDER.index(phase)]
                  if (state["phases"].get(p) or {}).get("status")
                  not in ("completed", "skipped")
                  and not lint.phase_disabled(p, cfg)]
    rc = lint.run_gate(phase)
    if unfinished:
        print(f"--- gate {phase}: prefix")
        print(f"  FAIL earlier phase(s) not completed: {', '.join(unfinished)} - "
              f"checkpoint them first ({' then '.join(unfinished)})")
        rc = 1
    entry = state["phases"].setdefault(phase, {})

    # An intermediate checkpoint (one unit of a multi-unit phase) commits work
    # WITHOUT completing the phase. Explicit via --progress, and automatic
    # while the phase still declares a remainder - so a per-unit commit can
    # never leave the phase looking finished after its first unit.
    remainder = [k for k in ("units_remaining", "lenses_remaining", "claims_remaining")
                 if entry.get(k)]
    progress = "--progress" in flags or bool(remainder)

    if rc != 0:
        entry["status"] = "in_progress"
        entry["gate"] = {"result": "fail", "checked_at": now()}
        entry.pop("checkpoint", None)
        entry.pop("completed_at", None)
        if not dry:
            save_state(state_path, state)
        print(f"checkpoint({phase}): BLOCKED - gate failed, phase left "
              "in_progress. Fix the violations above and run this again; "
              "nothing was committed and nothing was marked completed.")
        return 1

    # 3. Commit.
    sha = None
    git_checkpoints = lint.cfg_bool(cfg, "output.git_checkpoints", True)
    if not in_git_repo():
        print("checkpoint: not a git repository - recording without a commit")
    elif not git_checkpoints:
        print("checkpoint: output.git_checkpoints is false - recording without a commit")
    elif dry:
        print(f"checkpoint({phase}): dry run, not committing")
    else:
        # Only the outputs, never the analysed source - and only the paths that
        # exist: `git add specs` on a run that has not reached specify yet fails
        # the whole call, staging nothing (the silent no-op this replaces).
        tracked = [p for p in (cfg.get("output.workspace") or "retrospec",
                               cfg.get("output.specs_dir") or "specs")
                   if Path(p).exists()]
        if tracked:
            add = git("add", "-A", "--", *tracked)
            if add.returncode != 0:
                print(f"checkpoint: git add failed: {add.stderr.strip()}", file=sys.stderr)
                return 2
        if git("diff", "--cached", "--quiet").returncode == 0:
            head = git("rev-parse", "HEAD")
            sha = head.stdout.strip() if head.returncode == 0 else None
            print(f"checkpoint({phase}): nothing to commit, reusing {(sha or '?')[:8]}")
        else:
            c = git("commit", "-q", "-m", f"retrospec({phase}): {message}")
            if c.returncode != 0:
                print(f"checkpoint: commit failed: {c.stderr.strip()}", file=sys.stderr)
                return 2
            sha = git("rev-parse", "HEAD").stdout.strip()
            print(f"checkpoint({phase}): {sha[:8]}")

    # 4. Record.
    entry["gate"] = {"result": "pass", "checked_at": now()}
    entry.pop("demoted_reason", None)
    if progress:
        entry["status"] = "in_progress"
        entry.pop("checkpoint", None)
        entry.pop("completed_at", None)
        why = (f"remainder: {', '.join(remainder)}" if remainder else "--progress")
        print(f"checkpoint({phase}): work committed, phase still in_progress ({why})")
        if not dry:
            save_state(state_path, state)
        return 0
    entry["status"] = "completed"
    entry["completed_at"] = now()
    if sha:
        entry["checkpoint"] = sha
    else:
        entry.pop("checkpoint", None)
    if not dry:
        save_state(state_path, state)
    print(f"checkpoint({phase}): completed (gate PASS)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
