# ADR-0008 — Abend is the error strategy: no syncpoint, no restart, no compensation

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record exists in the repository.
- **Coverage:** reconstructed from 3 of 15 units — see `0000-adr-index.md`.

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` The batch programs run outside any transaction manager: `CBTRN02C` uses no
CICS, no SQL and no DL/I, and its single external `CALL` is the Language
Environment abend service [app/cbl/CBTRN02C.cbl:193],
[app/cbl/CBTRN02C.cbl:707-711]. They nevertheless move money across three files
per input record [app/cbl/CBTRN02C.cbl:503-528],
[app/cbl/CBTRN02C.cbl:545-559], [app/cbl/CBTRN02C.cbl:562-579].

## Decision as observed

**Handle every unexpected I/O condition by displaying a status and terminating
the address space with `CEE3ABD`, code `999`, timing `0`.**

`●`

```cobol
9999-ABEND-PROGRAM.
    DISPLAY 'ABENDING PROGRAM'
    MOVE 0 TO TIMING
    MOVE 999 TO ABCODE
    CALL 'CEE3ABD' USING ABCODE, TIMING.
```

[app/cbl/CBTRN02C.cbl:707-711], with the same five lines in the interest run
[app/cbl/CBACT04C.cbl:628-632] and in `CBTRN01C` — where the paragraph carries a
different name, `Z-ABEND-PROGRAM`, for an identical body
[app/cbl/CBTRN01C.cbl:469-473]: the routine was copied, not shared.

`●` Business-level rejects are a *different* mechanism: a reason code and a
description appended to the input record and written to a GDG
[app/cbl/CBTRN02C.cbl:176-182], [app/cbl/CBTRN02C.cbl:445-451], with step return
code `4` when at least one record was rejected [app/cbl/CBTRN02C.cbl:230].

## Consequences as observed

### What it buys

1. `●` Failure is loud and immediate; no run continues on corrupt state
   [app/cbl/CBTRN02C.cbl:537-542].
2. `●` The business-level reject path is separate and non-fatal, so bad input
   does not stop the run [app/cbl/CBTRN02C.cbl:445-451].

### What it costs — observed, not predicted

1. `●` **There is nothing to roll back to.** No `SYNCPOINT`, no checkpoint, no
   `RESTART=` exists in the programs or the jobs
   [app/cbl/CBTRN02C.cbl:193-727], [app/jcl/POSTTRAN.jcl:1-42]. Debt item
   **D-09**. An abend halfway through the feed leaves the account and category
   files partially updated, with no marker of how far the run got.
2. `●` **The abend destroys the evidence it just created.** The rejects
   generation is allocated `DISP=(NEW,CATLG,DELETE)`
   [app/jcl/POSTTRAN.jcl:34], so the abend that makes the run interesting
   deletes every reject the run produced. Debt item **D-13**.
3. `●` **The write ordering makes the abend maximally damaging.** Balances are
   REWRITten before the transaction record is written
   [app/cbl/CBTRN02C.cbl:545-559], [app/cbl/CBTRN02C.cbl:562-579], so the
   failure window is exactly the window in which money exists without a record.
   Debt item **D-12**, and ADR-0006.
4. `●` **One path is not even loud.** The account REWRITE is the single I/O in
   the chain with no file-status test; its `INVALID KEY` arm sets reason `109`
   and returns normally [app/cbl/CBTRN02C.cbl:545-559], and `109` never reaches
   the rejects file [app/cbl/CBTRN02C.cbl:180-182]. A lost balance update is
   silent. Debt item **D-17**.
5. `●` **Nothing distinguishes the abend codes.** All three programs abend with
   the same `999` [app/cbl/CBTRN02C.cbl:710], [app/cbl/CBACT04C.cbl:631],
   [app/cbl/CBTRN01C.cbl:472], so the code carries no diagnostic information;
   the `DISPLAY` in the job log is the only signal
   [app/cbl/CBTRN02C.cbl:714-727].
6. `○` **No recovery or restart procedure is written down anywhere** in the
   repository for any excavated job [app/jcl/POSTTRAN.jcl:1-42],
   [app/jcl/COMBTRAN.jcl:1-52]. What an operator should do after an abend is
   simply not recorded.
7. `●` **The online half has the same posture by declaration**: every CICS file
   is `RECOVERY(NONE) FWDRECOVLOG(NO) JOURNAL(NO)`
   [app/csd/CARDDEMO.CSD:7-9] — debt item **D-16** `◐` (declaration read, the
   owning units are not excavated).

## Alternatives

`○` Not recorded.

## Related

`retrospec/system/architecture.md` §3 (D-09, D-12, D-13, D-16, D-17), §4.4;
ADR-0003, ADR-0006, ADR-0009.
