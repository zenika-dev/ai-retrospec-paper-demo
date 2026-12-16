# Optional sections: the toggle contract

The tier classification and the dependency graph live in
[`../README.md`](../README.md#what-is-mandatory-what-you-can-turn-off). This
file is the operational half: the exact keys, what each one skips, and how the
choice is asked, persisted and reported.

**Only Tier 2 and Tier 3 are switchable.** Tier 0 (init, survey, excavate and
the questions it emits) and Tier 1 (rules, permissions, anomalies, specs,
traceability) have no toggle and never get one: they are the base of the
analysis, and every downstream number is computed from them.

## The seven toggles

All default to **enabled**. A run that asks nothing produces the full report.

| Key | Sections | Artifacts skipped when `false` |
|---|---|---|
| `sections.architecture` | #2 + #10 | `system/architecture.md`, `adrs/**` |
| `sections.c4` | #3 + #5 | `system/c4-context.md`, `system/c4-containers.md`, `system/c4-components.md` |
| `sections.erd` | #6 | `system/erd.md` |
| `sections.state_machines` | #7 (partial) | `system/state-machines.md` |
| `sections.bounded_contexts` | #4 (partial) | `system/bounded-contexts.md` |
| `verification.mode: off` | #12 | the whole `verify` phase, `claims/**` |
| `output.site: false` | #1 | `summary.md`, `index.html` |

`architecture` and `adrs` are ONE toggle because an ADR states consequences as
observed and links back to the debt table in `architecture.md`; the three C4
levels are ONE toggle because they are the same diagram set at three zooms and
share their evidence (actors from `permissions.md`, containers from the stack
profile). Everything else is independent.

What a toggle does NOT do:

- it never changes excavation. The unit artifacts are produced in full
  whatever is switched off — that is why switching things off is safe to
  revisit: re-enable a section later and re-run `interpret`, no re-excavation.
- it never relaxes a gate. `lint.py anchors` and `lint.py mermaid` iterate
  over the files that EXIST, so a skipped artifact is not a violation. The
  `traceability` universe (rules + anomalies) is Tier 1 and untouched.
- it never lets a phase claim more than it did. `state.json sections` records
  the choice and the phase report names every section skipped by decision, so
  an absent artifact is never read as an oversight.

## Asking, once

`/speckit.retrospec.run` asks ONE question before the first phase, listing the
seven toggles with everything pre-selected, and it asks it only when all three
hold:

1. no `sections` block is recorded in `state.json` yet (a resumed run reuses
   the recorded answers and NEVER re-asks);
2. the arguments carry no explicit selection;
3. the host can actually put a question to a human.

Otherwise: keep everything enabled and record why (`"sections_source":
"default" | "arguments" | "user" | "config"`).

Argument forms, which skip the prompt entirely (the reproducible path — use
these for benchmarks and CI):

```
/speckit.retrospec.run --all                       # everything on, no question
/speckit.retrospec.run --without erd,c4            # everything except those
/speckit.retrospec.run --only architecture,erd     # only these Tier 2/3 sections
```

Names accepted in `--without` / `--only`: `architecture`, `c4`, `erd`,
`state_machines`, `bounded_contexts`, `verify`, `site` (the last two are the
Tier 3 phases; `verify` maps to `verification.mode`, `site` to `output.site`).

## Persisting the answer

Two writes, both needed, for two different readers:

1. **`.specify/extensions/retrospec/retrospec-config.local.yml`** — the
   scripts' reader. The lints and the checkpoint gate resolve
   `verification.mode` and `output.site` from the CONFIG, not from
   `state.json`: `lint.py phase_disabled` is what exempts a disabled phase
   from the prefix rule. An answer that never reaches the config would make
   the `site` checkpoint fail on a `verify` the user deliberately turned off.
   Write only the keys the user changed, under their sections, merging with
   what is already there.
2. **`state.json sections`** — the run's own record, and the reason the prompt
   never fires twice:

   ```json
   "sections": {
     "architecture": true, "c4": false, "erd": true,
     "state_machines": true, "bounded_contexts": true,
     "verify": true, "site": true,
     "sections_source": "user", "decided_at": "2026-07-27T10:12:00+00:00"
   }
   ```

   This is a recorded DECISION, not a derived value, so the agent writes it —
   like `execution_mode`. The checkpoint script preserves it.

## Consuming it

- **`interpret`** reads the five Tier 2 keys before dispatching. A disabled
  artifact is not produced and its lens brief does not mention it; a lens
  whose artifacts are ALL disabled is not dispatched at all (with
  `architecture`, `c4`, `erd` and `bounded_contexts` off, Lens 3 has nothing
  left to do). `permissions.md` and `rules.md` stay mandatory even with `c4`
  off — the S2 anomaly class needs the enforcement points.
- **`status`** derives `interpret` completeness over the ENABLED artifacts
  only, so a deliberately reduced run reports `●`, not `◐`.
- **`site`** renders whatever exists and skips the rest (already true, no
  special case), and names the skipped sections in its report.
- **`verify`** and **`site`** are skipped as phases by `run`, exactly as they
  already are when the config carries those values.
