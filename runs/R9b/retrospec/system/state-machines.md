# System — state machines (Lens 2)

Interpretation artifact built from the three excavated Protocol A units —
`interest-calculation`, `transaction-posting`, `authentication-and-session` — out of the
15 domain units in the frozen decomposition (`retrospec/ledger/units.json`). **3 of 15
units excavated**: every diagram below covers only what the excavated evidence shows.
Record declarations owned by non-excavated units are used only as referenced
(`ACCOUNT-RECORD`/CVACT01Y and `CARD-XREF-RECORD`/CVACT03Y — owning unit
account-management, declarations ○ outside every excavated packet, per
`retrospec/ledger/canonical.md`).

Criterion applied: a diagram per **persisted entity with state transitions driven by the
excavated programs** (runtime creation, rewrite, or disposition observed). Entities that
the excavated evidence shows persisted but never mutated are listed at the end.
Confidence glyphs per `.specify/extensions/retrospec/references/confidence.md`:
`●` CONFIRMED, `◐` INFERRED, `○` GAP/unobserved. Anchors are relative to the repo root.

---

## 1. Account master record — `ACCOUNT-RECORD` in `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`

Fields mutated in the excavated evidence: `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`,
`ACCT-CURR-CYC-DEBIT` (declaration outside all three packets ○, owning unit
account-management not excavated). Two excavated programs REWRITE it: the daily posting
run `CBTRN02C` (POSTTRAN) and the interest run `CBACT04C` (INTCALC, `ACCOUNT-FILE`
opened I-O ● [app/cbl/CBACT04C.cbl:291] ● [app/cbl/CBTRN02C.cbl:311]).

```mermaid
stateDiagram-v2
    direction LR
    OnMaster : row present in ACCTDATA.VSAM.KSDS
    PostingsApplied : ACCT-CURR-BAL and cycle counters carry posted daily transactions
    InterestApplied : ACCT-CURR-BAL carries posted interest<br/>ACCT-CURR-CYC-CREDIT = 0 and ACCT-CURR-CYC-DEBIT = 0

    OnMaster --> PostingsApplied : CBTRN02C 2800-UPDATE-ACCOUNT-REC posts a validated daily transaction (ADD amount to ACCT-CURR-BAL + credit/debit cycle counter, REWRITE) ● [app/cbl/CBTRN02C.cbl:545-554]
    PostingsApplied --> PostingsApplied : CBTRN02C 2800-UPDATE-ACCOUNT-REC — next posted transaction, ADD + REWRITE ● [app/cbl/CBTRN02C.cbl:545-554]
    PostingsApplied --> InterestApplied : CBACT04C 1050-UPDATE-ACCOUNT at the TCATBALF account break (ADD WS-TOTAL-INT to ACCT-CURR-BAL, MOVE 0 to both cycle counters, REWRITE) ● [app/cbl/CBACT04C.cbl:195-197, 352-356]
    InterestApplied --> PostingsApplied : CBTRN02C 2800-UPDATE-ACCOUNT-REC — postings of the next cycle accumulate again ● [app/cbl/CBTRN02C.cbl:545-554]
```

- No `[*]` initial state: row creation/provisioning of ACCTDATA is **not** in any
  excavated packet ○ (owning unit account-management not excavated). Likewise unobserved
  ○: account closure/archive, and any online/CICS-side mutation of account rows.
- Unconditional interest rewrite: an account whose rows are all zero-rate (e.g. group
  ZEROAPR) is still rewritten at the break — `ADD 0` — and its cycle counters are still
  zeroed ● [app/cbl/CBACT04C.cbl:195-197, 352-356].
- Transition **never taken**: the final TCATBALF account of an interest run never reaches
  `InterestApplied` — the post-loop `1050-UPDATE-ACCOUNT` branch is dead code under
  test-before `PERFORM UNTIL` ◐ [app/cbl/CBACT04C.cbl:188-222].
- Failed REWRITE swallowed: `CBTRN02C` sets reason 109 on `INVALID KEY`, which no code
  reads; posting continues, the row is unchanged ● [app/cbl/CBTRN02C.cbl:554-559].
- No atomicity: an abend mid-run leaves already-rewritten rows rewritten, with no
  rollback ◐ [app/cbl/CBACT04C.cbl:356, 500, 628-632] ◐ [app/cbl/CBTRN02C.cbl:440-442, 707-711].
- Reads (no state change): validation read in `CBTRN02C` 1500-B ● [app/cbl/CBTRN02C.cbl:393-399]
  (missing row → reject reason 101 ● [app/cbl/CBTRN02C.cbl:393-399]); interest-run read
  at the account break, missing row → abend ● [app/cbl/CBACT04C.cbl:200-203, 372-391];
  display-only lookup in `CBTRN01C` 3000-READ-ACCOUNT ● [app/cbl/CBTRN01C.cbl:241-250].

## 2. Transaction master record — `TRAN-RECORD` in `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`

Layout `TRAN-RECORD` (CVTRA05Y, RECLN 350) ● [app/cpy/CVTRA05Y.cpy:2-4], owned by the
transaction-posting unit ● (`retrospec/ledger/canonical.md`). Prime key 16 bytes at
displacement 0 = `TRAN-ID` ● [app/jcl/TRANFILE.jcl:53] ◐ [app/cpy/CVTRA05Y.cpy:5]; the
alternate index sits on `TRAN-PROC-TS` ● [app/jcl/TRANFILE.jcl:77-91]. The excavated
evidence shows a destructive-rebuild cycle at dataset level, with records WRITE-once:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> ClusterProvisioned : TRANFILE.jcl IDCAMS DELETE cluster (non-fatal if absent) then DEFINE CLUSTER KEYS(16 0) RECORDSIZE(350 350) SHAREOPTIONS(2 3) ERASE ● [app/jcl/TRANFILE.jcl:32-41, 46-62]
    ClusterProvisioned : master cluster defined<br/>AIX on TRAN-PROC-TS + path + BLDINDEX ● [app/jcl/TRANFILE.jcl:79-111]
    Seeded : master loaded from AWS.M2.CARDDEMO.DALYTRAN.PS.INIT by REPRO ● [app/jcl/TRANFILE.jcl:67-75]
    WipedForPostingRun : CBTRN02C opens the existing master OUTPUT — all records removed ◐ z/OS VSAM OUTPUT semantics ● [app/cbl/CBTRN02C.cbl:256] ● [app/jcl/POSTTRAN.jcl:28-29]
    CurrentRunPosted : one TRAN-RECORD per validated daily transaction<br/>TRAN-ID = input id verbatim ● [app/cbl/CBTRN02C.cbl:425]<br/>TRAN-PROC-TS = run time ● [app/cbl/CBTRN02C.cbl:437-438]
    HistoryMerged : COMBTRAN SORT of TRANSACT.BKUP(0) + SYSTRAN(0) by TRAN-ID to COMBINED(+1), REPRO into master ● [app/jcl/COMBTRAN.jcl:22-48]

    ClusterProvisioned --> Seeded : TRANFILE.jcl STEP15 IDCAMS REPRO from DALYTRAN.PS.INIT ● [app/jcl/TRANFILE.jcl:67-75]
    Seeded --> WipedForPostingRun : POSTTRAN STEP15 EXEC PGM=CBTRN02C, OPEN OUTPUT on the DISP=SHR master ● [app/jcl/POSTTRAN.jcl:23] ● [app/cbl/CBTRN02C.cbl:256]
    WipedForPostingRun --> CurrentRunPosted : CBTRN02C 2900-WRITE-TRANSACTION-FILE per validated record ● [app/cbl/CBTRN02C.cbl:562-578]
    CurrentRunPosted --> HistoryMerged : COMBTRAN.jcl PGM=SORT merge + STEP10 IDCAMS REPRO ● [app/jcl/COMBTRAN.jcl:22-48]
    HistoryMerged --> WipedForPostingRun : next posting run, same OPEN OUTPUT wipe ● [app/cbl/CBTRN02C.cbl:256]
```

- Per-record lifecycle within `CurrentRunPosted`: created once by `WRITE
  FD-TRANFILE-REC FROM TRAN-RECORD` ● [app/cbl/CBTRN02C.cbl:562-578]; **no REWRITE or
  DELETE on the master by any excavated program** (both programs read fully) ● — a
  per-record update transition is unobserved ○.
- Duplicate `TRAN-ID` (input id verbatim is the prime key) → write error → the whole run
  abends mid-file ● [app/cbl/CBTRN02C.cbl:425, 562-578].
- Write ordering: the transaction record is written LAST, after the category balance and
  account rewrites — an abend at the write leaves both balances updated without a master
  record ◐ [app/cbl/CBTRN02C.cbl:440-442, 707-711].
- CICS co-user: `TRANFILE.jcl` closes/reopens CICS files `TRANSACT`/`CXACAIX` in region
  CICSAWSA ● [app/jcl/TRANFILE.jcl:26-27, 120-121] — any CICS-side record states are
  unobserved ○. The producer of `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` is outside the
  excavated units ○ [app/jcl/COMBTRAN.jcl:23-24].
- Dead read: `CBTRN01C` opens `TRANSACT-FILE` INPUT and never reads it ● [app/cbl/CBTRN01C.cbl:345].
- AIX rebuild without cluster delete: TRANIDX.jcl ● [app/jcl/TRANIDX.jcl:22-54] (index
  maintenance, no record-state change).

## 3. Transaction-category balance record — `TRAN-CAT-BAL-RECORD` in `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`

Layout `TRAN-CAT-BAL-RECORD` (CVTRA01Y, RECLN 50; key `TRANCAT-ACCT-ID`/`TRANCAT-TYPE-CD`/`TRANCAT-CD`,
balance `TRAN-CAT-BAL PIC S9(09)V99`) ● [app/cpy/CVTRA01Y.cpy:2-10], owned by the
interest-calculation unit. **Correction to the candidate list**: the interest run does
NOT recompute or rewrite this record — `CBACT04C` opens the file INPUT only
● [app/cbl/CBACT04C.cbl:236] and never writes it (whole program read). Every mutation
observed belongs to the posting program `CBTRN02C` (TCATBALF opened I-O
● [app/cbl/CBTRN02C.cbl:329]):

```mermaid
stateDiagram-v2
    direction LR
    [*] --> RowAbsent : a (account, type, category) key first seen by CBTRN02C — READ INVALID KEY (status 23) tolerated ● [app/cbl/CBTRN02C.cbl:474-493]
    [*] --> RowLive : row pre-seeded by TCATBALF provisioning — dataset DEFINE/load not in any excavated packet ○
    RowAbsent : key not found in TCATBALF.VSAM.KSDS<br/>any read status other than 00/23 abends ● [app/cbl/CBTRN02C.cbl:481-493]
    RowLive : TRAN-CAT-BAL carries the running sum of posted amounts for one (account, type, category) tuple
    RowAbsent --> RowLive : CBTRN02C 2700-A create — INITIALIZE, re-MOVE key, ADD DALYTRAN-AMT (new row starts at the transaction amount), WRITE ● [app/cbl/CBTRN02C.cbl:503-524]
    RowLive --> RowLive : CBTRN02C 2700-B update — ADD DALYTRAN-AMT TO TRAN-CAT-BAL, REWRITE ● [app/cbl/CBTRN02C.cbl:526-542]
    RowLive --> RowLive : CBACT04C reads the row sequentially and accrues interest on TRAN-CAT-BAL — no mutation, file opened INPUT ● [app/cbl/CBACT04C.cbl:236, 326, 464-467]
```

- ADDs without `ON SIZE ERROR`: overflow past `PIC S9(09)V99` leaves the balance
  undefined and the run continues ● [app/cbl/CBTRN02C.cbl:508, 527].
- **No reset/adjustment transition observed** ○: `CBTRN02C` only ADDs signed amounts and
  `CBACT04C` only reads; the interest run zeroes the account's cycle counters
  ● [app/cbl/CBACT04C.cbl:352-356] but never zeroes `TRAN-CAT-BAL`. Whether any
  non-excavated unit resets or adjusts these rows cannot be determined from the
  excavated evidence ○.
- Interest consumption: rows arrive in ascending prime-key order so all rows of one
  account are contiguous, one break per account ◐ [app/cbl/CBACT04C.cbl:28-32, 194].

## 4. System transaction record — `TRAN-RECORD` written to `AWS.M2.CARDDEMO.SYSTRAN(+1)`

Same `TRAN-RECORD` layout (CVTRA05Y, LRECL 350) ● [app/cpy/CVTRA05Y.cpy:2-17], generated
by the interest run into a new generation of the SYSTRAN generation-data group. One
record per rate-bearing category row; zero-rate rows (e.g. group ZEROAPR) generate none
● [app/cbl/CBACT04C.cbl:214-217].

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Generated : CBACT04C 1300-B-WRITE-TX — WRITE FD-TRANFILE-REC FROM TRAN-RECORD into the new SYSTRAN(+1) generation allocated by INTCALC.jcl (DISP=(NEW,CATLG,DELETE), LRECL=350) ● [app/cbl/CBACT04C.cbl:500-514] ● [app/jcl/INTCALC.jcl:37-41]
    Generated : interest transaction staged in SYSTRAN<br/>TRAN-ID = PARM-DATE + run-local 6-digit suffix ● [app/cbl/CBACT04C.cbl:474-480]<br/>type 01 / cat 05 / source System, amount = WS-MONTHLY-INT ● [app/cbl/CBACT04C.cbl:482-490]<br/>card from xref, both timestamps = run time ● [app/cbl/CBACT04C.cbl:495-498]
    MergedIntoMaster : record present in AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS after the merge

    Generated --> MergedIntoMaster : COMBTRAN.jcl PGM=SORT of TRANSACT.BKUP(0) + SYSTRAN(0) by TRAN-ID to COMBINED(+1), then STEP10 IDCAMS REPRO into the master ● [app/jcl/COMBTRAN.jcl:22-48]
```

- Cross-generation linkage: INTCALC creates `SYSTRAN(+1)` ● [app/jcl/INTCALC.jcl:37-41]
  and COMBTRAN reads `SYSTRAN(0)` ● [app/jcl/COMBTRAN.jcl:25-26]; that one becomes the
  other between runs is a cross-unit inference ◐.
- `TRAN-ID` uniqueness rests on the PARM string plus a run-local counter that resets each
  run — colliding ids across same-PARM runs, counter saturation at 999999 ◐
  [app/cbl/CBACT04C.cbl:474-480, 173] ● [app/jcl/INTCALC.jcl:22].
- No `[*]` final state: SYSTRAN GDG definition and generation retention are not in any
  excavated packet ○; onward life of the merged record is the master's cycle (diagram 2).

## 5. Daily reject record — `REJECT-RECORD` in `AWS.M2.CARDDEMO.DALYREJS(+1)`

`REJECT-RECORD` = 350-byte original daily record + 80-byte validation trailer
(4-byte reason + 76-byte description) ● [app/cbl/CBTRN02C.cbl:176-182], written by
`CBTRN02C` when validation leaves a non-zero reason (100 invalid card, 101 account not
found, 102 overlimit, 103 after expiration ● [app/cbl/CBTRN02C.cbl:380-420]):

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Written : CBTRN02C 2500-WRITE-REJECT-REC — WRITE FD-REJS-RECORD FROM REJECT-RECORD into the new AWS.M2.CARDDEMO.DALYREJS(+1) generation allocated by POSTTRAN.jcl (LRECL=430 = 350+80) ● [app/cbl/CBTRN02C.cbl:211-216, 446-465] ● [app/jcl/POSTTRAN.jcl:34-38]
    Written : reject record retained in its DALYREJS generation<br/>reject write error abends the run ● [app/cbl/CBTRN02C.cbl:446-465]
    Scratched : generation removed from the GDG

    Written --> Scratched : GDG DEFINE LIMIT(5) SCRATCH — the oldest generation is scratched when a 6th is created ◐ [app/jcl/DALYREJS.jcl:21-28]
```

- Rejects leave the POSTTRAN job at RC 4, not an abend ● [app/cbl/CBTRN02C.cbl:229-231].
- Overlapping reasons: 102 is overwritten by 103 when a transaction is both overlimit and
  expired — the trailer keeps only the last failure ◐ [app/cbl/CBTRN02C.cbl:407-420].
- No reader of the rejects file exists in any excavated unit ○; the displayed
  "TRANSACTIONS PROCESSED" counter includes rejects ◐ [app/cbl/CBTRN02C.cbl:206, 227-228].

---

## Persisted, no observed mutation (in the excavated evidence)

- `SEC-USER-DATA` — user-security record, `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`. Persisted
  by provisioning only: `DUSRSECJ` IEBGENER writes the PS from 10 in-stream seed users
  ● [app/jcl/DUSRSECJ.jcl:28-52], REPRO loads the KSDS ● [app/jcl/DUSRSECJ.jcl:76-88].
  `COSGN00C` reads it by key ● [app/cbl/COSGN00C.cbl:211-219]
  with no WRITE/UPDATE anywhere in the program ● [app/cbl/COSGN00C.cbl:39]. Credential
  changes, lockouts, or any post-provisioning mutation: unobserved ○.
- `DIS-GROUP-RECORD` — disclosure-group record, `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`.
  Persisted by `DISCGRP.jcl` (DELETE + DEFINE + REPRO of the 51-row seed)
  ● [app/jcl/DISCGRP.jcl:22-28, 33-49, 54-62] ● [app/data/ASCII/discgrp.txt:1-51].
  `CBACT04C` opens it INPUT ● [app/cbl/CBACT04C.cbl:272] and reads rates with the
  DEFAULT fallback ● [app/cbl/CBACT04C.cbl:415-459]. Rate maintenance: unobserved ○.
- `CARD-XREF-RECORD` — card/account cross-reference, `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`.
  Read-only in all three excavated units: `CBACT04C` INPUT with alternate-key read
  ● [app/cbl/CBACT04C.cbl:254, 394-398], `CBTRN01C` INPUT ● [app/cbl/CBTRN01C.cbl:291],
  `CBTRN02C` INPUT ● [app/cbl/CBTRN02C.cbl:275]. Provisioning and any mutation belong to
  the non-excavated account-management unit ○.
- `DALYTRAN-RECORD` — daily transaction input, `AWS.M2.CARDDEMO.DALYTRAN.PS`, read
  sequentially by both posting programs ● [app/cbl/CBTRN01C.cbl:202-225]
  ● [app/cbl/CBTRN02C.cbl:345-369]; its producer is outside the excavated units ○
  [app/jcl/POSTTRAN.jcl:30-31].
- `CARDDEMO-COMMAREA` — populated at sign-on ● [app/cbl/COSGN00C.cbl:224-228] and
  stored via `RETURN ... COMMAREA` ● [app/cbl/COSGN00C.cbl:98-102], but it is
  CICS-transient storage, not a persisted entity — no persistence state machine. Its
  incoming content is never read back (`DFHCOMMAREA` unreferenced)
  ◐ [app/cbl/COSGN00C.cbl:64-67, 80].
