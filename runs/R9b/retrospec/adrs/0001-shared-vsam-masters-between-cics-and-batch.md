# ADR-0001: Share the VSAM masters between the CICS region and batch, guarded only by SHAREOPTIONS and a scheduler close/open window

**Status:** retro-documented (reconstructed from the code as it stands; no date
is recorded — the corpus itself carries disagreeing version stamps, e.g. program
'CardDemo_v2.0-25-gdb72e6b-235 Date: 2025-04-29' ● [app/cbl/CBTRN02C.cbl:730]
vs JCL/copybooks 'CardDemo_v1.0-15-g27d6c6f-68 Date: 2022-07-19' ●
[app/jcl/POSTTRAN.jcl:44]).

## Context

The transaction master cluster is defined `SHAREOPTIONS(2 3)` — cross-region
shareable, integrity not enforced across regions ◐ ● [app/jcl/TRANFILE.jcl:55].
The same cluster is bound online as CICS FILE `TRANSACT` ●
[app/csd/CARDDEMO.CSD:76-78] and reached by batch through a plain DD card ●
[app/jcl/POSTTRAN.jcl:28-29]; the account master is bound online as `ACCTDAT`
● [app/csd/CARDDEMO.CSD:1-3] while both excavated batch programs open it for
read/rewrite ● [app/cbl/CBTRN02C.cbl:311] ● [app/cbl/CBACT04C.cbl:291].
Provisioning quiesces the region first: `CEMT SET FIL(TRANSACT ) CLO` /
`FIL(CXACAIX ) CLO` against `CICSAWSA` ● [app/jcl/TRANFILE.jcl:26-27], reopened
by the mirror step ● [app/jcl/TRANFILE.jcl:120-121]. The schedulers formalize
the window: CA7 runs `CLOSEFIL`, `POSTTRAN`, `OPENFIL` ●
[app/scheduler/CardDemo.ca7:24] ● [app/scheduler/CardDemo.ca7:78] ●
[app/scheduler/CardDemo.ca7:132], and Control-M chains `CLOSEFIL` → `TRANBKP`
→ `WAITSTEP` → `OPENFIL` for the daily backup ●
[app/scheduler/CardDemo.controlm:4] ● [app/scheduler/CardDemo.controlm:8] ●
[app/scheduler/CardDemo.controlm:14] ● [app/scheduler/CardDemo.controlm:20],
with the quiesce/reopen jobs issuing the CEMT commands ●
[app/jcl/CLOSEFIL.jcl:26-30] ● [app/jcl/OPENFIL.jcl:26-30].

## Decision

One physical VSAM store per master, shared without duplication between the
online region and the batch jobs. Cross-region coexistence is delegated to VSAM
`SHAREOPTIONS(2 3)`; batch-to-online coordination is delegated to the
scheduler's close/open window; no application-level record locking, no
arbitration layer, and no batch-to-online calls exist (the only external call in
both excavated batch programs is `CEE3ABD` ● [app/cbl/CBTRN02C.cbl:707-711] ●
[app/cbl/CBACT04C.cbl:628-632]).

## Consequences, as observed

- **Positive, as it stands.** Online inquiry and batch processing see one copy of
  the truth with no replication to reconcile, and provisioning can rebuild a
  master in place inside a scheduled window (BR-005 ● [app/jcl/TRANFILE.jcl:32-41]).
- **Lost updates are structurally possible and undetected.** `CBTRN02C`
  validates by READ and REWRITEs later with no record locking; a concurrent CICS
  update between the two is neither serialized nor detected, so the overlimit
  decision can be stale — **A-112**, **TD-03**, BR-064 ●
  [app/cbl/CBTRN02C.cbl:395-413] ● [app/cbl/CBTRN02C.cbl:547-554].
- **`SHAREOPTIONS(2 3)` explicitly declines cross-region integrity** ◐ ●
  [app/jcl/TRANFILE.jcl:55] — the cluster definition itself says the
  application, not VSAM, is responsible for consistency across the batch/online
  boundary, and no such mechanism exists in the excavated code.
- **The window is the only serialization, and it is fragile.** The close and the
  reopen are separate jobs ● [app/scheduler/CardDemo.ca7:24] ●
  [app/scheduler/CardDemo.ca7:132]; any failure between them leaves the CICS
  files closed with no in-code recovery ◐ — and posting itself runs with
  `DISP=SHR` on the master it wipes and rewrites ● [app/jcl/POSTTRAN.jcl:28-29]
  (with **TD-04**/**A-100**, ADR-0006).
- **The batch world cannot consult the session world at all.** No batch program
  carries a commarea, so no money-moving batch path can check a user or role —
  **TD-02**, BR-063 ● [app/jcl/POSTTRAN.jcl:23] ● [app/cbl/CBTRN02C.cbl:193-234].
- Money-path abends leave partial state committed with no rollback — **A-104**,
  **A-086**, **A-092**, BR-002, **TD-03** ● [app/cbl/CBTRN02C.cbl:440-442] ●
  [app/cbl/CBTRN02C.cbl:707-711] ● [app/cbl/CBACT04C.cbl:628-632].
