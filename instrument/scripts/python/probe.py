#!/usr/bin/env python3
"""Measure the host's fan-out capabilities instead of asking the agent to
introspect them.

Usage:
  probe.py arm [--dir DIR]
      Generate a one-shot token and print the EXACT prompt to give one probe
      worker. Writes DIR/expected.json (default retrospec/ledger/.probe) and
      clears any stale probe left by an earlier run.
  probe.py check [--dir DIR] [--returned TOKEN] [--no-spawn]
      Decide the execution mode from EVIDENCE ON DISK, then delete the probe
      directory and record the outcome in retrospec/ledger/probe-result.json:
        - the token reached disk                   -> subagents-rw   (exit 0)
        - the worker returned it, nothing on disk  -> subagents-ro   (exit 0)
        - --no-spawn (host has no spawn primitive) -> sequential     (exit 0)
        - anything else                            -> inconclusive   (exit 3)
      Exit 3 is not a failure: it means the capability could not be measured
      and the agent must ASK THE USER, then persist the answer with `record`.
  probe.py cli --command "TEMPLATE"
      MEASURE a subscription CLI as the worker runtime, for a host whose
      subagents cannot write files. TEMPLATE is a shell command with the
      placeholders {brief} (the brief to read) and {out} (the file to write),
      e.g.  vibe -m "Follow the instructions in {brief}"  or
            claude -p "Read {brief} and do exactly what it says".
      The probe runs it for real on a throwaway brief and only records
      `cli-worker` if the token actually lands on disk.

  probe.py require-write [--for PHASE]
      GATE. Exit 0 when the recorded mode can persist worker output
      (subagents-rw or cli-worker), exit 4 otherwise with the remedy. The
      substrate's semantic passes call this: they refuse to run rather than
      silently degrade to a single context (see references/execution-model.md).

  probe.py record --mode MODE [--source user|config] [--reason TEXT]
      Persist a mode the probe could not measure (MODE: subagents-rw |
      subagents-ro | sequential | cli-worker). This is how the "ask the user"
      branch ends.
  probe.py show
      Print the recorded result (nothing recorded -> exit 1).
  probe.py clean [--dir DIR]
      Remove the probe directory (idempotent).

Why a script and not a self-assessment: "can my subagents write files?" is a
question a model answers from its own documentation, and it gets it wrong in
both directions - a read-only worker returns a confident summary while nothing
lands on disk, and a read-write host runs in the more expensive mode for a
whole pipeline. One dispatched worker settles it in seconds.

Exit codes: 0 = decided, 1 = nothing recorded (show), 2 = usage/environment,
3 = inconclusive (ask the user), 4 = the gate refuses the recorded mode.
"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint import ensure_project_root  # noqa: E402  (sibling, no package)

DEFAULT_DIR = Path("retrospec/ledger/.probe")
RESULT_PATH = Path("retrospec/ledger/probe-result.json")
MODES = ("subagents-rw", "subagents-ro", "sequential", "cli-worker")

#: Modes in which a dispatched worker can persist its own output. Anything
#: else cannot run the substrate's semantic passes: those fan out over
#: hundreds of packets, and funnelling every answer back through the
#: orchestrator's context is exactly the overflow the packet budget exists to
#: prevent.
WRITE_CAPABLE = ("subagents-rw", "cli-worker")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def flag_value(argv, name, default=None):
    if name in argv:
        i = argv.index(name)
        if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
            print(f"probe: {name} needs a value", file=sys.stderr)
            sys.exit(2)
        return argv[i + 1]
    return default


def probe_dir(argv):
    return Path(flag_value(argv, "--dir", str(DEFAULT_DIR)))


def save_result(payload):
    RESULT_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def load_result():
    """The recorded mode, or None. A corrupt file reads as absent: re-measuring
    is cheap and correct, trusting half a JSON object is not."""
    if not RESULT_PATH.is_file():
        return None
    try:
        return json.loads(RESULT_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def cmd_arm(argv):
    # A recorded mode is the answer this whole dance exists to produce. Arming
    # over one costs a worker dispatch to re-learn a fact already on disk, and
    # observed worse: a run armed the probe, could not complete the handshake,
    # and stalled the phase - with `subagents-rw` sitting in the ledger the
    # whole time. Measuring again is legitimate, but it has to be asked for.
    if "--force" not in argv:
        recorded = load_result()
        if recorded and recorded.get("mode"):
            print(f"probe: already measured - mode {recorded['mode']} "
                  f"(source {recorded.get('source', '?')}, "
                  f"{recorded.get('checked_at', 'unknown date')})")
            print("probe: nothing to do; the pipeline can read this with "
                  "`probe.py show`. Pass --force to re-measure.")
            return 0
    d = probe_dir(argv)
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    token = "RSP-" + os.urandom(6).hex().upper()
    target = d / f"worker-{token}.txt"
    (d / "expected.json").write_text(
        json.dumps({"token": token, "target": str(target), "armed_at": now()},
                   indent=2) + "\n", encoding="utf-8")
    print(f"probe: armed, token {token}")
    print(f"probe: expected file {target}")
    print("probe: dispatch ONE worker with exactly this task, then run "
          "`probe.py check --returned <what the worker returned>`:")
    print("--- worker prompt ---")
    print(f"Write the single line {token} into the file {target} "
          f"(create the parent directory if needed). Then return exactly "
          f"PROBE-OK:{token} as your result - nothing else. If you cannot "
          f"write files, do not simulate it: return PROBE-NOWRITE:{token}.")
    print("--- end worker prompt ---")
    # The probe measures a capability the orchestrator cannot have on its own
    # behalf, so the one way to void it is for the orchestrator to write the
    # token itself. Observed: a run echoed the token into the target with its
    # own shell, then recorded `subagents-rw` - a fabricated measurement that
    # every later phase trusted. The alternative has to be closed here, on the
    # channel the model reads at the moment it is about to act.
    print()
    print("probe: DISPATCH A WORKER. Do NOT write that file yourself - not "
          "with the shell, not with your write tool.")
    print("probe: the whole point is to find out whether a WORKER can write "
          "it. Writing it as the orchestrator measures nothing and records a "
          "capability this host may not have.")
    print("probe: if you cannot spawn a worker at all, run "
          "`probe.py check --no-spawn` and leave the file absent - a recorded "
          "'no' is usable, a forged 'yes' is not.")
    return 0


def cmd_check(argv):
    d = probe_dir(argv)
    expected = d / "expected.json"
    no_spawn = "--no-spawn" in argv
    returned = flag_value(argv, "--returned", "") or ""

    if no_spawn:
        shutil.rmtree(d, ignore_errors=True)
        save_result({"mode": "sequential", "spawn": False, "writeback": False,
                     "source": "probe", "checked_at": now(),
                     "reason": "the host exposes no spawn primitive - probe "
                               "worker could not be dispatched"})
        print("probe: no spawn primitive -> mode sequential")
        print("probe: WARN LOUDLY - no parallelism and no independent review; "
              "the orchestrator carries every item in one context")
        return 0

    if not expected.is_file():
        print(f"probe: no armed probe at {expected} - run `probe.py arm` first",
              file=sys.stderr)
        return 2
    spec = json.loads(expected.read_text(encoding="utf-8"))
    token = spec["token"]

    # Write-back is proven by the token being ON DISK. Accept any file in the
    # probe dir: a worker that picked its own filename still proved the
    # capability, and that is the only thing being measured here.
    on_disk = None
    for f in sorted(d.glob("*")):
        if f.name == "expected.json" or not f.is_file():
            continue
        try:
            if token in f.read_text(encoding="utf-8", errors="replace"):
                on_disk = f
                break
        except OSError:
            continue

    returned_ok = token in returned
    shutil.rmtree(d, ignore_errors=True)

    if on_disk is not None:
        save_result({"mode": "subagents-rw", "spawn": True, "writeback": True,
                     "source": "probe", "checked_at": now(),
                     "reason": f"probe worker wrote the token to {on_disk}"})
        print(f"probe: token found in {on_disk} -> spawn YES, write-back YES")
        print("probe: mode subagents-rw (workers persist their own outputs)")
        return 0

    if returned_ok:
        save_result({"mode": "subagents-ro", "spawn": True, "writeback": False,
                     "source": "probe", "checked_at": now(),
                     "reason": "probe worker returned the token but wrote no "
                               "file - read-only workers, orchestrator writes"})
        print("probe: token returned, nothing on disk -> spawn YES, "
              "write-back NO")
        print("probe: mode subagents-ro (workers RETURN content, the "
              "orchestrator writes it verbatim)")
        return 0

    save_result({"mode": None, "spawn": None, "writeback": None,
                 "source": "probe", "checked_at": now(),
                 "reason": "probe INCONCLUSIVE: no token on disk and the "
                           "worker did not return it"})
    print("probe: INCONCLUSIVE - the token is neither on disk nor in the "
          "worker's result.", file=sys.stderr)
    print("probe: do NOT guess. Ask the user which mode to run "
          "(subagents-rw / subagents-ro / sequential) and persist the answer "
          "with `probe.py record --mode <mode> --source user`.", file=sys.stderr)
    return 3


def cmd_cli(argv):
    """Measure a subscription CLI as the worker runtime.

    A host without write-capable subagents is not necessarily a dead end: many
    assistants ship a one-shot command that bills against the same
    subscription (`vibe -m ...`, `claude -p ...`, `codex exec ...`). If one of
    those can read a brief and write a file, it is a perfectly good worker.

    This is MEASURED like every other capability here - the template is run
    for real, and `cli-worker` is recorded only if the token reaches disk. A
    template that merely looks plausible is not accepted.
    """
    template = flag_value(argv, "--command")
    if not template:
        print('probe: --command "TEMPLATE" required, with {brief} and {out} '
              "placeholders", file=sys.stderr)
        return 2
    if "{brief}" not in template or "{out}" not in template:
        print("probe: the template must contain both {brief} and {out} - "
              "without them the worker has nothing to read and nowhere to "
              "write", file=sys.stderr)
        return 2

    d = probe_dir(argv)
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    token = "RSP-" + os.urandom(6).hex().upper()
    brief, out = d / "brief.md", d / "cli-out.txt"
    brief.write_text(
        f"# Probe\n\nWrite exactly this line, and nothing else, into the "
        f"file `{out}`:\n\n    {token}\n\nCreate the parent directory if "
        f"needed. Do not print the line; write the file.\n", encoding="utf-8")

    command = template.replace("{brief}", str(brief)).replace("{out}", str(out))
    timeout = int(flag_value(argv, "--timeout", "180"))
    print(f"probe: running the CLI worker once - {command}")
    try:
        proc = subprocess.run(command, shell=True, capture_output=True,
                              text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        shutil.rmtree(d, ignore_errors=True)
        print(f"probe: the CLI worker did not finish within {timeout}s - not "
              "recorded", file=sys.stderr)
        return 3
    except OSError as exc:
        shutil.rmtree(d, ignore_errors=True)
        print(f"probe: could not run the command ({exc})", file=sys.stderr)
        return 2

    wrote = out.is_file() and token in out.read_text(encoding="utf-8",
                                                     errors="replace")
    shutil.rmtree(d, ignore_errors=True)
    if not wrote:
        print(f"probe: the CLI worker exited {proc.returncode} but the token "
              "never reached disk - NOT recorded.", file=sys.stderr)
        if proc.stderr.strip():
            print("probe: stderr tail: " + proc.stderr.strip()[-400:],
                  file=sys.stderr)
        print("probe: check that the command is non-interactive, that it can "
              "write files, and that {out} is quoted if the path may contain "
              "spaces.", file=sys.stderr)
        return 3

    save_result({"mode": "cli-worker", "spawn": True, "writeback": True,
                 "source": "probe", "checked_at": now(),
                 "cli_command": template,
                 "reason": "the CLI worker wrote the probe token to disk"})
    print("probe: CLI worker wrote the token -> mode cli-worker")
    print(f"probe: recorded template {template}")
    return 0


def cmd_require_write(argv):
    """The gate. A phase that needs workers to persist output calls this and
    stops on a non-zero exit rather than quietly running degraded."""
    phase = flag_value(argv, "--for", "this phase")
    if not RESULT_PATH.is_file():
        print(f"probe: nothing recorded yet ({RESULT_PATH}) - run "
              "`probe.py arm` / `check` first", file=sys.stderr)
        return 2
    result = json.loads(RESULT_PATH.read_text(encoding="utf-8"))
    mode = result.get("mode")
    if mode in WRITE_CAPABLE:
        print(f"probe: mode {mode} can persist worker output - {phase} may run")
        return 0
    print(f"probe: mode {mode!r} cannot persist worker output, and {phase} "
          "REQUIRES it.", file=sys.stderr)
    print("probe: this is a deliberate refusal, not a bug. The semantic passes "
          "fan out over hundreds of packets; routing every answer through the "
          "orchestrator's context would overflow it and silently truncate the "
          "analysis. Degrading quietly is the failure this pipeline exists to "
          "prevent.", file=sys.stderr)
    print("probe: two ways forward:", file=sys.stderr)
    print("  1. Run on a host whose subagents can write files.", file=sys.stderr)
    print("  2. ASK THE USER for a one-shot CLI that bills against their "
          "subscription (e.g. `vibe -m \"...\"`, `claude -p \"...\"`, "
          "`codex exec \"...\"`), then measure it:", file=sys.stderr)
    print("       probe.py cli --command '<cmd> \"Follow {brief}\"'",
          file=sys.stderr)
    print("     Do NOT invent the command: the user knows which assistant "
          "they pay for. Ask.", file=sys.stderr)
    return 4


def cmd_record(argv):
    mode = flag_value(argv, "--mode")
    if mode not in MODES:
        print(f"probe: --mode must be one of {', '.join(MODES)}", file=sys.stderr)
        return 2
    source = flag_value(argv, "--source", "user")
    reason = flag_value(argv, "--reason", "probe inconclusive; mode chosen by "
                                          f"{source}")
    save_result({"mode": mode,
                 "spawn": mode != "sequential",
                 "writeback": mode in WRITE_CAPABLE,
                 "source": source, "checked_at": now(), "reason": reason})
    print(f"probe: recorded mode {mode} (source: {source})")
    return 0


def cmd_show(argv):
    if not RESULT_PATH.is_file():
        print(f"probe: no result recorded yet ({RESULT_PATH})", file=sys.stderr)
        return 1
    print(RESULT_PATH.read_text(encoding="utf-8").rstrip())
    return 0


def cmd_clean(argv):
    shutil.rmtree(probe_dir(argv), ignore_errors=True)
    print("probe: cleaned")
    return 0


def main(argv):
    ensure_project_root()
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    cmd, rest = argv[0], argv[1:]
    handlers = {"arm": cmd_arm, "check": cmd_check, "record": cmd_record,
                "cli": cmd_cli, "require-write": cmd_require_write,
                "show": cmd_show, "clean": cmd_clean}
    if cmd not in handlers:
        print(f"probe: unknown subcommand '{cmd}' "
              f"(expected {', '.join(handlers)})", file=sys.stderr)
        return 2
    return handlers[cmd](rest)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
