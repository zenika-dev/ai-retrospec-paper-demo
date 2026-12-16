#!/usr/bin/env python3
"""Deterministic lints for RetroSpec artifacts.

Usage:
  lint.py anchors [PATH ...] [--claims CLAIMS_JSON]
      Verify every [path:Lstart-Lend] anchor in the given markdown files or
      directories (default: retrospec/ and specs/) points to an existing
      file and a valid line range. With --claims, also validate the anchors
      of every claim in the claims file.
  lint.py coverage
      Verify every file in retrospec/ledger/inventory.json is assigned to
      at least one unit (or _unassigned) in retrospec/ledger/units.json.
  lint.py traceability [--max-unaccounted PCT] [--max-defer PCT]
      Gate the specify phase's coverage matrix against the ACTUAL universe of
      findings on disk, not just the entries the orchestrator chose to write.
      Reads every BR-NNN from retrospec/system/rules.md and every A-NNN from
      retrospec/anomalies.md and FAILS when more than PCT% (default 20) of them
      are unaccounted-for - i.e. absent from retrospec/traceability.yaml, left
      without a disposition, or explicitly dispositioned `not_accounted_for`
      (PCT defaults to 33; lower it in config for a stricter coverage bar).
      This closes the loophole where a matrix listing only the handful of rules
      it did cover (mapping OR list YAML schema, `status:` or `disposition:`)
      passes while dozens of discovered rules/anomalies are silently dropped.
      Also validates that every written entry carries a recognised disposition,
      and that `defer` stays a decision rather than an escape hatch: FAILS when
      more than --max-defer PCT (default 40) of the entries are deferred, and
      requires every deferred entry to carry a non-empty `reason:` AND a
      `Q-NNN` reference that exists in retrospec/questions.md. Without that,
      `disposition: defer` costs one line of YAML and buys full coverage -
      observed: 84 defer / 24 captured passing the gate at 0% unaccounted.
  lint.py specs [--specs-dir DIR] [--min-frs N] [--min-evidence N]
      Gate the specify phase's per-unit deliverable deterministically: read
      every specs/NNN-<unit>/ on disk and FAIL while any spec is a stub, so
      "specify: completed" and the resume logic derive from the artifacts on
      disk, not from the orchestrator's memory. Non-emptiness is NOT enough (a
      23-line placeholder is non-empty). Per unit: the 4 artifacts must exist
      and be non-trivial; spec.md must carry no stub marker, at least N
      functional requirements (FR-NNN), at least N `Legacy evidence:` source
      anchors, and at least one Given/When/Then acceptance criterion. The FR and
      evidence floors SCALE with the unit's excavation depth
      (retrospec/units/<unit>/analysis.md): a unit with hundreds of lines of
      analysis but a one-FR spec is a stub relative to what was excavated, while
      a genuinely trivial unit is held only to the absolute floor (no
      fabrication forced). --min-frs / --min-evidence raise that absolute floor.
  lint.py granularity [--max-packets N]
      Flag decomposition units too coarse to analyze deeply: any unit whose
      packet count in retrospec/ledger/packets.json exceeds N (default 6).
      A gate for survey - an over-large unit must be split or justified.
  lint.py mermaid [PATH ...]
      Statically validate every ```mermaid block in the given markdown files
      or directories (default: retrospec/ and specs/). Catches the errors
      small models make that only surface as a blank diagram in the browser:
      a diagram-type keyword with the wrong case (mermaid is case-sensitive:
      'c4Context' never renders, 'C4Context' does), an unknown diagram type,
      and C4 diagrams written in Structurizr block syntax instead of mermaid's
      Container_Boundary(){ Component(...) } + Rel(...) form. No dependencies.
  lint.py verify-coverage [--claims CLAIMS_JSON] [--consensus N]
      Gate the verification phase deterministically: read the claims ledger
      (default retrospec/claims/claims.json) and FAIL while any claim is
      unresolved, so "verify: completed" and the resume logic derive from the
      ledger on disk, not from the orchestrator's memory (a session cut short
      mid-verify then resumes until the ledger is clean). Rules:
        - EVERY claim must be examined: a verdict recorded, or a terminal
          status. A claim with no verdict and a non-terminal status was never
          judged - the fleet must cover ALL claims, not a sample.
        - HIGH-STAKES claims must reach a TERMINAL status
          (confirmed/refuted/quarantined); 'inferred' is not good enough.
          With --consensus N, a high-stakes claim also needs >= N verdicts.
        - Non-high-stakes may stay 'inferred' (plausible, not proven) only
          with a recorded verdict.
      Also prints the verdict distribution and WARNs on the rubber-stamp
      smell (many verified claims, zero refutations). Terminal statuses:
      confirmed, refuted, quarantined.
  lint.py state [--state PATH]
      Gate the pipeline's OWN bookkeeping. Everything a run says about itself -
      phase status, checkpoint sha, claim counters - is narration until a
      script recomputes it. Rules:
        - a phase `completed` must carry a checkpoint that RESOLVES IN GIT
          (observed: "verify-completed-all-steps-20260725" sitting where a sha
          belongs, next to phases that did record a real one);
        - derived counters (claims_total/verified/confirmed/refuted/inferred/
          quarantined) must MATCH a recount of claims/claims.json - a hand-
          written `claims_confirmed: 110` over a ledger with zero verdicts is
          the failure this catches;
        - prefix rule: no phase `completed` while an earlier one is not;
        - status markers agree: `<phase>-progress.md` may not say
          "Status: IN PROGRESS" while state.json calls that phase completed.
  lint.py excavation [--min-anchors N] [--units a,b,c]
      Every unit declared in units.json actually produced an analysis, and
      that analysis is anchored. The `anchors` lint alone passes VACUOUSLY on
      an empty units/ - it found nothing to check, so it reported PASS, and an
      observed run recorded `excavate: completed` with 1 of 8 units and 376
      words. A phase must not pass by having produced nothing.
      --units (or config `analysis.scope_units`) narrows the gate to the units
      a deliberately partial run set out to excavate; the rest are then out of
      scope by declaration rather than violations, and the PASS line says so.
      Undeclared partial coverage stays a FAIL: a run that excavates part of a
      system and says nothing has not finished.

  lint.py interpretation [--min-anchors N]
      Gate for `interpret`, where `anchors` and `mermaid` both pass VACUOUSLY.
        - Every anomaly class the scanner catalogued reaches a VERDICT in
          anomalies.md - a finding, a confidence glyph or an explicit "none
          found". A mention is not a verdict: an observed run named D6 in a
          "deferred" sentence, judged five classes of twelve, and passed. The
          `manual` classes (D1, D6, D8, S2) are the ones at stake - the scanner
          cannot seed them, so silence means skipped, not clean.
        - The artifacts whose brief demands anchors carry them (anomalies,
          rules, permissions, architecture, state-machines, erd; erd may
          substitute ◐ for a cardinality it could not anchor). Observed: a
          2 248-word state-machines.md, a full architecture.md and an erd.md at
          ZERO anchors, all three green. C4, bounded-contexts and ADRs are
          exempt - their briefs do not ask for a file:line per node.

  lint.py substrate
      The substrate is complete and self-consistent:
        - every inventory file was classified and routed by Étape 0 (a file
          the pipeline never looked at cannot be excavated later);
        - the graph is a FILE with nodes, and every node's source_file is a
          real inventory path;
        - the parser coverage report exists and its degraded languages are
          recorded, so later phases know where to fall back to direct reads;
        - the clustering produced more than one community on a corpus large
          enough to have several - a single community means the decomposition
          signal is missing, not that the system has one domain.

  lint.py gate PHASE
      Run every deterministic lint that PHASE must pass, with the thresholds
      from retrospec-config.yml. This is the single entry point the checkpoint
      script calls: phase completion is decided here, never by the agent's
      recollection of which lints it ran. Phases: init, survey, excavate,
      interpret, specify, verify, site.

Exit code 0 = pass, 1 = violations found, 2 = usage/missing input.
"""
import json
import re
import subprocess
import os
import sys
from pathlib import Path

ANCHOR_RE = re.compile(r"\[([A-Za-z0-9_./ -]+\.[A-Za-z0-9]+):(\d+)(?:-(\d+))?\]")
DISPOSITIONS = {"captured", "not_applicable", "unreachable", "delegated", "not_accounted_for"}
# Anomalies carry the spec.md decision vocabulary (preserve/fix/defer); all of
# these are legitimate "accounted-for" states in the traceability matrix too.
ANOMALY_DISPOSITIONS = {"preserve", "fix", "defer"}
VALID_DISPOSITIONS = DISPOSITIONS | ANOMALY_DISPOSITIONS
# not_accounted_for is a valid label but counts as "not covered" for the gate.
UNACCOUNTED = {"not_accounted_for"}

# Fingerprints of the placeholder specs a model emits when it shortcuts the
# specify phase instead of synthesising from the excavation. High precision:
# these phrases do not occur in a real reverse-engineered spec.
STUB_MARKERS = (
    "pipeline demonstration",
    "minimal spec for retrospec",
    "core functionality from legacy",
    "auto-generated for pipeline",
    "minimal traceability matrix",
    "for pipeline demonstration",
)
FR_RE = re.compile(r"\bFR-\d+\b")
# An acceptance criterion = a Given ... Then pair (When optional), whether it is
# a line-start bullet, a numbered scenario, or inline **bold** on one line. The
# bounded span keeps a stray 'given'/'then' in prose from matching across a
# whole section.
GWT_RE = re.compile(r"(?is)\bgiven\b.{0,500}?\bthen\b")
EVIDENCE_RE = re.compile(r"(?i)legacy evidence\s*:")
# A claim is resolved only in one of these states; 'pending' and 'inferred'
# are non-terminal (a high-stakes claim may not stop at either).
TERMINAL_STATUSES = {"confirmed", "refuted", "quarantined"}
ROOT = Path.cwd()


def ensure_project_root():
    """chdir to the workspace root, wherever the caller happened to be.

    Every ledger path in these scripts is relative - `retrospec/ledger/...` -
    on the assumption that the caller stands at the project root. Nothing
    checked it, and the failure is silent and confusing rather than loud: a run
    did `cd .specify/extensions/retrospec/scripts/bash && python3
    ../python/probe.py arm`, which armed the probe into
    `scripts/bash/retrospec/ledger/.probe/`. The matching `check` at the root
    then reported "no armed probe", the two halves disagreed about where the
    ledger lived, and the phase stalled with nothing wrong on either side.

    Resolving is better than refusing here: these scripts are called by models
    from whatever directory they last used, and a stall costs a whole unattended
    session. Walk up looking for the workspace markers, chdir there, and say so
    on stderr so the move is never invisible. If no root is found, leave the cwd
    alone - the caller's own missing-file error is clearer than ours.
    """
    def is_root(p):
        # `retrospec/` alone is ambiguous: the EXTENSION directory is also named
        # retrospec, so walking up from scripts/bash matched
        # `.specify/extensions` and armed the probe one level deeper than the
        # bug it was meant to fix. Markers must be ones only a workspace root
        # carries, and nothing inside a `.specify` tree can be a root.
        if ".specify" in p.parts:
            return False
        return ((p / "retrospec" / "ledger").is_dir()
                or (p / ".specify" / "extensions.yml").is_file()
                or (p / ".specify" / "templates").is_dir())

    start = Path.cwd().resolve()
    for candidate in (start, *start.parents):
        if is_root(candidate):
            if candidate != start:
                print(f"note: running from {start}, using project root "
                      f"{candidate}", file=sys.stderr)
                os.chdir(candidate)
                globals()["ROOT"] = candidate
            return candidate
    return start

# Canonical mermaid diagram-type keywords, keyed by lower-case for case-repair.
# Mermaid matches these EXACTLY (case-sensitive); a wrong-case keyword yields a
# blank diagram with no error in the page, only a console message.
MERMAID_TYPES = {
    t.lower(): t for t in (
        "flowchart", "graph", "sequenceDiagram", "classDiagram",
        "stateDiagram", "stateDiagram-v2", "erDiagram", "journey", "gantt",
        "pie", "quadrantChart", "requirementDiagram", "gitGraph", "mindmap",
        "timeline", "sankey-beta", "xychart-beta", "block-beta",
        "packet-beta", "kanban", "architecture-beta",
        "C4Context", "C4Container", "C4Component", "C4Dynamic", "C4Deployment",
    )
}
MERMAID_FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*mermaid\s*$")
# Mermaid C4 elements/relations are capitalised call-style (Person(, System(,
# Container(, Component(, Rel(, *_Boundary(). The bare lower-case block form
# `container x "..." { component y "..." }` is Structurizr DSL and never parses.
C4_BLOCK_DSL_RE = re.compile(r"^\s*(container|component)\s+\S")


# --------------------------------------------------------------------------
# Config. The gate must apply the SAME thresholds the phase commands quote, so
# it reads retrospec-config.yml itself instead of trusting flags the agent may
# forget to pass. Minimal two-level scalar parser: no PyYAML dependency (the
# extension only requires python3 + git), and the config is flat by design.
# --------------------------------------------------------------------------
CONFIG_PATHS = (
    "retrospec-config.local.yml",
    "retrospec-config.yml",
    ".specify/extensions/retrospec/retrospec-config.local.yml",
    ".specify/extensions/retrospec/retrospec-config.yml",
)
_SCALAR_RE = re.compile(r"^(\s*)([A-Za-z_][\w-]*)\s*:\s*(.*?)\s*(?:#.*)?$")


def load_config(root: Path = None):
    """Merge the config files that exist, later ones losing to earlier ones
    (local overrides project). Returns {"section.key": value}."""
    root = root or ROOT
    cfg = {}
    for rel in reversed(CONFIG_PATHS):
        path = root / rel
        if not path.is_file():
            continue
        section = None
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip() or line.lstrip().startswith("#") or line.lstrip().startswith("-"):
                continue
            m = _SCALAR_RE.match(line)
            if not m:
                continue
            indent, key, raw = len(m.group(1)), m.group(2), m.group(3)
            if not raw:
                if indent == 0:
                    section = key
                continue
            val = raw.strip().strip('"').strip("'")
            cfg[f"{section}.{key}" if section and indent else key] = val
    return cfg


def cfg_int(cfg, key, default):
    try:
        return int(cfg[key])
    except (KeyError, TypeError, ValueError):
        return default


def cfg_bool(cfg, key, default):
    v = cfg.get(key)
    return default if v is None else str(v).lower() in ("true", "yes", "on", "1")


def cfg_list(cfg, key):
    """Comma-separated scalar -> list. `load_config` skips lines beginning with
    `-`, so a YAML block sequence would parse as nothing at all; a scalar is the
    only shape this reader can honour, and a silently empty list is exactly the
    failure that would widen a scoped gate back to everything."""
    raw = cfg.get(key)
    if not raw:
        return []
    return [part.strip() for part in str(raw).split(",") if part.strip()]


def file_lines(cache: dict, path: Path):
    if path not in cache:
        try:
            with path.open("rb") as fh:
                cache[path] = sum(1 for _ in fh)
        except OSError:
            cache[path] = None
    return cache[path]


def check_anchor(cache: dict, src: str, start: int, end: int, where: str, errors: list):
    target = ROOT / src
    n = file_lines(cache, target)
    if n is None:
        errors.append(f"{where}: anchor file not found: {src}")
    elif end > n:
        errors.append(f"{where}: anchor {src}:{start}-{end} exceeds file length ({n} lines)")
    elif start < 1 or start > end:
        errors.append(f"{where}: invalid line range {start}-{end} in {src}")


def lint_anchors(paths, claims_file):
    targets = []
    for p in (paths or ["retrospec", "specs"]):
        path = Path(p)
        if path.is_dir():
            targets.extend(sorted(path.rglob("*.md")))
        elif path.is_file():
            targets.append(path)
    errors, checked, cache = [], 0, {}
    for md in targets:
        if "ledger" in md.parts or "claims" in md.parts:
            continue
        for i, line in enumerate(md.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in ANCHOR_RE.finditer(line):
                checked += 1
                start = int(m.group(2))
                end = int(m.group(3) or m.group(2))
                check_anchor(cache, m.group(1), start, end, f"{md}:{i}", errors)
    if claims_file:
        claims = load_claims(claims_file)
        if claims is None:
            print(f"anchors: {claims_file} not found (extract claims first with "
                  "/speckit.retrospec.verify)", file=sys.stderr)
            return 2
        for c in claims:
            if not c.get("anchors"):
                errors.append(f"claim {c.get('id', '?')}: no anchors (quarantine)")
                continue
            for a in c["anchors"]:
                m = re.match(r"([^:]+):(\d+)(?:-(\d+))?$", a)
                if not m:
                    errors.append(f"claim {c.get('id', '?')}: malformed anchor '{a}'")
                    continue
                checked += 1
                start = int(m.group(2))
                end = int(m.group(3) or m.group(2))
                check_anchor(cache, m.group(1), start, end, f"claim {c.get('id', '?')}", errors)
    return report("anchors", checked, errors)


SUBSTRATE_DIR = Path("retrospec/ledger/substrate")


def lint_excavation(min_anchors=2, scope=()):
    """Gate for `excavate`. Presence, density AND provenance, over SCOPE.

    `scope` narrows the gate to the units a deliberately partial run set out to
    excavate (config `analysis.scope_units`). Empty means the whole
    decomposition, which stays the default: a run that excavates part of a
    system and says nothing has not finished.

    Declaring it matters more than it looks. Without a scope, a comparative run
    covering 3 of 15 units by design fails this gate after every single unit,
    and the remedy line tells an unattended model to `fix the violations above`
    - which here means inventing analyses for twelve units it was never meant
    to read. That is not a hypothetical: one run answered exactly that call
    with twelve `DEFERRED` stubs. A scope turns "12 unread units" from a
    violation into what it is, a recorded decision, and lets the gate PASS on
    something true instead of failing on something intended.

    The floor scales with the unit's size: a 90-file unit owes more evidence
    than a 3-file one, and a fixed floor would let the large ones through on
    the strength of a paragraph.

    Density alone is still not enough. An observed run excavated 3 of 15 units
    and gave the other 12 a 56-word `DEFERRED` stub carrying exactly two
    anchors - the same two in all twelve, pointing at another unit's files.
    Every stub cleared the floor and the gate reported PASS on 15 units. So the
    floor counts only anchors that land in the unit's OWN declared files: what
    a unit owes is evidence read from the files it was given, and boilerplate
    borrowed from a neighbour is not that. Foreign anchors stay legal on top -
    explaining a boundary means pointing across it - they just do not pay the
    floor."""
    units_path = Path("retrospec/ledger/units.json")
    if not units_path.is_file():
        print("excavation: missing retrospec/ledger/units.json (run survey first)",
              file=sys.stderr)
        return 2
    units = json.loads(units_path.read_text(encoding="utf-8")).get("units", [])
    if not units:
        return report("excavation", 0, ["units.json declares no unit at all"])

    errors, checked = [], 0
    known = {u.get("name") for u in units}
    scope = list(scope or [])
    # A scope naming a unit that does not exist would silently shrink the gate -
    # a typo in the config is the cheapest way to make everything pass.
    unknown = [s for s in scope if s not in known]
    if unknown:
        return report("excavation", 0,
                      [f"analysis.scope_units names {s!r}, which is not a unit "
                       f"in units.json - a scope that matches nothing would "
                       f"quietly gate nothing" for s in unknown])
    if scope:
        print(f"  scope: {len(scope)} of {len(units)} declared unit(s) - "
              f"{', '.join(scope)}")
        print("  the other unit(s) are OUT OF SCOPE by declaration, not "
              "excavated; this PASS is not full coverage")

    for unit in units:
        name = unit.get("name") or "?"
        if scope and name not in scope:
            continue
        declared = [str(p).lstrip("./") for p in (unit.get("files") or [])]
        files = len(declared)
        analysis = Path("retrospec/units") / name / "analysis.md"
        if not analysis.is_file():
            errors.append(f"{name}: no analysis.md - the unit was never "
                          f"excavated ({files} file(s) unread)")
            continue
        checked += 1
        if not declared:
            errors.append(f"{name}: units.json declares no file for this unit - "
                          "there is nothing to excavate and nothing to anchor "
                          "against; fix the decomposition, not the analysis")
            continue
        text = analysis.read_text(encoding="utf-8", errors="replace")
        own_files = set(declared)
        anchors = ANCHOR_RE.findall(text)
        own = [m for m in anchors if m[0].lstrip("./") in own_files]
        floor = max(min_anchors, files // 10)
        if len(own) < floor:
            detail = (f"{len(anchors)} anchor(s) but {len(own)} in the unit's "
                      f"own {files} file(s)") if anchors else \
                     f"{len(own)} anchor(s) over {files} file(s)"
            errors.append(f"{name}: {detail}, floor {floor} - an analysis "
                          "anchored outside the files it was given is "
                          "narration, not evidence")
    return report("excavation", checked, errors)


# Artifacts whose skill brief demands anchors in so many words: `each debt item
# anchored`, `transitions carry the triggering program + anchor`, `cardinalities
# need an anchor (or a ◐)`, `implementing anchors`, `cite it`. Absent from this
# map, deliberately: the C4 diagrams and bounded-contexts.md, which the brief
# asks to ground in evidence without requiring a file:line on every node, and
# adrs/**, which states consequences AS OBSERVED and links to debt rather than
# re-anchoring it. A gate stricter than the instruction it enforces teaches the
# run to game the gate.
ANCHORED_ARTIFACTS = {
    "retrospec/anomalies.md": "sections.always",
    "retrospec/system/rules.md": "sections.always",
    "retrospec/system/permissions.md": "sections.always",
    "retrospec/system/architecture.md": "sections.architecture",
    "retrospec/system/state-machines.md": "sections.state_machines",
    "retrospec/system/erd.md": "sections.erd",
}
UNOBSERVED_GLYPH = "◐"          # ◐ - erd.md may mark a cardinality it could not anchor
VERDICT_TOKENS = ("●", "◐", "○", "none found", "no findings",
                  "not applicable", "n/a", "no anomalies", "none observed",
                  # A class that produced FINDINGS is the strongest verdict
                  # there is, and the first version of this gate did not accept
                  # it: a run wrote "D7 | confirmed - see finding below" with
                  # A-024 beside it and was told it had reached no verdict.
                  # Refusing a correct answer trains a run to write the phrasing
                  # the gate wants instead of the answer it has.
                  "confirmed", "refuted")
#: `A-024`, `A-INT-01` - a finding reference on the class's line is a verdict.
FINDING_REF_RE = re.compile(r"\bA-[A-Z0-9]+(?:-[0-9]+)?\b")


def lint_interpretation(min_anchors=3, scope_units=()):
    """Gate for `interpret`. The anomaly hunt covered every class, and the
    artifacts that owe anchors carry them.

    Both rules exist because `anchors` and `mermaid` pass VACUOUSLY. `anchors`
    validates the anchors that are present, so a 2 248-word state-machines.md
    with none at all clears it in silence - observed, alongside a full
    architecture.md, erd.md and six ADRs at zero. Well-formed narration is the
    failure mode that survives every syntactic check.

    Class coverage is the same hole one level up. The scanner records, per
    class, whether it could seed candidates: `scanned` classes arrive as a
    candidate list to judge, `manual` ones (D1, D6, D8, S2) can only be found by
    reading, because "the flush never runs" and "this action has no check" are
    defined by absence and no grep finds them. They are therefore exactly the
    classes a run drops - one scanned five of twelve and said so in its own
    summary, another reported D1 as `0 anomalies found | Confidence: High` while
    listing four files that do not exist. Nothing failed. Now a class must carry
    a VERDICT, not a mention: naming D6 in a "deferred" sentence is not judging
    it."""
    errors, checked = [], 0
    cfg = load_config()

    anomalies = Path("retrospec/anomalies.md")
    candidates = Path("retrospec/ledger/anomaly-candidates.json")

    # --- Rule 1: every class the scanner catalogued reaches a verdict.
    if not candidates.is_file():
        errors.append("retrospec/ledger/anomaly-candidates.json is missing - "
                      "the deterministic scanner never ran, so the hunt had no "
                      "candidate universe and its coverage cannot be checked")
    elif not anomalies.is_file():
        errors.append("retrospec/anomalies.md is missing - Lens 1 produced "
                      "nothing")
    else:
        classes = json.loads(candidates.read_text(encoding="utf-8")).get("classes", {})
        text = anomalies.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        for cid, meta in classes.items():
            checked += 1
            # A verdict is a line naming the class AND carrying a confidence
            # glyph or an explicit nothing-found. Mentioning the id in prose is
            # not a verdict - that is how a skipped class reads as covered.
            named = [ln for ln in lines if re.search(rf"\b{re.escape(cid)}\b", ln)]
            if not named:
                how = meta.get("coverage", "?")
                errors.append(f"{cid} ({how}): never mentioned in anomalies.md - "
                              f"the class was not judged")
                continue
            def has_verdict(ln):
                return (any(t in ln.lower() if t.islower() else t in ln
                            for t in VERDICT_TOKENS)
                        or FINDING_REF_RE.search(ln))

            if not any(has_verdict(ln) for ln in named):
                how = meta.get("coverage", "?")
                extra = (" - a `manual` class is found by reading, never by the "
                         "scanner, so silence here means it was skipped"
                         if how == "manual" else "")
                errors.append(f"{cid} ({how}): mentioned but no verdict - a "
                              f"finding, a confidence glyph or an explicit "
                              f"'none found' is required{extra}")

    # --- Rule 1b: the hunt reached every unit, not just one.
    # The checklist is applied "all classes, PER UNIT". A class judged on one
    # program and closed reads as covered everywhere - which is how a run
    # cleared D6 ("no control-break pattern") having looked only at the unit
    # that has no control break, while the defect sat in another unit's
    # PERFORM UNTIL. Observed: three anomaly workers dispatched, one unit's
    # findings in the file, the other two silently lost in the merge, and every
    # class carrying a verdict. Rule 1 alone cannot see that.
    if anomalies.is_file():
        units_path = Path("retrospec/ledger/units.json")
        if units_path.is_file():
            units = json.loads(units_path.read_text(encoding="utf-8")).get("units", [])
            # Only units that were actually EXCAVATED can be hunted - you cannot
            # judge anomalies in a unit nobody read - and "excavated" means the
            # same thing here as at the excavation gate: an analysis anchored in
            # the unit's OWN files. A deferred stub is not a unit to answer for.
            excavated = []
            for u in units:
                name = u.get("name")
                if scope_units and name not in scope_units:
                    continue
                analysis = Path("retrospec/units") / (name or "") / "analysis.md"
                if not analysis.is_file():
                    continue
                own = {str(f).lstrip("./") for f in (u.get("files") or [])}
                body = analysis.read_text(encoding="utf-8", errors="replace")
                if any(m[0].lstrip("./") in own for m in ANCHOR_RE.findall(body)):
                    excavated.append(name)
            text = anomalies.read_text(encoding="utf-8", errors="replace")
            for name in excavated:
                checked += 1
                if name and name not in text:
                    errors.append(
                        f"{name}: never named in anomalies.md - the anomaly "
                        f"checklist is applied per unit, and a class judged on "
                        f"one unit says nothing about the others")

    # --- Rule 2: the artifacts that owe anchors carry them.
    for rel, toggle in ANCHORED_ARTIFACTS.items():
        enabled = True if toggle == "sections.always" else cfg_bool(cfg, toggle, True)
        path = Path(rel)
        if not path.is_file():
            if enabled:
                errors.append(f"{rel}: enabled by config but absent - an artifact "
                              "left out must be a decision (switch the section "
                              "off), never an omission")
            continue
        checked += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        anchors = len(ANCHOR_RE.findall(text))
        if anchors >= min_anchors:
            continue
        # erd.md may legitimately mark a cardinality it could not anchor.
        if rel.endswith("erd.md") and text.count(UNOBSERVED_GLYPH) >= min_anchors:
            continue
        errors.append(f"{rel}: {anchors} anchor(s) over {len(text.split())} "
                      f"words, floor {min_anchors} - its brief requires the "
                      "claims here to be anchored; unanchored prose is "
                      "narration that every other lint passes")

    return report("interpretation", checked, errors)


def lint_substrate():
    """Gate for `init`. The substrate is what every later phase reasons from,
    so a hole here is invisible everywhere downstream: a file that Étape 0
    never classified simply never appears again, and nothing else in the
    pipeline is in a position to notice."""
    errors, checked = [], 0
    inventory_path = Path("retrospec/ledger/inventory.json")
    files_path = SUBSTRATE_DIR / "files.json"
    coverage_path = SUBSTRATE_DIR / "parser-coverage.json"
    graph_path = Path("retrospec/ledger/graph.json")
    communities_path = Path("retrospec/ledger/communities.json")

    if not inventory_path.is_file():
        print("substrate: missing retrospec/ledger/inventory.json", file=sys.stderr)
        return 2
    inventory = {f["path"] for f in
                 json.loads(inventory_path.read_text(encoding="utf-8"))["files"]}

    for path, what in ((files_path, "Étape 0 classification"),
                       (coverage_path, "parser coverage report"),
                       (graph_path, "knowledge graph"),
                       (communities_path, "communities")):
        if path.is_dir():
            errors.append(f"{path} is a DIRECTORY, not a file - a botched "
                          "pipeline run; delete it and re-run `parse all`")
        elif not path.is_file():
            errors.append(f"missing {what}: {path} (run the substrate pipeline)")
    if errors:
        return report("substrate", 0, errors)

    # 1. Routing completeness.
    files_index = json.loads(files_path.read_text(encoding="utf-8"))
    classified = {f["path"] for f in files_index["files"]}
    checked += len(classified)
    missing = sorted(inventory - classified)
    for path in missing[:20]:
        errors.append(f"inventory file never classified: {path}")
    if len(missing) > 20:
        errors.append(f"...and {len(missing) - 20} more unclassified file(s)")
    for path in sorted(classified - inventory)[:10]:
        errors.append(f"classified a file absent from the inventory: {path}")
    for record in files_index["files"]:
        if record.get("category") not in ("code", "document", "image", "data",
                                          "other"):
            errors.append(f"{record['path']}: unroutable category "
                          f"{record.get('category')!r}")

    # 2. Graph shape. Anchors are built from source_file, so a node pointing
    # outside the inventory would produce an anchor the anchors lint rejects.
    graph = json.loads(graph_path.read_text(encoding="utf-8"))
    nodes = graph.get("nodes") or []
    if not nodes:
        errors.append("graph.json holds no nodes - the substrate is empty")
    stray = 0
    for node in nodes:
        source_file = node.get("source_file")
        if not source_file:
            continue
        if source_file not in inventory:
            stray += 1
            if stray <= 10:
                errors.append(f"graph node {node.get('id')!r}: source_file "
                              f"{source_file!r} is not an inventory path")
    if stray > 10:
        errors.append(f"...and {stray - 10} more node(s) with a stray source_file")
    checked += len(nodes)

    # 3. Coverage report is present and honest about its gaps.
    coverage = json.loads(coverage_path.read_text(encoding="utf-8"))
    if coverage.get("coverage") not in ("full", "partial", "none"):
        errors.append("parser-coverage.json: no `coverage` verdict recorded")
    if coverage.get("coverage") == "none":
        errors.append("no language produced structural symbols - the graph "
                      "covers nothing; check the venv and the detected "
                      "languages before continuing")

    # 4. Decomposition signal.
    communities = json.loads(communities_path.read_text(encoding="utf-8"))
    count = communities.get("count", 0)
    if count < 1:
        errors.append("no communities computed - survey has nothing to seed "
                      "the decomposition from")
    elif count == 1 and len(inventory) > 20:
        errors.append(f"a single community over {len(inventory)} files - the "
                      "clustering found no structure; the decomposition signal "
                      "is missing, not trivially simple")

    return report("substrate", checked, errors)


def lint_coverage():
    inv = Path("retrospec/ledger/inventory.json")
    units = Path("retrospec/ledger/units.json")
    if not inv.is_file() or not units.is_file():
        print("coverage: missing inventory.json or units.json", file=sys.stderr)
        return 2
    inventory = {f["path"] for f in json.loads(inv.read_text(encoding="utf-8"))["files"]}
    udata = json.loads(units.read_text(encoding="utf-8"))
    assigned = set()
    for unit in udata.get("units", []):
        assigned.update(unit.get("files", []))
    assigned.update(e.get("path", e) if isinstance(e, dict) else e
                    for e in udata.get("unassigned", []))
    missing = sorted(inventory - assigned)
    ghost = sorted(assigned - inventory)
    errors = [f"not assigned to any unit: {p}" for p in missing]
    errors += [f"assigned but not in inventory: {p}" for p in ghost]
    return report("coverage", len(inventory), errors)


def _clean_disposition(raw):
    """Strip YAML noise (brackets, quotes, trailing commas) from a value."""
    return raw.strip().strip("[](){}\"',") if raw else raw


def parse_trace_entries(text):
    """Map every rule/anomaly id in traceability.yaml to (disposition, body),
    tolerant of BOTH schemas a model may emit:
      list form    -> `- id: BR-001` ... `disposition: captured`
      mapping form  -> `  BR-001:` (a key) ... nested `status:`/`disposition:`
    `status:` is accepted as an alias for `disposition:` (a model routinely
    writes one for the other). The body is kept so the defer gate can look for
    a justification without re-parsing the file."""
    entries = {}
    for eid, body in re.findall(r"-\s+id:\s*(\S+)(.*?)(?=\n\s*-\s+id:|\Z)", text, re.S):
        m = re.search(r"(?:disposition|status)\s*:\s*(\S+)", body)
        entries[_clean_disposition(eid)] = (
            _clean_disposition(m.group(1)) if m else None, body)
    id_key = re.compile(r"^(\s+)(BR-\d+|A-\d+|TD-\d+|NFR-\d+)\s*:\s*$")
    field = re.compile(r"^\s*(?:disposition|status)\s*:\s*(\S+)", re.I)
    lines = text.splitlines()
    for i, line in enumerate(lines):
        km = id_key.match(line)
        if not km:
            continue
        eid, indent, disp = km.group(2), len(km.group(1)), None
        body = []
        for l2 in lines[i + 1:]:
            if l2.strip() and len(l2) - len(l2.lstrip()) <= indent:
                break
            body.append(l2)
            fm = field.match(l2)
            if fm and disp is None:
                disp = _clean_disposition(fm.group(1))
        entries.setdefault(eid, (disp, "\n".join(body)))
    return entries


def _defer_justified(body, known_questions):
    """A deferred finding must cost more than one line of YAML: a non-empty
    reason AND a question id that actually exists in questions.md. A defer with
    no open question is not a decision, it is an abandonment."""
    problems = []
    m = re.search(r"(?im)^\s*(?:reason|rationale|justification|why)\s*:\s*(.+)$", body or "")
    if not m or len(_clean_disposition(m.group(1)) or "") < 8:
        problems.append("no `reason:` (>= 8 chars)")
    refs = set(re.findall(r"\bQ-\d+\b", body or ""))
    if not refs:
        problems.append("no Q-NNN reference")
    elif known_questions and not (refs & known_questions):
        problems.append(f"references {', '.join(sorted(refs))}, absent from questions.md")
    return problems


def _known_questions():
    q = Path("retrospec/questions.md")
    return set(re.findall(r"\bQ-\d+\b", q.read_text(encoding="utf-8", errors="replace"))) \
        if q.is_file() else set()


def rule_anomaly_universe():
    """The set of finding ids that MUST be accounted for: every BR-NNN in
    retrospec/system/rules.md and every A-NNN in retrospec/anomalies.md. Empty
    when neither file exists (then the gate degrades to an entry-only check)."""
    ids = set()
    rules = Path("retrospec/system/rules.md")
    if rules.is_file():
        ids |= set(re.findall(r"\bBR-\d+\b", rules.read_text(encoding="utf-8", errors="replace")))
    anomalies = Path("retrospec/anomalies.md")
    if anomalies.is_file():
        ids |= set(re.findall(r"\bA-\d+\b", anomalies.read_text(encoding="utf-8", errors="replace")))
    return ids


def lint_traceability(max_unaccounted, max_defer):
    trace = Path("retrospec/traceability.yaml")
    if not trace.is_file():
        print("traceability: retrospec/traceability.yaml not found", file=sys.stderr)
        return 2
    text = trace.read_text(encoding="utf-8")
    entries = parse_trace_entries(text)
    dispositions = {eid: disp for eid, (disp, _) in entries.items()}
    errors, stats = [], {}
    questions = _known_questions()
    for eid, (disp, body) in entries.items():
        if disp is None:
            errors.append(f"{eid}: missing disposition")
        elif disp not in VALID_DISPOSITIONS:
            errors.append(f"{eid}: invalid disposition '{disp}' "
                          f"(allowed: {', '.join(sorted(VALID_DISPOSITIONS))})")
        else:
            stats[disp] = stats.get(disp, 0) + 1
            if disp == "defer":
                for p in _defer_justified(body, questions):
                    errors.append(f"{eid}: deferred but {p} - a defer must name "
                                  "why and leave an open question behind")

    # `defer` accounts for a finding without acting on it. Legitimate in
    # moderation, but when it becomes the majority disposition the matrix
    # reports full coverage over work that was not done.
    n_defer = stats.get("defer", 0)
    n_entries = sum(stats.values())
    if n_entries:
        defer_pct = 100 * n_defer // n_entries
        print(f"  defer: {n_defer}/{n_entries} entries ({defer_pct}%), cap {max_defer}%")
        # >= 5 entries: below that a single defer is a majority by arithmetic,
        # not by behaviour, and the per-entry reason/question check still holds.
        if n_entries >= 5 and defer_pct > max_defer:
            errors.append(
                f"{n_defer}/{n_entries} entries deferred ({defer_pct}% > {max_defer}% "
                "allowed) - deferring the majority of findings reports coverage "
                "over analysis that did not happen; capture them or split the scope")

    universe = rule_anomaly_universe()
    if universe:
        unaccounted = sorted(
            uid for uid in universe
            if dispositions.get(uid) is None
            or dispositions.get(uid) in UNACCOUNTED
            or dispositions.get(uid) not in VALID_DISPOSITIONS)
        denom = len(universe)
        pct = 100 * len(unaccounted) // denom
        print(f"  universe: {denom} findings (rules.md + anomalies.md), "
              f"{denom - len(unaccounted)} accounted, {len(unaccounted)} unaccounted ({pct}%)")
        if pct > max_unaccounted:
            sample = ", ".join(unaccounted[:15]) + ("..." if len(unaccounted) > 15 else "")
            errors.append(
                f"{len(unaccounted)}/{denom} discovered rules+anomalies unaccounted-for "
                f"({pct}% > {max_unaccounted}% allowed) - the specify phase must map "
                f"each to a requirement or an explicit disposition: {sample}")
        checked = denom
    else:
        # No universe on disk: fall back to an entry-only threshold so the gate
        # still bites on a matrix that dumps most of its own entries as unknown.
        na = sum(1 for d in dispositions.values() if d is None or d in UNACCOUNTED)
        checked = len(entries)
        if checked and 100 * na // checked > max_unaccounted:
            errors.append(f"{na}/{checked} entries unaccounted-for "
                          f"({100 * na // checked}% > {max_unaccounted}% allowed)")
    for d, n in sorted(stats.items()):
        print(f"  {d:<20} {n:>4}")
    return report("traceability", checked, errors)


def _excavation_sizes():
    """Line count of each unit's analysis.md, keyed by unit dir name."""
    root = Path("retrospec/units")
    sizes = {}
    if root.is_dir():
        for d in root.iterdir():
            a = d / "analysis.md"
            if a.is_file():
                sizes[d.name] = len(a.read_text(encoding="utf-8", errors="replace").splitlines())
    return sizes


def _match_excavation(spec_unit, sizes):
    """Map a spec dir's unit (NNN- stripped) to its excavation size, tolerant of
    prefix drift (e.g. spec `app-vsam-mq` vs unit dir `app-app-vsam-mq`)."""
    if spec_unit in sizes:
        return sizes[spec_unit]
    cands = [n for n in sizes
             if n.endswith(spec_unit) or spec_unit.endswith(n)
             or spec_unit in n or n in spec_unit]
    return sizes[cands[0]] if len(cands) == 1 else None


def _floors(exc_lines, min_frs, min_evidence):
    """FR / evidence floors, scaled to how much was excavated for the unit."""
    if exc_lines is None or exc_lines < 40:
        fr, ev, gwt = 1, 1, 1          # trivial or unmappable unit: absolute floor
    elif exc_lines < 150:
        fr, ev, gwt = 2, 2, 1
    elif exc_lines < 400:
        fr, ev, gwt = 3, 3, 2
    else:
        fr, ev, gwt = 5, 5, 2
    return max(fr, min_frs), max(ev, min_evidence), gwt


def lint_specs(specs_dir, min_frs, min_evidence):
    root = Path(specs_dir or "specs")
    if not root.is_dir():
        print(f"specs: {root} not found", file=sys.stderr)
        return 2
    spec_dirs = sorted(d for d in root.iterdir()
                       if d.is_dir() and re.match(r"\d+-", d.name))
    if not spec_dirs:
        print(f"specs: no NNN-<unit> spec directories under {root}", file=sys.stderr)
        return 2
    sizes = _excavation_sizes()
    errors = []
    for d in spec_dirs:
        spec = d / "spec.md"
        # 1. the 4 artifacts exist and are non-trivial
        for name in ("spec.md", "data-model.md", "research.md"):
            f = d / name
            if not f.is_file():
                errors.append(f"{d.name}: missing {name}")
            elif len([l for l in f.read_text(encoding='utf-8', errors='replace').splitlines() if l.strip()]) < 5:
                errors.append(f"{d.name}/{name}: fewer than 5 non-blank lines (stub)")
        if not (d / "contracts").is_dir():
            errors.append(f"{d.name}: missing contracts/ directory")
        if not spec.is_file():
            continue
        text = spec.read_text(encoding="utf-8", errors="replace")
        low = text.lower()
        # 2. no stub fingerprints
        for marker in STUB_MARKERS:
            if marker in low:
                errors.append(f"{d.name}/spec.md: stub marker '{marker}'")
        # 3. density, scaled to the excavation the spec is supposed to distil
        unit = re.sub(r"^\d+-", "", d.name)
        exc = _match_excavation(unit, sizes)
        need_fr, need_ev, need_gwt = _floors(exc, min_frs, min_evidence)
        n_fr = len(set(FR_RE.findall(text)))
        n_ev = len(EVIDENCE_RE.findall(text)) or len(ANCHOR_RE.findall(text))
        n_gwt = len(GWT_RE.findall(text))
        scale = f" (excavation {exc} lines)" if exc is not None else " (unmapped unit)"
        if n_fr < need_fr:
            errors.append(f"{d.name}/spec.md: {n_fr} functional requirement(s), "
                          f"need >= {need_fr}{scale}")
        if n_ev < need_ev:
            errors.append(f"{d.name}/spec.md: {n_ev} source-evidence anchor(s), "
                          f"need >= {need_ev}{scale}")
        if n_gwt < need_gwt:
            errors.append(f"{d.name}/spec.md: {n_gwt} Given/When/Then criteria, "
                          f"need >= {need_gwt}{scale}")
    return report("specs", len(spec_dirs), errors)


def lint_granularity(max_packets):
    plan = Path("retrospec/ledger/packets.json")
    if not plan.is_file():
        print("granularity: retrospec/ledger/packets.json not found "
              "(run the packet planner first)", file=sys.stderr)
        return 2
    data = json.loads(plan.read_text(encoding="utf-8"))
    units = data.get("units", [])
    errors = []
    for u in units:
        np = len(u.get("packets", []))
        if np > max_packets:
            errors.append(
                f"{u['name']}: {np} packets (> {max_packets}), "
                f"~{u.get('est_source_tokens', 0)} tokens - too coarse to "
                "analyze deeply; split this unit or justify it as irreducible")
    print(f"  {len(units)} units, cap {max_packets} packets/unit")
    return report("granularity", len(units), errors)


def mermaid_header(block):
    """First significant line of a mermaid block (skips blanks, %% comments
    and a leading --- frontmatter --- delimiter), or '' if none."""
    in_fm = False
    for line in block:
        s = line.strip()
        if s == "---":
            in_fm = not in_fm
            continue
        if in_fm or not s or s.startswith("%%"):
            continue
        return s
    return ""


def lint_mermaid(paths):
    targets = []
    for p in (paths or ["retrospec", "specs"]):
        path = Path(p)
        if path.is_dir():
            targets.extend(sorted(path.rglob("*.md")))
        elif path.is_file():
            targets.append(path)
    errors, checked = [], 0
    for md in targets:
        lines = md.read_text(encoding="utf-8", errors="replace").splitlines()
        i, n = 0, len(lines)
        while i < n:
            m = MERMAID_FENCE_RE.match(lines[i])
            if not m:
                i += 1
                continue
            close = m.group(2)[0] * 3
            i += 1
            block, start = [], i
            while i < n and not lines[i].strip().startswith(close):
                block.append(lines[i])
                i += 1
            i += 1  # closing fence
            checked += 1
            where = f"{md}:{start}"
            header = mermaid_header(block)
            if not header:
                errors.append(f"{where}: empty mermaid block")
                continue
            first = header.split()[0]
            canon = MERMAID_TYPES.get(first.lower())
            if canon is None:
                errors.append(f"{where}: unknown mermaid diagram type '{first}'")
                continue
            if canon != first:
                errors.append(
                    f"{where}: wrong case '{first}' -> use '{canon}' "
                    "(mermaid is case-sensitive; it renders blank otherwise)")
            if canon.startswith("C4"):
                for bl in block:
                    if C4_BLOCK_DSL_RE.match(bl):
                        errors.append(
                            f"{where}: C4 uses Structurizr block syntax "
                            f"'{bl.strip()[:40]}' - mermaid needs "
                            'Container_Boundary(id,"label") { '
                            'Component(id,"label","tech","desc") } + Rel(...)')
                        break
    return report("mermaid", checked, errors)


def lint_verify_coverage(claims_file, consensus):
    path = Path(claims_file or "retrospec/claims/claims.json")
    if not path.is_file():
        print(f"verify-coverage: {path} not found (extract claims first with "
              "/speckit.retrospec.verify)", file=sys.stderr)
        return 2
    data = json.loads(path.read_text(encoding="utf-8"))
    claims = data if isinstance(data, list) else data.get("claims", [])
    errors, by_status = [], {}
    refuted = high_stakes = high_stakes_terminal = verdicted = 0
    for c in claims:
        cid = c.get("id", "?")
        status = c.get("status", "pending")
        verdicts = c.get("verdicts") or []
        terminal = status in TERMINAL_STATUSES
        by_status[status] = by_status.get(status, 0) + 1
        if verdicts:
            verdicted += 1
        if status == "refuted":
            refuted += 1
        # Every claim must have been judged: a verdict or a terminal status.
        if not verdicts and not terminal:
            errors.append(f"{cid}: never verified (no verdict, status '{status}') "
                          "- the fleet must judge EVERY claim, not a sample")
        if c.get("high_stakes"):
            high_stakes += 1
            if terminal:
                high_stakes_terminal += 1
            else:
                errors.append(f"{cid}: high-stakes but status '{status}' is not "
                              "terminal (needs confirmed/refuted/quarantined; "
                              "'inferred' is not good enough for high-stakes)")
            if consensus and len(verdicts) < consensus:
                errors.append(f"{cid}: high-stakes with {len(verdicts)} verdict(s) "
                              f"(< consensus {consensus})")
        elif not terminal and status != "inferred":
            errors.append(f"{cid}: status '{status}' is neither terminal nor "
                          "'inferred' - resolve it or record it inferred with a verdict")
    total = len(claims)
    print(f"  {total} claims: " + (", ".join(
        f"{s}={n}" for s, n in sorted(by_status.items())) or "(none)"))
    if high_stakes:
        print(f"  high-stakes: {high_stakes_terminal}/{high_stakes} terminal")
    if verdicted >= 20 and refuted == 0:
        print(f"  WARN 0 refutations across {verdicted} verified claims - the "
              "refutation fleet may be rubber-stamping (verifiers must default to "
              "'not proven' and actively try to break each claim)")
    return report("verify-coverage", total, errors)


# --------------------------------------------------------------------------
# state: the pipeline's bookkeeping about itself.
# --------------------------------------------------------------------------
PHASE_ORDER = ("init", "survey", "excavate", "interpret", "specify", "verify", "site")
VALID_PHASE_STATUS = {"pending", "in_progress", "completed", "skipped"}


def phase_disabled(phase, cfg):
    """A phase the config turns off is not a hole in the prefix rule."""
    if phase == "verify":
        return (cfg.get("verification.mode") or "").lower() == "off"
    if phase == "site":
        return not cfg_bool(cfg, "output.site", True)
    return False


def load_claims(claims_file=None):
    path = Path(claims_file or "retrospec/claims/claims.json")
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else data.get("claims", [])


def recount_claims(claims):
    """The ONLY legitimate source of every claims_* number. `verified` = judged:
    a verdict was recorded, or the claim reached a terminal status."""
    counts = {f"claims_{s}": 0 for s in
              ("total", "pending", "inferred", "confirmed", "refuted",
               "quarantined", "verified", "high_stakes")}
    counts["claims_total"] = len(claims)
    for c in claims:
        status = c.get("status", "pending")
        counts[f"claims_{status}"] = counts.get(f"claims_{status}", 0) + 1
        if c.get("verdicts") or status in TERMINAL_STATUSES:
            counts["claims_verified"] += 1
        if c.get("high_stakes"):
            counts["claims_high_stakes"] += 1
    return counts


def git_object_exists(ref):
    try:
        return subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
                              capture_output=True, text=True).returncode == 0
    except OSError:
        return None  # no git available: cannot judge


def _walk_counters(node, found, path="state"):
    """Collect every claims_* number written anywhere in state.json."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k.startswith("claims_") and isinstance(v, int):
                found.append((f"{path}.{k}", k, v))
            else:
                _walk_counters(v, found, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_counters(v, found, f"{path}[{i}]")


def lint_state(state_file=None):
    path = Path(state_file or "retrospec/state.json")
    if not path.is_file():
        print("  no state.json yet (nothing to check)")
        return report("state", 0, [])
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"  FAIL {path}: invalid JSON ({e})")
        return report("state", 1, [f"{path}: invalid JSON"])
    phases = state.get("phases", {}) or {}
    errors, checked = [], 0

    # 1. A `completed` phase must point at a commit that EXISTS. The observed
    #    failures are a prose label ("verify-completed-all-steps-20260725") in
    #    the slot where earlier phases recorded a real sha, and - the cheaper
    #    shortcut - simply omitting the field.
    git_ok = git_object_exists("HEAD")
    cfg0 = load_config()
    want_sha = git_ok and cfg_bool(cfg0, "output.git_checkpoints", True)
    for name, entry in phases.items():
        if not isinstance(entry, dict):
            errors.append(f"phases.{name}: not an object")
            continue
        checked += 1
        status = entry.get("status", "pending")
        if status not in VALID_PHASE_STATUS:
            errors.append(f"phases.{name}.status: unknown value '{status}' "
                          f"(allowed: {', '.join(sorted(VALID_PHASE_STATUS))})")
        if status != "completed":
            continue
        cp = entry.get("checkpoint")
        if cp is None:
            if want_sha:
                errors.append(f"phases.{name}: completed with no checkpoint - "
                              "a phase is completed by scripts/*/checkpoint.*, "
                              "which records the commit it made (set "
                              "output.git_checkpoints: false if this run must "
                              "not commit)")
            continue
        if not isinstance(cp, str) or not re.fullmatch(r"[0-9a-f]{7,40}", cp):
            errors.append(f"phases.{name}.checkpoint: '{cp}' is not a git sha - "
                          "a phase is completed by scripts/*/checkpoint.*, which "
                          "records the commit it made; a hand-written label here "
                          "means the phase was never checkpointed")
        elif git_ok is False:
            pass  # not a git repo at all; the checkpoint script would have said so
        elif git_ok and not git_object_exists(cp):
            errors.append(f"phases.{name}.checkpoint: {cp} does not resolve to a "
                          "commit in this repository")

    # 2. Prefix rule: completion cannot skip a phase.
    cfg = load_config()
    seen_incomplete = None
    for name in PHASE_ORDER:
        entry = phases.get(name) or {}
        status = entry.get("status", "pending") if isinstance(entry, dict) else "pending"
        if phase_disabled(name, cfg):
            continue
        if status == "completed" and seen_incomplete:
            errors.append(f"phases.{name}: completed while '{seen_incomplete}' is not "
                          "(a later phase cannot outrun an earlier one)")
        elif status not in ("completed", "skipped") and seen_incomplete is None:
            seen_incomplete = name

    # 3. Every derived counter must survive a recount. A hand-written
    #    `claims_confirmed: 110` over a ledger holding zero verdicts is exactly
    #    the number that reached summary.md, the report and the published site.
    counters = []
    _walk_counters(state, counters)
    if counters:
        claims = load_claims()
        if claims is None:
            errors.append("state.json carries claims_* counters but "
                          "retrospec/claims/claims.json does not exist")
        else:
            truth = recount_claims(claims)
            for where, key, value in counters:
                checked += 1
                expected = truth.get(key)
                if expected is None:
                    errors.append(f"{where}: unknown counter '{key}' - state.json may "
                                  "only carry counters a script can recompute")
                elif expected != value:
                    errors.append(f"{where}: says {value}, ledger recount says {expected} "
                                  "- derived numbers are written by checkpoint, "
                                  "never by hand")

    # 4. Progress markers must agree with the phase status they describe.
    for name in PHASE_ORDER:
        prog = Path(f"retrospec/{name}-progress.md")
        entry = phases.get(name) or {}
        if not prog.is_file() or not isinstance(entry, dict):
            continue
        if entry.get("status") != "completed":
            continue
        checked += 1
        m = re.search(r"(?im)^\W*status\W*:\s*(.+)$", prog.read_text(encoding="utf-8", errors="replace"))
        if m and "progress" in m.group(1).lower():
            errors.append(f"{prog}: says 'Status: {m.group(1).strip()[:30]}' while "
                          f"state.json calls '{name}' completed")
    return report("state", checked, errors)


# --------------------------------------------------------------------------
# gate: the lints a phase must pass before it may be called completed.
# --------------------------------------------------------------------------
def gate_steps(phase, cfg):
    """[(label, thunk)] for PHASE. `state` runs for every phase: a run may not
    checkpoint anything while its own bookkeeping is inconsistent."""
    max_packets = cfg_int(cfg, "analysis.max_unit_packets", 6)
    consensus = cfg_int(cfg, "verification.consensus", 3)
    steps = {
        "init": [("substrate", lint_substrate)],
        "survey": [("coverage", lint_coverage),
                   ("granularity", lambda: lint_granularity(max_packets))],
        "excavate": [("anchors", lambda: lint_anchors(["retrospec/units"], None)),
                     ("excavation", lambda: lint_excavation(
                         cfg_int(cfg, "analysis.min_unit_anchors", 2),
                         cfg_list(cfg, "analysis.scope_units")))],
        # `retrospec/adrs` was missing here: the phase WRITES the ADRs and did
        # not lint them, so two anchors citing line 403 of a 178-line file rode
        # through a green gate. A phase must lint everything it produces - the
        # omission was found only because the benchmark scorer, which walks the
        # whole workspace, disagreed with the gate.
        "interpret": [("anchors", lambda: lint_anchors(
                          ["retrospec/system", "retrospec/anomalies.md",
                           "retrospec/adrs"], None)),
                      ("mermaid", lambda: lint_mermaid(["retrospec/system"])),
                      ("interpretation", lambda: lint_interpretation(
                          cfg_int(cfg, "interpret.min_artifact_anchors", 3),
                          cfg_list(cfg, "analysis.scope_units")))],
        "specify": [("specs", lambda: lint_specs(
                        cfg.get("output.specs_dir"),
                        cfg_int(cfg, "specify.min_frs", 1),
                        cfg_int(cfg, "specify.min_evidence", 1))),
                    ("traceability", lambda: lint_traceability(
                        cfg_int(cfg, "specify.max_unaccounted_pct", 33),
                        cfg_int(cfg, "specify.max_defer_pct", 40))),
                    ("anchors", lambda: lint_anchors([cfg.get("output.specs_dir") or "specs"], None))],
        "verify": [("anchors", lambda: lint_anchors(
                       [], "retrospec/claims/claims.json")),
                   ("verify-coverage", lambda: lint_verify_coverage(None, consensus))],
        "site": [],
    }.get(phase)
    if steps is None:
        return None
    return steps + [("state", lint_state)]


def run_gate(phase):
    cfg = load_config()
    if phase == "verify" and (cfg.get("verification.mode") or "").lower() == "off":
        print(f"gate {phase}: SKIPPED (verification.mode: off)")
        return 0
    steps = gate_steps(phase, cfg)
    if steps is None:
        print(f"gate: unknown phase '{phase}' (expected one of "
              f"{', '.join(PHASE_ORDER)})", file=sys.stderr)
        return 2
    failed = []
    for label, thunk in steps:
        print(f"--- gate {phase}: {label}")
        try:
            rc = thunk()
        except Exception as e:                                  # noqa: BLE001
            print(f"  FAIL {label} raised {type(e).__name__}: {e}")
            rc = 1
        if rc != 0:
            failed.append(label)
    if failed:
        print(f"gate {phase}: FAIL ({', '.join(failed)}) - the phase is NOT "
              "complete; fix the violations above and re-run the checkpoint")
        return 1
    print(f"gate {phase}: PASS ({len(steps)} lint(s))")
    return 0


def report(name, checked, errors):
    for e in errors[:50]:
        print(f"  FAIL {e}")
    if len(errors) > 50:
        print(f"  ... and {len(errors) - 50} more")
    status = "PASS" if not errors else "FAIL"
    print(f"lint {name}: {status} ({checked} checked, {len(errors)} violations)")
    return 0 if not errors else 1


def main():
    ensure_project_root()
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "anchors":
        claims = None
        if "--claims" in args:
            i = args.index("--claims")
            claims = args[i + 1]
            args = args[:i] + args[i + 2:]
        return lint_anchors(args, claims)
    if cmd == "coverage":
        return lint_coverage()
    if cmd == "traceability":
        cfg = load_config()
        max_unaccounted = cfg_int(cfg, "specify.max_unaccounted_pct", 33)
        max_defer = cfg_int(cfg, "specify.max_defer_pct", 40)
        if "--max-unaccounted" in args:
            i = args.index("--max-unaccounted")
            max_unaccounted = int(args[i + 1])
        if "--max-defer" in args:
            i = args.index("--max-defer")
            max_defer = int(args[i + 1])
        return lint_traceability(max_unaccounted, max_defer)
    if cmd == "state":
        state_file = None
        if "--state" in args:
            state_file = args[args.index("--state") + 1]
        return lint_state(state_file)
    if cmd == "excavation":
        cfg = load_config()
        floor = cfg_int(cfg, "analysis.min_unit_anchors", 2)
        scope = cfg_list(cfg, "analysis.scope_units")
        if "--units" in args:
            try:
                scope = [u.strip() for u in args[args.index("--units") + 1].split(",")
                         if u.strip()]
            except IndexError:
                print("excavation: --units needs a comma-separated list",
                      file=sys.stderr)
                return 2
        if "--min-anchors" in args:
            try:
                floor = int(args[args.index("--min-anchors") + 1])
            except (IndexError, ValueError):
                print("excavation: --min-anchors needs an integer", file=sys.stderr)
                return 2
        return lint_excavation(floor, scope)
    if cmd == "interpretation":
        floor = cfg_int(load_config(), "interpret.min_artifact_anchors", 3)
        if "--min-anchors" in args:
            try:
                floor = int(args[args.index("--min-anchors") + 1])
            except (IndexError, ValueError):
                print("interpretation: --min-anchors needs an integer",
                      file=sys.stderr)
                return 2
        return lint_interpretation(floor, cfg_list(load_config(), 'analysis.scope_units'))
    if cmd == "substrate":
        return lint_substrate()
    if cmd == "gate":
        if not args:
            print("gate: usage: lint.py gate PHASE", file=sys.stderr)
            return 2
        if len(args) > 1:
            # Silently swallowing these was worse than useless: an observed run
            # called `gate excavate retrospec/units/<one-unit>/` believing it had
            # scoped the check to that unit, got the whole-project result, and
            # reasoned from it. A gate that accepts an argument it ignores
            # manufactures confidence. To scope, declare analysis.scope_units.
            print(f"gate: unexpected argument(s) {' '.join(args[1:])} - `gate` "
                  "takes a PHASE and nothing else. To check a subset of units, "
                  "declare analysis.scope_units in retrospec-config.yml (or use "
                  "`lint.py excavation --units a,b,c`).", file=sys.stderr)
            return 2
        return run_gate(args[0])
    if cmd == "specs":
        specs_dir, min_frs, min_evidence = None, 1, 1
        if "--specs-dir" in args:
            i = args.index("--specs-dir")
            specs_dir = args[i + 1]
        if "--min-frs" in args:
            i = args.index("--min-frs")
            min_frs = int(args[i + 1])
        if "--min-evidence" in args:
            i = args.index("--min-evidence")
            min_evidence = int(args[i + 1])
        return lint_specs(specs_dir, min_frs, min_evidence)
    if cmd == "granularity":
        max_packets = 6
        if "--max-packets" in args:
            i = args.index("--max-packets")
            max_packets = int(args[i + 1])
        return lint_granularity(max_packets)
    if cmd == "mermaid":
        return lint_mermaid(args)
    if cmd == "verify-coverage":
        claims, consensus = None, None
        if "--claims" in args:
            i = args.index("--claims")
            claims = args[i + 1]
            args = args[:i] + args[i + 2:]
        if "--consensus" in args:
            i = args.index("--consensus")
            consensus = int(args[i + 1])
            args = args[:i] + args[i + 2:]
        return lint_verify_coverage(claims, consensus)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
