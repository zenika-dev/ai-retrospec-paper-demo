# Confidence and anchoring rules

Every factual statement in every RetroSpec artifact carries an anchor and a
confidence glyph. No exceptions. These rules override style preferences.

## Glyphs (colorblind-safe)

| Glyph | Level | Meaning |
|---|---|---|
| `●` | CONFIRMED | Read directly in the source; the anchor proves it. |
| `◐` | INFERRED | Deduced from patterns or conventions; may be wrong. |
| `○` | GAP | Cannot be determined from the source; needs a human. |

After `/speckit.retrospec.verify` has run, the verifier verdict IS the final
confidence. A generator never upgrades its own confidence.

## Anchors

Format: `[relative/path/from/repo/root.ext:12-40]` (start-end lines) or
`[path.ext:12]` (single line). Rules:

- The path is relative to the repo root and must exist in
  `retrospec/ledger/inventory.json`.
- A `●` without an anchor is invalid - downgrade it to `◐` or add the anchor.
- Anchors are checked mechanically by the lint script; a broken anchor
  quarantines the claim.

## Read flags

- `▲ partial read` - coverage is incomplete: some logic was not read. A
  defect to surface, never to hide.
- `▲ windowed read` - the file WAS fully covered, but in bounded windows
  with intermediate notes (protocol in `excavation-protocol.md`), because
  it exceeds the session budget. Coverage is total; verify re-checks these
  claims first.

## Hard rules

1. **Never count.** File counts, program counts, table counts come from
   `retrospec/ledger/inventory.json` (script-computed). Cite it; never total
   things yourself.
2. **Preserve the source verbatim.** Identifiers, type declarations in
   their native notation (PIC clauses, DDL types, class fields, record
   layouts...), typos (`CATAGORY` stays `CATAGORY`), casing. Never
   normalize or invent "cleaner" names - an invented name poisons every
   downstream artifact.
3. **When in doubt, go lower.** An honest `○` is more useful than a
   misleading `◐`. Confidence inflation is the failure mode this whole
   pipeline exists to prevent.
4. **Expert answers are labeled, not laundered.** A fact provided by a human
   answer is marked `● (expert: Q-NNN)`, never presented as discovered by
   analysis. See `questions.md` lifecycle.
5. **Never call code trivial without reading it.** "Demo", "unused",
   "boilerplate" require having read the main logic end to end. Core
   programs (entry points, anything that computes money, dates, IDs, or
   security decisions) are read fully - if you truncated the read, say so
   with `▲ partial read`.
