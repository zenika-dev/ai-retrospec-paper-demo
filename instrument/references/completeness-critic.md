# Completeness critic (loop-until-dry)

Smaller models stop early: they produce a plausible first pass and declare
done, leaving recall on the table. A bounded critic pass closes that gap
without inflating confidence. Phases that enumerate findings (excavate per
unit, interpret Lens 1 anomalies and Lens 2 rules) run it.

## The pass

After an item's artifacts are written, dispatch ONE critic worker (a fresh
read-only context - it must not be the worker that wrote the artifacts). Give
it: the produced artifact(s), the relevant reference (`confidence.md`,
`anomaly-checklist.md`), and the item's source file list / anchors. It
answers exactly one question:

> **What is MISSING or unproven here?** List concrete gaps only, each as an
> actionable item with a source anchor: an anomaly class never inspected on a
> file that clearly exhibits its idiom; a computed field / branch with no
> `BR-NNN`; a state transition named in code but absent from the state
> machine; a `critical_path` file not read to the end; a `●` with no anchor.

It returns a gap list (possibly empty). It NEVER rewrites the artifacts and
NEVER invents findings - it points at holes.

## The loop

Feed the gaps back for ONE more targeted pass (only the gaps, not a full
re-analysis), then re-run the critic. Stop when the critic returns no new
actionable gap for **`analysis.until_dry_passes`** consecutive rounds
(default 2, shared with verification) or after at most 3 rounds total - a
hard ceiling so a hallucinating critic cannot loop forever. Record the round
count in the phase report.

## Rules

- A gap is actionable only with a source anchor; "maybe look closer" is not a
  gap and is dropped.
- The critic never upgrades confidence: a filled gap carries the glyph its
  own evidence earns (`●`/`◐`/`○`), exactly like a first-pass finding.
- Cost control: the critic is one small worker per item; the targeted
  follow-up reads only the anchored spans the gap names, never the whole
  source again.
