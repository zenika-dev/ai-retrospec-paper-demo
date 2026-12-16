# 0004 — Nightly batch window: close CICS files by console command, backup + reload, reopen

- Status: retro-documented
- Date observed: 2026-09-19 (interpret phase, Lens 3)

## Context

Batch and online share the same VSAM masters. Full-structure operations —
deleting and redefining a cluster, rebuilding an alternate index, bulk `REPRO`
loads — cannot run while CICS holds the files open (`CEMT SET FIL(...) OPE`
is the online state ● [app/jcl/TRANFILE.jcl:116-122]). The system has no
scheduler-native file-takeover mechanism in the sources; it has SDSF access to
the CICS console instead.

## Decision

Choreograph a nightly outage window in JCL:

1. close the shared files in CICS by writing console commands through SDSF:
   `/F CICSAWSA,'CEMT SET FIL(TRANSACT ) CLO'` etc. ● [app/jcl/CLOSEFIL.jcl:22-30]
   and per-job variants [app/jcl/TRANFILE.jcl:22-28];
2. backup the transaction master to a GDG (`TRANSACT.BKUP(+1)` via cataloged
   proc `REPROC` ● [app/jcl/TRANBKP.jcl:23-33], then delete the cluster
   [app/jcl/TRANBKP.jcl:40]);
3. re-create/seed where needed: `DELETE` + `DEFINE CLUSTER` + `REPRO` +
   `DEFINE ALTERNATEINDEX` + `DEFINE PATH` + `BLDINDEX` ● [app/jcl/TRANFILE.jcl:32-112],
   [app/jcl/DISCGRP.jcl:22-61];
4. wait a fixed interval (`COBSWAIT` → `CALL 'MVSWAIT'`, PARM `00003600` =
   36 seconds ● [app/jcl/WAITSTEP.jcl:22-26], [app/cbl/COBSWAIT.cbl:37-38],
   [app/asm/MVSWAIT.asm:17]);
5. reopen the files (`CEMT SET FIL(...) OPE`) ● [app/jcl/OPENFIL.jcl:22-30].

The whole chain is scheduled as folder `DAILY-TransactionBackup`:
`CLOSEFIL → TRANBKP → WAITSTEP → OPENFIL`, nightly at 23:00 ●
[app/scheduler/CardDemo.controlm:3-20], duplicated in CA-7 format ◐
[app/scheduler/CardDemo.ca7:1].

## Consequences (as observed)

- **Positive:** no enqueue/serialization product is needed for the heavy
  structural jobs; the window is explicit (a scheduled outage, not an accident),
  and idempotent `DELETE ... IF MAXCC LE 08 THEN SET MAXCC = 0` patterns make
  re-runs survivable ● [app/jcl/TRANFILE.jcl:32-41].
- **Negative — choreography as console text:** the outage window is encoded as
  `/F CICSAWSA,'CEMT ...'` strings inside JCL, bound to the hardcoded region
  name `CICSAWSA` ● [app/jcl/CLOSEFIL.jcl:22-30]; untestable, invisible to
  CSD tooling, fails confusingly on a region rename (debt **D-18** in
  `retrospec/system/architecture.md`).
- **Negative — the window is a guess:** the fixed 36-second sleep
  ● [app/jcl/WAITSTEP.jcl:22-26] either races the backup (too short) or
  extends the outage nightly (too long) (debt **D-19**); an assembler
  busy-wait must be maintained to keep it [app/asm/MVSWAIT.asm:17].
- **Negative — dual scheduler maintenance:** the same flow is maintained in
  Control-M XML and CA-7 input with no cross-check (debt **D-16**).
- **Negative — window ≠ safety for the rest:** jobs outside the window still
  rewrite shared masters `DISP=SHR` while CICS has them open —
  `POSTTRAN`/`INTCALC` read-modify-write `ACCTDATA`/`TCATBALF` against the
  live region ● [app/jcl/POSTTRAN.jcl:39-42], [app/cbl/CBTRN02C.cbl:545-554],
  [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:350-356] (debt **D-17**;
  open question Q-007 in `retrospec/questions.md`).
- **Negative — dynamic submission as glue:** a stored JCL member is submitted
  through the internal reader (`SYSUT2 DD SYSOUT=(A,INTRDR)`) to trigger the
  next job ● [app/jcl/INTRDRJ1.JCL:14-18], hiding control flow from any
  scheduler-level dependency analysis.
- **Related latent defect:** the batch programs the window protects still
  carry the excavated defects — e.g. the interest batch never posts its final
  account (unreachable EOF flush) ● [app/cbl/CBACT04C.cbl:188-222] — so the
  window's correctness cannot compensate for pipeline-level bugs.
