# 0005 — Copybook conventions: prefix-per-role naming plus copy-per-program reuse

- Status: retro-documented
- Date observed: 2026-09-19 (interpret phase, Lens 3)

## Context

The corpus is copybook-heavy: 62 copybooks carrying 7 834 symbols
(`retrospec/ledger/substrate/parser-coverage.md`). Program families are
distinguishable by prefix (`CO*` online CICS, `CB*` batch, `CV*` record
layouts, `CS*` shared/system), and the highest fan-in nodes in the dependency
graph are all copybooks: `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y` (fan-in 20 each),
`COCOM01Y` (19), `CSUSR01Y` (13) ◐ (`retrospec/ledger/communities.json`).

## Decision

- Encode program role in the name prefix: online programs `CO*` (e.g.
  `COSGN00C` [app/cbl/COSGN00C.cbl:22-23], `CBTRN02C` for batch
  [app/cbl/CBTRN02C.cbl:22-23]); record layouts in `CV*` copybooks
  (e.g. `TRAN-RECORD` [app/cpy/CVTRA05Y.cpy:2-18]); shared screen/session data
  in `CS*`/`COCOM01Y` [app/cpy/COCOM01Y.cpy:1], [app/cpy/CSUSR01Y.cpy:17-23];
  compiled BMS symbolics in `app/cpy-bms/` paired 1:1 with `app/bms/` mapsets
  ◐ (pairing per `retrospec/ledger/units.json`).
- Reuse common logic by **copying whole paragraphs into each program** rather
  than factoring shared subprograms: timestamp formatting
  `Z-GET-DB2-FORMAT-TIMESTAMP` ● [app/cbl/CBACT04C.cbl:613-626],
  [app/cbl/CBTRN02C.cbl:692-705]; VSAM status decoding
  `9910-DISPLAY-IO-STATUS`/`Z-DISPLAY-IO-STATUS` in ≥8 batch programs ●
  [app/cbl/CBACT01C.cbl:413], [app/cbl/CBACT02C.cbl:161], [app/cbl/CBACT03C.cbl:161],
  [app/cbl/CBACT04C.cbl:635], [app/cbl/CBTRN01C.cbl:476], [app/cbl/CBTRN02C.cbl:714],
  [app/cbl/CBTRN03C.cbl:633], [app/cbl/CBCUS01C.cbl:161].
- Keep large validation tables in copybooks inline: `CSLKPCDY` ("Lookup code
  repository": phone area codes, US state codes, state+zip) as 88-level value
  lists ● [app/cpy/CSLKPCDY.cpy:1-31].

## Consequences (as observed)

- **Positive:** no link-edit/ownership questions — every program is
  self-contained once compiled; prefixes make a program's role legible from
  its name; the BMS/copybook pairing gives screens a stable generated
  contract ◐.
- **Negative — copies drift and have drifted:** the file-status paragraph's
  copies carry copy-paste errors reporting the wrong file or wrong status in
  close-error paths ● [app/cbl/CBTRN01C.cbl:361-377], [app/cbl/CBTRN02C.cbl:648-651],
  and one copy's header comment already disagrees with its code
  ● [app/cbl/CBACT04C.cbl:140] (debts **D-01**, **D-02** in
  `retrospec/system/architecture.md`).
- **Negative — twin layouts:** the 350-byte transaction record exists twice
  with different prefixes (`TRAN-RECORD` / `DALYTRAN-RECORD`), field-for-field
  identical ● [app/cpy/CVTRA05Y.cpy:2-18], [app/cpy/CVTRA06Y.cpy:2-18]; menu
  options likewise (`COADM02Y` admin [app/cpy/COADM02Y.cpy:19] vs
  `COMEN02Y` user [app/cpy/COMEN02Y.cpy:1]) — every field add is a lockstep
  twin edit (debt **D-03**).
- **Negative — name reuse across meanings:** `FD-ACCT-DATA` is declared twice
  with different lengths in one program ● [app/cbl/CBACT04C.cbl:84-92]
  (debt **D-04**).
- **Negative — data-as-code:** 1 318 lines of lookup tables live as 88-level
  literals ● [app/cpy/CSLKPCDY.cpy:1] — a data change is a recompile, and the
  tables are invisible to any data-oriented tooling.
- **Negative — dead twins accumulate:** `UNUSED1Y` exists in the copybook
  corpus ◐ [app/cpy/UNUSED1Y.cpy:1] (`retrospec/ledger/units.json`,
  "unclassified residue"), and `CBTRN01C` is a full dead program whose only
  divergence from its live twin is a bug the live one fixed ●
  [app/cbl/CBTRN01C.cbl:5], [app/jcl/POSTTRAN.jcl:23], EOF-tail
  [app/cbl/CBTRN01C.cbl:164-186] (debt **D-21**).
