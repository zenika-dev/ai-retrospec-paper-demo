# ADR-0004: Batch-first posting with abend-on-IO-failure, rejects-to-file, no compensation

- **Status:** retro-documented
- **Decided by:** observed in code (POSTTRAN, COMBTRAN and the two COBOL
  posters coexist on-disk)
- **Date:** observed in code

## Context

The bank's daily transaction feed arrives as a flat 350-byte record and must
be validated, posted to the per-category ledger and the account master, and
written to the transaction master. Two COBOL programs exist for this — a
read-only stub (`CBTRN01C`) and the real poster (`CBTRN02C`) — and the
production path is the second.

## Decision

- Run posting as a batch COBOL program with `OPEN I-O` on the account master
  and the category ledger, `OPEN OUTPUT` on the transaction master, and
  `OPEN INPUT` on the feed
  [app/cbl/CBTRN02C.cbl:29-61][app/jcl/POSTTRAN.jcl:28-42]. ●
- Validate with a four-reason lexicon (100 invalid card, 101 account not
  found, 102 over-limit, 103 post-expiration) and *write rejects to a file*
  rather than fail the run; return `RETURN-CODE=4` if any rejects exist
  [app/cbl/CBTRN02C.cbl:180-182, 214-215, 227-231]. ●
- Funnel every hard I/O failure to `CALL 'CEE3ABD'` with `ABCODE=999`,
  `TIMING=0`, after a friendly status pretty-printer
  [app/cbl/CBTRN02C.cbl:707-711][app/cbl/CBTRN02C.cbl:714-727]. ●
- Post in a fixed order — TCATBAL upsert → account REWRITE → master WRITE —
  with no compensation transaction and no rollback on mid-sequence failure
  [app/cbl/CBTRN02C.cbl:440-442, 547-560, 562-579]. ●
- Merge the customer-sourced and system-sourced feeds with a `SORT` and load
  the result back into the master with an IDCAMS `REPRO`
  [app/jcl/COMBTRAN.jcl:22-48]. ●

## Consequences (as observed)

Positive:

- The reject lexicon is the only place in scope where a *business* failure
  has a distinct, auditable code — an abend is reserved for *infrastructure*
  failure, which is the right split
  [app/cbl/CBTRN02C.cbl:214-231]. ●
- Both the `TRAN-PROC-TS` AIX and the 350-byte record layout are defined
  independently of the COBOL program, which keeps the master rebuild (TRANFILE)
  decoupled from a single program's evolution
  [app/jcl/TRANFILE.jcl:82-92][app/cpy/CVTRA05Y.cpy:5-17]. ●

Negative:

- **Posting is not atomic.** TCATBAL is upserted, the account is REWRITTEN,
  and *only then* the master WRITE is attempted; a failure on the last step
  leaves the first two in effect, with no compensating write and no `ROLLBACK`
  semantic in the COBOL layer (TD-4, D2 anomaly class)
  [app/cbl/CBTRN02C.cbl:440-442, 554-579]. ●
- **`RETURN-CODE` is used but not declared** as a WORKING-STORAGE item in
  scope — it relies on a compiler-provided item and its type is not visible
  to any reader of the program [app/cbl/CBTRN02C.cbl:230]. ◐
- **Reason masking**: because the 102 and 103 checks are two independent
  `IF ... ELSE` branches, a transaction that is both over-limit and
  post-expiration is reported as 103 only — the first real cause is lost
  (TD-13) [app/cbl/CBTRN02C.cbl:407-420]. ●
- **`CBTRN01C` is a dead sibling**: it opens the same six files but performs
  no `WRITE`/`REWRITE`, has no JCL binding in scope, and its header claims
  the same "post" function as its sibling (TD-10, D3/D9 anomaly class)
  [app/cbl/CBTRN01C.cbl:155-197][app/cbl/CBTRN01C.cbl:5][app/cbl/CBTRN02C.cbl:5]. ◐
- **The JCL is mislabeled** in two visible places (DISCGRP open error reads
  "DALY REJECTS"; the `DALYREJS` job comment announces a `DELETE TRANSACTION
  MASTER` while the SYSIN runs `DEFINE GENERATIONDATAGROUP`), so an operator
  following the text acts on the wrong job (TD-11; D8-adjacent)
  [app/cbl/CBACT04C.cbl:281][app/jcl/DALYREJS.jcl:19-28]. ●
- The sign convention on `ACCT-CURR-CYC-DEBIT` (stored negative, but the
  credit-limit check subtracts the accumulator) inflates `WS-TEMP-BAL` and is
  the D8 contradictory-logic anomaly in the unit (TD-14)
  [app/cbl/CBTRN02C.cbl:403-405, 547-552]. ◐

## Related

- Debt: TD-4, TD-10, TD-11, TD-13, TD-14 (architecture.md)
- Anomaly classes: D2 (non-atomic), D3/D9 (dead code), D8 (contradictory
  logic)
- ADR-0002 (masters are the shared plane this writes into), ADR-0003 (writes
  the `SYSTRAN` feed that COMBTRAN merges back into the same master)
