---
description: "Deep per-unit analysis in session-budget work packets (subagents): algorithms, data dictionary, flows - every fact anchored to file:line with a confidence glyph."
---

# /speckit.retrospec.excavate

Excavation: the deep read. One analysis per unit, sharded into work packets
that fit the session token budget, parallelized with subagents when the
host supports them. This is where business logic is recovered - the phase
where shallow work cannot be repaired later.

## Where things are — do not search for these

Paths are relative to the WORKSPACE ROOT, which is where you already are. The
`<!-- Config: .specify/extensions/retrospec/ -->` comment above is written by
the installer and points at the extension's own directory: that is where the
extension's CODE lives, never its output or its settings. Do not look for the
config or the state there. Do not glob for them.

| What | Where | If absent |
|---|---|---|
| settings | `retrospec-config.yml` | defaults apply; proceed |
| pipeline state | `retrospec/state.json` | no phase has completed yet; proceed |
| decomposition | `retrospec/ledger/units.json` | run survey first - stop |
| packet plan | `retrospec/ledger/packets.json` | run `packets.sh plan` |
| your output | `retrospec/units/<unit>/` | you are about to create it |
| scripts | `.specify/extensions/retrospec/scripts/{bash,python}/` | |
| reference docs | `.specify/extensions/retrospec/references/` | paths to PASS to workers |

An absent `state.json` is the normal state of a first run, not a problem to
investigate: it is written when a phase completes. A run spent its whole
session hunting for `state.json` and a `config.yml` that never existed at the
paths it inferred, then stopped without dispatching anything.

Run scripts from the workspace root. They resolve it themselves if you are
elsewhere, and will say so on stderr - but `cd`-ing into the scripts directory
first has already cost one session.

## User Input

$ARGUMENTS

Optional: unit names to (re-)excavate. **A unit name given here is the whole
answer to "what am I excavating" - take it and go.**

With no argument: every unit in `state.json excavate.units_remaining` if that
file exists, otherwise every unit in `retrospec/ledger/units.json` narrowed by
`analysis.scope_units` when the config declares one.

## Prerequisites

`survey: completed`. Unit list and dependency order come from
`retrospec/ledger/units.json`; `retrospec/decomposition.md` carries the
human-readable context for each unit.

## Packet plan (deterministic)

Units are semantic; packets are budget. A unit is NEVER resized to fit a
context window - it is sharded:

1. Run the planner (values from config):
   `.specify/extensions/retrospec/scripts/bash/packets.sh plan
   --budget <analysis.session_budget_tokens>
   --overhead <analysis.session_overhead_tokens>`
   It writes `retrospec/ledger/packets.json`: per unit, packets whose
   estimated source tokens (bytes/4, from `inventory.json`) fit
   `budget - overhead`. A single file larger than the capacity becomes its
   own packet flagged `windowed`.
2. You MAY rebalance files between packets of the SAME unit (e.g. keep a
   declaration file next to the program that uses it). After any edit,
   `packets.sh check` must pass - dispatch nothing before it does.
3. If the planner refuses (overhead >= budget) stop and report the config
   fix; never dispatch unbounded sessions. If `analysis.skeleton_command`
   is configured, run it now for the units being excavated (digests land in
   `retrospec/ledger/skeletons/`).

## Execution model

**The action, before the contract that governs it: for each packet of the unit
you were asked to excavate, CALL YOUR SUBAGENT TOOL with a worker prompt.**
That is the step. Everything below refines it; none of it replaces it.

**Do NOT use your shell to do the analysis. Do NOT write the unit artifacts
yourself. Do NOT read the unit's sources yourself.** State the call's
parameters explicitly - the worker name, and a prompt carrying the packet's
file list and the paths below - and make the calls your only action this turn.

The prohibition is load-bearing, not emphasis. Told merely to "dispatch with
the subagent tool", a 35B model read the instruction, agreed with it, and did
the work in its own shell instead - four sessions running, zero subagent calls.
Told to call the tool with its parameters named and the alternatives explicitly
closed, the same model called it on the first try and the worker wrote the
file. Leaving a simpler path open is the same as not asking.

Three rules that decide whether this phase produces anything at all:

- **You orchestrate, you do not analyze.** Reading `app/**` yourself, or
  writing `retrospec/units/<unit>/*.md` yourself, means you have left your role.
  Dispatch instead.
- **Do not read the reference documents. Pass their paths.** They are the
  worker's reading. Opening them yourself spends the orchestrator context that
  the fan-out exists to protect.
- **Dispatch before you feel ready.** An imperfect brief that produces an
  analysis beats a perfect understanding that produces nothing.

This is written as an imperative because the alternative was observed to fail.
A 35B model given "follow the execution model" read five reference documents,
re-ran the packet planner twice, announced *"I'll dispatch a subagent"* - then
opened a sixth document, lost the thread, restarted its own reasoning
mid-session and stopped, having made zero subagent calls and written zero
files, with no error anywhere. A pointer to a contract is not an instruction to
act. Announcing a dispatch is not dispatching.

Follow `.specify/extensions/retrospec/references/execution-model.md` (the
shared contract: config `analysis.subagents` `auto`(default)/`rw`/`ro`/`off`,
the MEASURED capability probe (`probe.sh arm|check` - never an
introspection), recording `execution_mode` in `state.json`,
the sequential guardrail and resume). **Unit of work here = the packet**
(map), with a per-unit merge (reduce):

- Dispatch in dependency-order batches: units whose `depends_on` are done run
  in parallel, and packets of one unit run in parallel too.
- Single-packet unit: ONE worker analyzes the unit and produces the five unit
  artifacts. Multi-packet unit: map = one worker per packet producing the
  packet fragment (five sections); reduce = after ALL the unit's packets
  complete, one merge worker assembles the five unit artifacts from the
  fragments (merge rules in the protocol).
- Each worker prompt carries only: the unit block from `decomposition.md`,
  its packet's file list (with `critical`/`windowed` flags), and the PATHS of
  `references/excavation-protocol.md`, `references/confidence.md` and
  `retrospec/ledger/canonical.md`.
- **subagents-ro:** the worker RETURNS its fragment/artifact content;
  the orchestrator writes it verbatim to
  `retrospec/units/<unit>/fragments/` (or the unit artifact) and
  flush-and-forgets. **subagents-rw:** the worker writes those files itself and
  returns ONE line (paths + open-question count).
- Sequential fallback: intermediate checkpoint
  `retrospec(excavate): <unit>.<packet> fragments` after each packet.
- Resume: a packet is done when its fragments exist and are non-empty; a unit
  is done when its five artifacts exist and pass the `anchors` lint.

## Per-packet and merge instructions

`.specify/extensions/retrospec/references/excavation-protocol.md` is the
complete subagent brief: session discipline (write-as-you-go), reading
tiers, skeleton digests, the windowed-read protocol for oversized files,
the fragment contract, and the merge rules. Confidence and anchoring rules:
`references/confidence.md`.

## Steps (orchestration)

1. Build/refresh the packet plan (above); `packets.sh check` must pass.
2. Dispatch/execute per the execution model. **Ensemble
   (`analysis.ensemble`, default 1):** for `critical` packets (money /
   security / identity paths), run `analysis.ensemble` independent workers on
   the packet and union+dedup their fragment findings before merge - small
   models vary most exactly where it is least acceptable to miss. `1`
   disables it.
3. **Completeness pass per unit** (after the map, before/with the merge): run
   the critic loop in
   `.specify/extensions/retrospec/references/completeness-critic.md` over the
   unit's fragments until dry - it catches the classic small-model early stop
   (a `critical_path` not read to the end, a computed field with no fragment
   note). Feed its anchored gaps back as a targeted pass, then merge.
4. After each unit completes (merged): verify the five artifacts
   (`analysis.md`, `data-dictionary.md`, `flows.md`, `entities.md`,
   `questions.md`) exist and are non-empty; run the lint script `anchors`
   subcommand on `retrospec/units/<unit>/` (fragments included); merge
   `entities.md` into `retrospec/ledger/canonical.md#Entities` (verbatim
   names; on a name conflict record the conflict there - never rename to
   resolve it); append `questions.md` entries to `retrospec/questions.md`
   (format in `commands/questions.md`); move the unit from
   `units_remaining` to `units_done`; checkpoint commit
   `scripts/bash/checkpoint.sh excavate "<unit>"` (a non-empty
   `units_remaining` keeps the phase `in_progress` on its own; add
   `--progress` if the remainder is not tracked in state).
5. When `units_remaining` is empty, run
   `scripts/bash/checkpoint.sh excavate "all units"` a last time: the script
   runs the `anchors` gate and records `excavate: completed` itself. Never
   write that status by hand; exit 1 = the phase is not complete.

## Report

Per-unit table (packets, estimated source tokens, artifacts, anchor lint
result, open questions), every `▲ windowed read` and `▲ partial read` flag,
next command: `/speckit.retrospec.interpret`.
