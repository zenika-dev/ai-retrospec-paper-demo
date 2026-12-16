# ADR-0002: VSAM KSDS clusters as the system of record, with alternate indexes, GDG staging and fixed-length text records

**Status:** retro-documented (reconstructed from the code as it stands; no date
invented).

## Context

Every excavated store is a VSAM KSDS with an explicit key and record size: the
transaction master `KEYS(16 0)` `RECORDSIZE(350 350)` `SHAREOPTIONS(2 3)`
`ERASE` ● [app/jcl/TRANFILE.jcl:49-62]; user security `KEYS(8,0)`
`RECORDSIZE(80,80)` ● [app/jcl/DUSRSECJ.jcl:64-71]; disclosure groups
`KEYS(16 0)` `RECORDSIZE(50 50)` ● [app/jcl/DISCGRP.jcl:36-41]; account, xref
and card masters defined by their units ● [app/jcl/ACCTFILE.jcl:36] ●
[app/jcl/XREFFILE.jcl:39] ● [app/jcl/CARDFILE.jcl:50]. Secondary access is by
alternate index: the master carries an AIX on the processed timestamp
(`KEYS(26 304)` `NONUNIQUEKEY` `UPGRADE`) ● [app/jcl/TRANFILE.jcl:79-91], and
staged outputs are GDG generations — `SYSTRAN(+1)` ● [app/jcl/INTCALC.jcl:37-41],
`DALYREJS(+1)` ● [app/jcl/POSTTRAN.jcl:34-38], the merged history ●
[app/jcl/COMBTRAN.jcl:33-37]. Records are fixed-length COBOL copybooks shared
across programs: `TRAN-RECORD` 350 bytes ● [app/cpy/CVTRA05Y.cpy:4-18],
`SEC-USER-DATA` 80 ● [app/cpy/CSUSR01Y.cpy:17-23], `DIS-GROUP-RECORD` 50 ●
[app/cpy/CVTRA02Y.cpy:4-10]. Provisioning is wholesale delete → define → REPRO
from a flat seed (BR-005 ● [app/jcl/TRANFILE.jcl:32-41] ● [app/jcl/TRANFILE.jcl:67-75]).
Despite DB2-style field names (`DB2-FORMAT-TS`), no SQL/DB2 access exists in
either excavated batch program — the "DB2 format" is pure string formatting of
`FUNCTION CURRENT-DATE` ● [app/cbl/CBTRN02C.cbl:692-705] (BR-004).

## Decision

The system of record for accounts, transactions, cards, users, rates and
category balances is VSAM KSDS clusters; secondary access paths are VSAM
alternate indexes; staged and derived data live in GDG generations and flat
files; data crosses programs only as fixed-length record layouts shared by
copybook (Kernel B, architecture.md §2.3). Dates and timestamps persist as
untyped character strings inside those records.

## Consequences, as observed

- **Positive, as it stands.** Keyed random access by card, account, user and
  transaction id is one READ away (e.g. the credential lookup ●
  [app/cbl/COSGN00C.cbl:211-219]); the timestamp AIX provides time-ordered
  access over the master ● [app/jcl/TRANIDX.jcl:22-34]; wholesale provisioning
  makes every dataset reproducible from a seed (BR-005).
- **The prime key is whatever the input carried.** Posting takes `TRAN-ID`
  verbatim from the daily record as the master's prime key; one duplicate id
  abends the whole run mid-file after earlier balances were committed —
  **A-108**, **TD-04**, BR-057 ● [app/cbl/CBTRN02C.cbl:425] ●
  [app/cbl/CBTRN02C.cbl:562-578]. The interest unit's generated ids collide
  across runs for the same reason (**TD-07**, ADR-0005).
- **Dates as untyped text decide business outcomes by raw string compare.** The
  expiration check `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` is correct
  only under an undocumented cross-copybook 'YYYY-MM-DD' contract owned by an
  unexcavated unit ○ — any divergence silently mis-decides — **A-102**, **TD-09**,
  BR-044 ● [app/cbl/CBTRN02C.cbl:414-420].
- **Money fields are `PIC S9(09)V99` with silent overflow.** The ADDs carry no
  `ON SIZE ERROR`; overflow leaves the destination undefined and the run
  continues on corrupted balances — **A-105**, **TD-06**, BR-056 ●
  [app/cbl/CBTRN02C.cbl:508] ● [app/cbl/CBTRN02C.cbl:527].
- **The alternate-index wiring is convention, not contract.** The account→card
  lookup reads by alternate key against the base-cluster ASSIGN while the AIX
  path sits on a `XREFFIL1` DD no SELECT references — it resolves only via
  catalog/runtime convention ◐ — **A-088**, **TD-16**, BR-036 ●
  [app/cbl/CBACT04C.cbl:34-39] ● [app/jcl/INTCALC.jcl:29-32]. The AIX
  allocation even inverts the base cluster's cylinder quantities ●
  [app/jcl/TRANFILE.jcl:89] vs ● [app/jcl/TRANFILE.jcl:50].
- **Wholesale provisioning destroys as it reproduces.** Re-running a
  provisioning job resets the dataset to its seed (BR-005) — safe for a demo,
  indistinguishable from data loss in production semantics, and the delete is
  only tolerated, never versioned ● [app/jcl/TRANFILE.jcl:32-41].
- Layouts are shared as copybooks, so the same FD wrapper names are re-declared
  with different lengths in different programs (`FD-ACCT-DATA` `X(289)` vs
  `X(334)`) — name conflicts the canonical ledger records verbatim rather than
  resolves — **A-089**, **A-099**, **TD-12** ● [app/cbl/CBTRN01C.cbl:89] ●
  [app/cbl/CBACT04C.cbl:92].
