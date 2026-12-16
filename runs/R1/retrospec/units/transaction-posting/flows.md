# Unit `transaction-posting` — flows

`●` CONFIRMED · `◐` INFERRED · `○` GAP

---

## 1. Job-level map

| Job | Trigger | Steps | Persisted effect |
|---|---|---|---|
| `TRANFILE` | `○` operator, one-off / re-baseline | close CICS files, DELETE + DEFINE the KSDS, REPRO the seed file, DEFINE AIX + PATH + BLDINDEX, reopen CICS files [app/jcl/TRANFILE.jcl:22-122] | `●` transaction master recreated and seeded from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` [app/jcl/TRANFILE.jcl:67-75] |
| `TRANIDX` | `○` operator | DEFINE AIX, DEFINE PATH, BLDINDEX [app/jcl/TRANIDX.jcl:22-54] | `●` alternate index on `TRAN-PROC-TS` rebuilt [app/jcl/TRANIDX.jcl:27] |
| `DALYREJS` | `○` operator, one-off setup | DEFINE GDG base [app/jcl/DALYREJS.jcl:21-28] | `●` `AWS.M2.CARDDEMO.DALYREJS` GDG, `LIMIT(5) SCRATCH` |
| `POSTTRAN` | `◐` daily batch | `STEP15 EXEC PGM=CBTRN02C` [app/jcl/POSTTRAN.jcl:23] | `●` account master + category balances updated; transaction master reloaded; rejects generation catalogued |
| `COMBTRAN` | `◐` after posting and after the interest run | `STEP05R` SORT, `STEP10` IDCAMS REPRO [app/jcl/COMBTRAN.jcl:22-48] | `●` transaction master loaded with the sorted union of `TRANSACT.BKUP(0)` and `SYSTRAN(0)` |
| — | — | `CBTRN01C` | `●` **no job runs it**; it would persist nothing anyway [app/cbl/CBTRN01C.cbl:154-197] |

`◐` The daily sequence implied by the dataset dependencies is
`POSTTRAN` → (interest run writes `SYSTRAN(+1)`) → `COMBTRAN`, because
`COMBTRAN` consumes `SYSTRAN(0)` [app/jcl/COMBTRAN.jcl:26] and REPROs into the
master that `POSTTRAN` has just emptied [app/cbl/CBTRN02C.cbl:256],
[app/jcl/COMBTRAN.jcl:45-48]. `○` No scheduler definition, PROC or run book in
the repository states the order — Q-02.

---

## 2. End-to-end path of ONE transaction (the critical path)

`●` Trigger: one 350-byte record in `AWS.M2.CARDDEMO.DALYTRAN.PS`
[app/jcl/POSTTRAN.jcl:30-31].

1. `●` `READ DALYTRAN-FILE INTO DALYTRAN-RECORD`; status `'10'` ends the run,
   any status other than `'00'`/`'10'` abends [app/cbl/CBTRN02C.cbl:346-368].
2. `●` `ADD 1 TO WS-TRANSACTION-COUNT`; reason and description reset
   [app/cbl/CBTRN02C.cbl:206-209].
3. `●` **Validation 1** — `READ XREF-FILE` keyed on `DALYTRAN-CARD-NUM`.
   Not found → reason `100`, go to step 8 [app/cbl/CBTRN02C.cbl:380-392].
4. `●` **Validation 2** — `READ ACCOUNT-FILE` keyed on `XREF-ACCT-ID`.
   Not found → reason `101`, go to step 8 [app/cbl/CBTRN02C.cbl:393-399].
5. `●` **Validation 2a** — `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT -
   ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; if `ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`
   pass, else reason `102` [app/cbl/CBTRN02C.cbl:403-413].
6. `●` **Validation 2b** — if `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)`
   pass, else reason `103`, **overwriting any 102**
   [app/cbl/CBTRN02C.cbl:414-420].
7. `●` If the reason is still 0 → post (steps 9-12); else → reject (step 8)
   [app/cbl/CBTRN02C.cbl:211-216].
8. `●` **Reject**: `ADD 1 TO WS-REJECT-COUNT`; build the 430-byte record from
   the whole input record plus the trailer; `WRITE FD-REJS-RECORD`; a failed
   write abends [app/cbl/CBTRN02C.cbl:214-215],
   [app/cbl/CBTRN02C.cbl:446-465]. Persisted to
   `AWS.M2.CARDDEMO.DALYREJS(+1)` — which is **deleted if the step later
   abends** [app/jcl/POSTTRAN.jcl:34]. End of path.
9. `●` **Post, 1/4** — populate `TRAN-RECORD` from `DALYTRAN-RECORD` and stamp
   `TRAN-PROC-TS` with the current clock [app/cbl/CBTRN02C.cbl:425-438].
10. `●` **Post, 2/4** — `2700-UPDATE-TCATBAL`: read the (acct, type, cat) row;
    `INVALID KEY` → `INITIALIZE`, set key, `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`,
    `WRITE`; else `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `REWRITE`. Any non-`'00'`
    abends [app/cbl/CBTRN02C.cbl:467-542]. **Persisted to
    `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`.**
11. `●` **Post, 3/4** — `2800-UPDATE-ACCOUNT-REC`: `ADD DALYTRAN-AMT TO
    ACCT-CURR-BAL`; route the amount to `ACCT-CURR-CYC-CREDIT` (`>= 0`) or
    `ACCT-CURR-CYC-DEBIT` (`< 0`); `REWRITE`. `INVALID KEY` sets reason 109
    **which nothing reads**; no status check at all
    [app/cbl/CBTRN02C.cbl:545-560]. **Persisted to
    `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`.**
12. `●` **Post, 4/4** — `2900-WRITE-TRANSACTION-FILE`: `WRITE FD-TRANFILE-REC
    FROM TRAN-RECORD` under key `TRAN-ID`; non-`'00'` abends
    [app/cbl/CBTRN02C.cbl:562-579]. **Persisted to
    `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`** — into a cluster that
    `OPEN OUTPUT` emptied at start-up [app/cbl/CBTRN02C.cbl:256].
13. `●` After the last record: close six files; display the two counters; set
    `RETURN-CODE = 4` if any reject occurred
    [app/cbl/CBTRN02C.cbl:221-232].

`●` **Failure window**: steps 10 and 11 persist before step 12. Any abend at
step 12 leaves the two balances moved with no transaction record
[app/cbl/CBTRN02C.cbl:440-442], and there is no syncpoint or back-out anywhere
in the program [app/cbl/CBTRN02C.cbl:193-727] or the job
[app/jcl/POSTTRAN.jcl:1-42].

---

## 3. Mermaid — `CBTRN02C` critical path (algorithm level)

```mermaid
flowchart TD
    A[OPEN: DALYTRAN INPUT, TRANFILE OUTPUT -- empties the KSDS,<br/>XREFFILE INPUT, DALYREJS OUTPUT,<br/>ACCTFILE I-O, TCATBALF I-O] --> B{READ DALYTRAN<br/>status}
    B -->|'10' EOF| Z[CLOSE all six<br/>DISPLAY counts<br/>RC = 4 if rejects > 0]
    B -->|not '00' and not '10'| ABD[CEE3ABD 999]
    B -->|'00'| C[WS-TRANSACTION-COUNT + 1<br/>reason := 0]
    C --> D{READ XREF by<br/>DALYTRAN-CARD-NUM}
    D -->|INVALID KEY| R100[reason := 100<br/>INVALID CARD NUMBER FOUND]
    D -->|found| E{READ ACCOUNT by<br/>XREF-ACCT-ID}
    E -->|INVALID KEY| R101[reason := 101<br/>ACCOUNT RECORD NOT FOUND]
    E -->|found| F["WS-TEMP-BAL =<br/>ACCT-CURR-CYC-CREDIT<br/>- ACCT-CURR-CYC-DEBIT<br/>+ DALYTRAN-AMT"]
    F --> G{ACCT-CREDIT-LIMIT<br/>&gt;= WS-TEMP-BAL ?}
    G -->|no| R102[reason := 102<br/>OVERLIMIT TRANSACTION]
    G -->|yes| H
    R102 --> H{"ACCT-EXPIRAION-DATE<br/>&gt;= DALYTRAN-ORIG-TS(1:10) ?"}
    H -->|no| R103[reason := 103 -- OVERWRITES 102<br/>AFTER ACCT EXPIRATION]
    H -->|yes| I
    R103 --> I{reason = 0 ?}
    R100 --> I
    R101 --> I
    I -->|no| J[WS-REJECT-COUNT + 1<br/>WRITE 430-byte reject<br/>= input record + reason + text]
    I -->|yes| K[build TRAN-RECORD from DALYTRAN-RECORD<br/>TRAN-PROC-TS := CURRENT-DATE reformatted]
    K --> L{READ TCATBAL by<br/>acct + type + cat}
    L -->|'23' not found| M["INITIALIZE, set key<br/>TRAN-CAT-BAL += DALYTRAN-AMT<br/>WRITE"]
    L -->|'00' found| N["TRAN-CAT-BAL += DALYTRAN-AMT<br/>REWRITE"]
    M --> O
    N --> O["ACCT-CURR-BAL += DALYTRAN-AMT<br/>if amt &gt;= 0: CYC-CREDIT += amt<br/>else: CYC-DEBIT += amt<br/>REWRITE -- no status check"]
    O --> P[WRITE TRAN-RECORD to master<br/>key = TRAN-ID]
    P -->|status not '00'| ABD
    P -->|'00'| B
    J --> B
    Z --> END([GOBACK])
```

`●` Every box above is anchored in §2 of `analysis.md`; the abend edges come
from [app/cbl/CBTRN02C.cbl:366], [app/cbl/CBTRN02C.cbl:577] and the status
gates listed in analysis §2.10.

---

## 4. Mermaid — `CBTRN01C` critical path (algorithm level)

```mermaid
flowchart TD
    A[OPEN INPUT: DALYTRAN, CUSTFILE, XREFFILE,<br/>CARDFILE, ACCTFILE, TRANFILE<br/>-- three of them never read] --> B{READ DALYTRAN<br/>status}
    B -->|'10' EOF| EOFF[END-OF-DAILY-TRANS-FILE := 'Y']
    B -->|not '00' and not '10'| ABD[CEE3ABD 999]
    B -->|'00'| C[DISPLAY the whole 350-byte record<br/>including the card number]
    C --> D
    EOFF --> D[MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM<br/>-- OUTSIDE the EOF guard:<br/>runs once more on the stale record]
    D --> E{READ XREF}
    E -->|INVALID KEY| F[WS-XREF-READ-STATUS := 4<br/>DISPLAY 'COULD NOT BE VERIFIED.<br/>SKIPPING TRANSACTION ID-']
    E -->|found| G[DISPLAY card / account / customer ids]
    G --> H{READ ACCOUNT<br/>by XREF-ACCT-ID}
    H -->|INVALID KEY| I[WS-ACCT-READ-STATUS := 4<br/>DISPLAY 'ACCOUNT ... NOT FOUND']
    H -->|found| J[DISPLAY 'SUCCESSFUL READ OF ACCOUNT FILE']
    F --> K{END-OF-DAILY-TRANS-FILE = 'Y' ?}
    I --> K
    J --> K
    K -->|no| B
    K -->|yes| L[CLOSE the six files<br/>GOBACK -- nothing persisted]
```

`●` No node in this diagram persists anything: the program contains no
`WRITE`, `REWRITE` or `DELETE` [app/cbl/CBTRN01C.cbl:154-489].

---

## 5. Calls in and out

- `●` **In**: `CBTRN02C` is invoked only by JCL, `EXEC PGM=CBTRN02C`
  [app/jcl/POSTTRAN.jcl:23]; it has no `LINKAGE SECTION` and no
  `PROCEDURE DIVISION USING` [app/cbl/CBTRN02C.cbl:193], so it takes no
  parameters. `●` Same for `CBTRN01C` [app/cbl/CBTRN01C.cbl:154].
  `◐` Note the contrast with the interest program `CBACT04C`, which the ledger
  records as building transaction ids from a `PARM-DATE`
  [app/cbl/CBACT04C.cbl:476-480] — this unit has no run-date parameter at all
  and derives its only timestamp from the system clock
  [app/cbl/CBTRN02C.cbl:693].
- `●` **Out**: the single external call in either program is
  `CALL 'CEE3ABD' USING ABCODE, TIMING` — the Language Environment abend
  service [app/cbl/CBTRN02C.cbl:711], [app/cbl/CBTRN01C.cbl:473]. No CICS, no
  DB2, no MQ, no `CALL` to another application module.
- `●` **Out, utility**: `POSTTRAN` calls no utility; `COMBTRAN` calls `SORT`
  and `IDCAMS` [app/jcl/COMBTRAN.jcl:22], [app/jcl/COMBTRAN.jcl:41];
  `TRANFILE` calls `SDSF` (to drive `CEMT` in region `CICSAWSA`) and `IDCAMS`
  [app/jcl/TRANFILE.jcl:22], [app/jcl/TRANFILE.jcl:32]; `TRANIDX` and
  `DALYREJS` call `IDCAMS` [app/jcl/TRANIDX.jcl:22],
  [app/jcl/DALYREJS.jcl:21].

---

## 6. Cross-unit flow: where `interest-calculation` joins

- `●` The interest run writes its transactions to the GDG
  `AWS.M2.CARDDEMO.SYSTRAN` as `(+1)` (ledger anchor
  [app/jcl/INTCALC.jcl:41]).
- `●` `COMBTRAN` reads that generation as `SYSTRAN(0)` and merges it with
  `TRANSACT.BKUP(0)` into the transaction master
  [app/jcl/COMBTRAN.jcl:23-26], [app/jcl/COMBTRAN.jcl:43-48].
- `●` Both units therefore write instances of the **same** `TRAN-RECORD`
  layout [app/cpy/CVTRA05Y.cpy:4-18] into the **same** KSDS, by two different
  routes: `CBTRN02C` writes directly [app/cbl/CBTRN02C.cbl:564], the interest
  program writes a sequential GDG that IDCAMS later REPROs in
  [app/jcl/COMBTRAN.jcl:48].
- `◐` Consequence for readers of the master: `TRAN-SOURCE` distinguishes them
  (the ledger records `'System'` for the interest writer
  [app/cbl/CBACT04C.cbl:484]), whereas `CBTRN02C` copies whatever the input
  file carried [app/cbl/CBTRN02C.cbl:428]. `○` What values the daily feed puts
  in `TRAN-SOURCE`, and whether `'System'` is reserved, is not determinable
  here — Q-09.
- `●` `TRAN-DESC` differs between the two writers: `CBTRN02C` fills all 100
  bytes [app/cbl/CBTRN02C.cbl:429] while the interest writer leaves bytes
  25-100 uninitialised (finding of the `interest-calculation` unit).

### 6.1 The second join, on the money path: who resets the cycle buckets

`●` The `SYSTRAN`/`COMBTRAN` join above is about **history**. There is a
second, undocumented join about **authorisation**, and it runs the other way:

- `●` This unit only ever *grows* `ACCT-CURR-CYC-CREDIT` and
  `ACCT-CURR-CYC-DEBIT` — the two `ADD`s of `2800-UPDATE-ACCOUNT-REC`
  [app/cbl/CBTRN02C.cbl:548-552] are the only writes, and there is no `MOVE 0`,
  `SUBTRACT` or `INITIALIZE` against either field in `CBTRN02C`
  [app/cbl/CBTRN02C.cbl:193-727] or `CBTRN01C` [app/cbl/CBTRN01C.cbl:154-489].
- `●` **Evidence from the sibling unit `interest-calculation`** (read directly
  in that unit's source, cited so the coupling is verifiable and not an
  assumption): `CBACT04C`'s `1050-UPDATE-ACCOUNT` zeroes both buckets —
  `MOVE 0 TO ACCT-CURR-CYC-CREDIT` / `MOVE 0 TO ACCT-CURR-CYC-DEBIT` —
  immediately before rewriting the same `ACCOUNT-RECORD`
  **[app/cbl/CBACT04C.cbl:353-354]**, [app/cbl/CBACT04C.cbl:350-356].
- `●` This unit *reads* both buckets, and only those two, as the credit-limit
  rule [app/cbl/CBTRN02C.cbl:403-405], [app/cbl/CBTRN02C.cbl:407].
- `◐` So the cycle boundary that gives "current cycle" its meaning is defined
  by the interest run, not by this one, and `POSTTRAN` carries no dependency
  on it: no `COND=`, no predecessor step, no run-date parameter
  [app/jcl/POSTTRAN.jcl:1-42], [app/cbl/CBTRN02C.cbl:193].
  `▲ anomaly-candidate: if the interest run is skipped or fails, this unit's
  authorisation check degrades monotonically — the buckets accumulate across
  cycles [app/cbl/CBTRN02C.cbl:549], [app/cbl/CBTRN02C.cbl:551] until every
  account on the file fails reason 102 permanently
  [app/cbl/CBTRN02C.cbl:407-413]. Q-22.`

`◐` Read together with §1, the implied ordering is stronger than the dataset
dependencies alone suggest: the interest run is not merely a *producer* for
`COMBTRAN` [app/jcl/COMBTRAN.jcl:25-26], it is the *reset* for the next
posting run's credit check [app/cbl/CBACT04C.cbl:353-354].

---

## 7. What survives an abend (restart semantics)

| Artefact | Disposition | State after an abend mid-batch |
|---|---|---|
| `ACCTDATA.VSAM.KSDS` | `DISP=SHR` [app/jcl/POSTTRAN.jcl:39-40] | `◐` keeps every balance update already applied; no back-out |
| `TCATBALF.VSAM.KSDS` | `DISP=SHR` [app/jcl/POSTTRAN.jcl:41-42] | `◐` same |
| `TRANSACT.VSAM.KSDS` | `DISP=SHR`, opened `OUTPUT` [app/jcl/POSTTRAN.jcl:28-29], [app/cbl/CBTRN02C.cbl:256] | `◐` emptied at start, holds only the records written before the failure. **Both halves rest on the `OPEN OUTPUT` = load-open premise, which is external knowledge, not proved by any anchor — see analysis §2.1** |
| `DALYREJS(+1)` | `DISP=(NEW,CATLG,DELETE)` [app/jcl/POSTTRAN.jcl:34] | `●` **deleted** — every reject of the run is lost |
| `DALYTRAN.PS` | `DISP=SHR` [app/jcl/POSTTRAN.jcl:30-31] | `●` unchanged, read-only, no position marker |
| `TRANSACT.COMBINED(+1)` | `DISP=(NEW,CATLG,DELETE)` [app/jcl/COMBTRAN.jcl:33] | `●` deleted if `COMBTRAN` **abends** — but `◐` **not** if `STEP05R`'s SORT merely fails with a high return code, in which case the normal disposition `CATLG` applies and the partial file is kept and consumed by `STEP10` [app/jcl/COMBTRAN.jcl:33-37], [app/jcl/COMBTRAN.jcl:41-48] |
| CICS files `TRANSACT` / `CXACAIX` in region `CICSAWSA` | closed by `CLCIFIL`, reopened by `OPCIFIL`, **no `COND=EVEN` on the reopen** [app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:116-122] | `◐` an abend in `STEP05`-`STEP30` flushes `OPCIFIL` [app/jcl/TRANFILE.jcl:32-112], so the online region is left **without** its transaction master and alternate index until an operator reopens them by hand |

`●` No `CHKPT` DD, no `RESTART=` parameter and no `SYNCPOINT` verb exists in
this unit [app/jcl/POSTTRAN.jcl:1-42], [app/cbl/CBTRN02C.cbl:193-727].
`◐` A re-run after an abend therefore re-applies every already-posted
transaction to the two balance files (see analysis §2.9) — Q-07.

`●` **Nor is there any conditional step execution to contain a failure**: no
`COND=` parameter appears in any of the five jobs [app/jcl/COMBTRAN.jcl:1-52],
[app/jcl/POSTTRAN.jcl:1-42], [app/jcl/DALYREJS.jcl:1-32],
[app/jcl/TRANFILE.jcl:1-125], [app/jcl/TRANIDX.jcl:1-58]. Two consequences
show up above and are worth stating as flow facts:

- `◐` In `COMBTRAN`, `STEP10` REPROs into the **live** master
  [app/jcl/COMBTRAN.jcl:41-48] whether or not `STEP05R`'s SORT produced a
  complete `SORTOUT` [app/jcl/COMBTRAN.jcl:22], [app/jcl/COMBTRAN.jcl:33-37].
  The unconditioned reload is a distinct defect from the missing `REPLACE`
  and the ordering dependency recorded in analysis §3.2.
- `◐` In `TRANFILE`, the cleanup step `OPCIFIL` is the one step guaranteed
  *not* to run when the job fails [app/jcl/TRANFILE.jcl:116-122] — the
  standard `COND=EVEN` idiom for a cleanup step is absent.
