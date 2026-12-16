# ADR-0006 — Posting writes the transaction master by replacement: `OPEN OUTPUT` in the program, IDCAMS REPRO in the job stream

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record exists in the repository.
- **Coverage:** reconstructed from 3 of 15 units — see `0000-adr-index.md`.

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` The daily poster `CBTRN02C` reads a sequential feed, validates each record,
updates the category balance and the account, and writes a transaction record
[app/cbl/CBTRN02C.cbl:346], [app/cbl/CBTRN02C.cbl:424-440]. Around it, four JCL
members define, seed, index and merge the same cluster
[app/jcl/TRANFILE.jcl:1-125], [app/jcl/TRANIDX.jcl:1-58],
[app/jcl/COMBTRAN.jcl:1-52], [app/jcl/DALYREJS.jcl:1-32].

## Decision as observed

**Treat the transaction master as a file to be (re)loaded rather than a table to
be appended: the program opens it `OUTPUT`, and the job stream rebuilds it with
IDCAMS `DELETE` / `DEFINE` / `REPRO`.**

`●` In the program:

```cobol
0100-TRANFILE-OPEN.
    MOVE 8 TO APPL-RESULT.
    OPEN OUTPUT TRANSACT-FILE
```

[app/cbl/CBTRN02C.cbl:254-256], followed by plain `WRITE FD-TRANFILE-REC FROM
TRAN-RECORD` per posted transaction [app/cbl/CBTRN02C.cbl:562-564].

`●` In the job stream: `TRANFILE` closes the CICS files, `DELETE`s the cluster
and the alternate index, `DEFINE`s them again and REPROs a seed file in
[app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:33-40],
[app/jcl/TRANFILE.jcl:44-62], and `COMBTRAN` sorts the backup together with the
interest run's output on `SORT FIELDS=(TRAN-ID,A)` and REPROs the result over
the master [app/jcl/COMBTRAN.jcl:22-48].

## Consequences as observed

### What it buys

1. `●` The write path is the simplest one VSAM offers — a load open and
   sequential `WRITE`s, with no read-before-write and no update-in-place
   [app/cbl/CBTRN02C.cbl:256], [app/cbl/CBTRN02C.cbl:564].
2. `●` A rebuild of the master and its alternate index is one job, repeatable
   from a flat file [app/jcl/TRANFILE.jcl:44-111].

### What it costs — observed, not predicted

1. `●` **`OPEN OUTPUT` on a KSDS is a load open: it resets the cluster.** The
   live transaction master is opened this way on every posting run
   [app/cbl/CBTRN02C.cbl:256], [app/jcl/POSTTRAN.jcl:28-29]. `◐` The artefact an
   operator would inspect to notice a double post is therefore the one that
   hides it. Debt item **D-11**.
2. `●` **Posting is not idempotent.** A re-run re-applies every `ADD` to the
   account balance [app/cbl/CBTRN02C.cbl:547] and to the category balance
   [app/cbl/CBTRN02C.cbl:508], while the transaction master — the only place the
   duplicate would be visible — has just been reset by the load open. `◐` Debt
   item **D-10**.
3. `●` **The master is never read before it is written**, so nothing detects a
   duplicate `TRAN-ID` [app/cbl/CBTRN02C.cbl:256]. When VSAM does reject one,
   the failure surfaces at the `WRITE` — *after* both balances have already been
   moved [app/cbl/CBTRN02C.cbl:562-578] — and the response is an abend
   [app/cbl/CBTRN02C.cbl:707-711]. Combined with ADR-0005's two `TRAN-ID`
   families, collisions are a live possibility, not a theoretical one
   [app/cbl/CBACT04C.cbl:476-480], [app/cbl/CBTRN02C.cbl:425].
4. `●` **Money is persisted before its evidence.** `2800-UPDATE-ACCOUNT-REC`
   REWRITEs the account [app/cbl/CBTRN02C.cbl:545-559] and only then does
   `2900-WRITE-TRANSACTION-FILE` write the record
   [app/cbl/CBTRN02C.cbl:562-579]. An abend between the two leaves the money
   moved with no transaction to explain it. Debt item **D-12**.
5. `●` **The account REWRITE has no file-status check at all**, and its
   `INVALID KEY` arm sets reason `109` which nothing ever reads
   [app/cbl/CBTRN02C.cbl:545-559]. The one write in the chain that could fail
   silently is the one that moves the balance. Debt item **D-17**.
6. `●` **The merge that reunites the two writers has no de-duplication and no
   discriminator**: one `SORT FIELDS=(TRAN-ID,A)` over the backup and the
   interest output, then `REPRO` [app/jcl/COMBTRAN.jcl:22-48]. Two records with
   the same id from the two id families are a data outcome, not an error.
7. `◐` **The whole strategy depends on the surrounding jobs running in the right
   order, and nothing enforces it**: there is no `COND=` anywhere in the five
   posting jobs [app/jcl/POSTTRAN.jcl:1-42], [app/jcl/COMBTRAN.jcl:1-52],
   [app/jcl/TRANFILE.jcl:1-125], [app/jcl/TRANIDX.jcl:1-58],
   [app/jcl/DALYREJS.jcl:1-32]. Debt item **D-14**, see ADR-0009.

## Alternatives

`○` Not recorded. `◐` `OPEN I-O` with keyed `WRITE`s is used for the account and
category files in the very same program [app/cbl/CBTRN02C.cbl:311],
[app/cbl/CBTRN02C.cbl:467-542], so the alternative was in the author's hands;
nothing says why the master is treated differently.

## Related

`retrospec/system/architecture.md` §2.2, §3 (D-10, D-11, D-12, D-14, D-17);
`retrospec/system/erd.md` §4; ADR-0005, ADR-0008, ADR-0009.
