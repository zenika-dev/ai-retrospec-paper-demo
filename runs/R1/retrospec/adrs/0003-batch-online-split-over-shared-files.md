# ADR-0003 — Two execution halves that never call each other and meet only on the file system

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record exists in the repository.
- **Coverage:** reconstructed from 3 of 15 units — see `0000-adr-index.md`.

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` The estate has an online half — CICS pseudo-conversational COBOL over 3270
BMS maps, entered by transaction id [app/cbl/COSGN00C.cbl:23],
[app/csd/CARDDEMO.CSD:378-380] — and a batch half of standalone COBOL run by
JCL steps, with no CICS and no SQL: `CBTRN02C` takes no parameters and issues
exactly one external `CALL`, the Language Environment abend service
[app/cbl/CBTRN02C.cbl:193], [app/cbl/CBTRN02C.cbl:707-711].

`●` Both halves address the *same* VSAM clusters with `DISP=SHR`
[app/jcl/POSTTRAN.jcl:28-42], [app/csd/CARDDEMO.CSD:1-12].

## Decision as observed

**Split the system by execution mode rather than by domain; let the two halves
share state exclusively through the VSAM clusters, with no program-to-program
call, no queue and no API between them.**

`●` The only online-to-online handover is `XCTL` with a commarea
[app/cbl/COSGN00C.cbl:230-239]; the only batch-to-batch handover is a dataset
— the interest run writes `SYSTRAN(+1)` [app/jcl/INTCALC.jcl:37-41] and the
posting unit's `COMBTRAN` job reads `SYSTRAN(0)` [app/jcl/COMBTRAN.jcl:22-31].

`●` Where batch must coordinate with the online region, it does so **by
operator command inside its own JCL**: `CEMT SET FIL(TRANSACT) CLO` against
region `CICSAWSA`, then the rewrite, then `CEMT SET FIL(TRANSACT) OPE`
[app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:116-122].

## Consequences as observed

### What it buys

1. `●` Each half is independently deployable and independently runnable; the
   batch programs have no CICS dependency of any kind
   [app/cbl/CBTRN02C.cbl:29-61].
2. `●` The integration surface is one thing — a record layout — rather than a
   protocol (see ADR-0005).

### What it costs — observed, not predicted

1. `●` **The shared entity has two writers and no owner.** `ACCOUNT-RECORD` is
   `REWRITE`n by the poster [app/cbl/CBTRN02C.cbl:554] and by the interest run
   [app/cbl/CBACT04C.cbl:356]; `TRAN-RECORD` is written by both
   [app/cbl/CBTRN02C.cbl:564], [app/cbl/CBACT04C.cbl:500]. Neither coordinates
   with the other.
2. `●` **"Current cycle" has no calendar meaning.** `ACCT-CURR-CYC-CREDIT` and
   `ACCT-CURR-CYC-DEBIT` are grown by the poster on every posted transaction
   [app/cbl/CBTRN02C.cbl:548-552] and zeroed *only* by the interest run
   [app/cbl/CBACT04C.cbl:353-354]. The credit-limit check that gives the system
   its only spending control is computed from those buckets
   [app/cbl/CBTRN02C.cbl:403-413]. So the term means **"since the last interest
   run"**, and if that run is skipped the limit check degrades monotonically
   while still returning an answer. Debt item **D-23**; no job dependency
   enforces the order [app/jcl/POSTTRAN.jcl:1-42], see ADR-0009.
3. `●` **Batch reaches into the online region's runtime.** The close/reopen pair
   is a pair of SDSF console commands inside a batch job
   [app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:116-122]; nothing in the
   online half knows it is about to lose its files.
4. `◐` **The reopen step has no `COND=EVEN`**, so an abend between the two
   leaves the CICS region without the transaction master and its alternate index
   until an operator intervenes [app/jcl/TRANFILE.jcl:116-122]. Debt item
   **D-15**.
5. `●` **Nothing spans the two halves transactionally.** There is no
   `SYNCPOINT`, checkpoint or `RESTART=` in the batch programs or their jobs
   [app/cbl/CBTRN02C.cbl:193-727], [app/jcl/POSTTRAN.jcl:1-42] — debt item
   **D-09**, see ADR-0008 — and the online files are declared
   `RECOVERY(NONE)` [app/csd/CARDDEMO.CSD:7-9], debt item **D-16**.
6. `●` **The two halves also speak different dialects of the same language.**
   The canonical ledger records **zero** name collisions between the online unit
   and the two batch units, and a genuine type disagreement where the concepts
   do meet: `CDEMO-CARD-NUM PIC 9(16)` [app/cpy/COCOM01Y.cpy:41] against
   `PIC X(16)` on every batch record [app/cpy/CVACT03Y.cpy:5]. No translation
   layer exists between them [app/cbl/COSGN00C.cbl:72-257].

## Alternatives

`○` Not recorded. `◐` A queue-based handover was technically available in this
estate — MQ is used by the unexcavated authorization unit
[app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262] — but nothing states why
the core does not use it.

## Related

`retrospec/system/architecture.md` §1, §3 (D-09, D-15, D-16, D-23);
`retrospec/system/bounded-contexts.md` §4.2; ADR-0006, ADR-0008, ADR-0009.
