# ADR-0006: Maintain the transaction master by destructive reload — posting opens it OUTPUT and a downstream merge restores history

**Status:** retro-documented (reconstructed from the code as it stands; no date
invented).

## Context

The posting program opens the existing transaction master — allocated
`DISP=SHR` — for OUTPUT ● [app/cbl/CBTRN02C.cbl:256] ● [app/jcl/POSTTRAN.jcl:28-29],
which under z/OS VSAM semantics removes all existing records from the cluster ◐;
after a run the master holds only that run's valid daily transactions. History
continuity is delegated to a separate job: `COMBTRAN` SORTs the concatenation of
`AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` + `AWS.M2.CARDDEMO.SYSTRAN(0)` ascending on
`TRAN-ID,1,16,CH` into `TRANSACT.COMBINED(+1)` and REPROs the merge into the
master ● [app/jcl/COMBTRAN.jcl:22-48]. The backup generation is produced by the
scheduler's `TRANBKP` step ◐ ● [app/scheduler/CardDemo.controlm:8] — its job
body is outside the excavated units ○. Rejected records go to a rejects GDG
capped at five generations ● [app/jcl/DALYREJS.jcl:21-28]. Validation is exactly
four checks (xref/100, account/101, overlimit/102, expiration/103) with an
explicit `* ADD MORE VALIDATIONS HERE` placeholder ●
[app/cbl/CBTRN02C.cbl:370-378]; accepted records are posted in fixed order —
category balance, account master, transaction master — ●
[app/cbl/CBTRN02C.cbl:440-442], with `TRAN-ID` copied verbatim from the input ●
[app/cbl/CBTRN02C.cbl:425]. The unit also contains `CBTRN01C`, a program whose
comment promises the same posting but which performs display-only lookups and
is executed by no JCL in the corpus ◐ ● [app/cbl/CBTRN01C.cbl:5].

## Decision

The transaction master is treated as a rebuildable current-cycle store: each
posting run wipes it and reloads it with the run's accepted transactions;
cumulative history is the batch pipeline's job (nightly backup + merge back),
not the store's. Per-record validation is deliberately minimal; rejects are
spooled with a reason trailer rather than blocking the run (RC 4, BR-050); ids
are trusted from the input.

## Consequences, as observed

- **Positive, as it stands.** The master is always one clean cycle of postings
  plus merged history, compact for the timestamp AIX to serve; rejects are
  individually triaged with machine-readable reason codes ●
  [app/cbl/CBTRN02C.cbl:446-465] and the run signals them without abending ●
  [app/cbl/CBTRN02C.cbl:229-231] (BR-050).
- **An interrupted sequence loses the master.** Between POSTTRAN's wipe and
  COMBTRAN's reload, the master holds only the current run; the `BKUP(0)`
  generation that COMBTRAN re-merges is produced outside this unit ○ — an
  interrupted or mis-ordered chain leaves history gone, and whether VSAM's
  load-vs-extend semantics even preserve the wipe as assumed is unproven ◐ —
  **A-100**, **TD-04**, BR-058/BR-059 ● [app/cbl/CBTRN02C.cbl:256] ●
  [app/jcl/COMBTRAN.jcl:23-26].
- **A single duplicate id destroys the run's work.** The verbatim input id is
  the prime key; a duplicate fails the master WRITE and abends mid-file, with
  every earlier transaction's balance updates already committed and no
  checkpoint/restart — **A-108** (HIGH), **TD-04**, BR-057 ●
  [app/cbl/CBTRN02C.cbl:425] ● [app/cbl/CBTRN02C.cbl:562-578].
- **No atomicity across the three writes, and the worst failure is silent.**
  A failed account REWRITE sets reason 109 that no code ever reads: the category
  balance is already updated, the transaction is still written to the master,
  and no reject or abend results — **A-106** (HIGH), **A-107**, **A-104**,
  **TD-03**/**TD-08**, BR-055 ● [app/cbl/CBTRN02C.cbl:554-559] ●
  [app/cbl/CBTRN02C.cbl:440-442]. Error paths abend without closing files, so
  buffered sequential output (rejects) is lost while the VSAM writes persist —
  **A-092**, **A-086**, **TD-03** ● [app/cbl/CBTRN02C.cbl:707-711].
- **The verification twin is dead weight that leaks data.** `CBTRN01C` performs
  no posting, is scheduled by nothing, dumps every daily record including the
  16-byte PAN to SYSOUT, and holds the loop-tail double-lookup defect —
  **A-093**, **A-095**, **A-096**, **A-097**, **TD-10**/**TD-12**, BR-060/BR-061
  ● [app/cbl/CBTRN01C.cbl:5] ● [app/cbl/CBTRN01C.cbl:168] ●
  [app/cbl/CBTRN01C.cbl:164-186].
- **Rejects are evidence with a five-generation shelf life.** The GDG is
  `LIMIT(5) SCRATCH` — the sixth run scratches the oldest reject set — and the
  per-run file gets one primary cylinder; exhausting it abends the money run —
  **TD-14**, BR-048/BR-049 ● [app/jcl/DALYREJS.jcl:26] ●
  [app/jcl/POSTTRAN.jcl:37].
- **Diagnostics mislead the operator.** Close-error branches report another
  file's message and status, and the rejects-GDG job's comment describes
  deleting the transaction master — **A-098**, **A-110**, **A-111**, **TD-13**
  ● [app/cbl/CBTRN01C.cbl:372-373] ● [app/cbl/CBTRN02C.cbl:648-649] ●
  [app/jcl/DALYREJS.jcl:19-28].
