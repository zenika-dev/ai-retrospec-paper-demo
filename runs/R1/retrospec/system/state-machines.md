# CardDemo — state machines of the persisted entities

> ## ▲ COVERAGE — READ THIS FIRST
>
> **Derived from 3 of the 15 analysis units. Partial by construction.**
>
> | | Units |
> |---|---|
> | **Excavated** (`●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> Every diagram below shows **only the transitions the three excavated units
> perform**. An entity whose lifecycle looks closed here may well be mutated by
> one of the twelve remaining units — `account-management`, `card-management`
> and `user-administration` in particular. A transition that is absent from a
> diagram is **not yet analysed**, never "does not exist", unless the diagram
> says so with an anchor and a glyph.
> **Regenerate when excavation completes.**

`●` CONFIRMED · `◐` INFERRED · `○` GAP. Entity names are verbatim from
`retrospec/ledger/canonical.md`. Rule ids are the `BR-NNN` of
`retrospec/system/rules.md`; the local fragment ids are in its section 4.

**Unobserved transitions are drawn, not omitted.** Where a state transition that
the data model implies is performed by **no statement anywhere in `app/`**, it is
drawn with a dashed intent and glyphed `○`, because its absence is itself a
finding. There is one such transition: the reset of `TRAN-CAT-BAL` (§2).

**Transition inventory:** 6 from `interest-calculation`, 34 from
`transaction-posting`, 1 from `authentication-and-session` — **41 observed**,
plus **1 unobserved (`○`)** recorded and not counted, exactly as the three
fragments record them.

---

## 1. `ACCOUNT-RECORD` — the account master

Both batch units mutate this record; neither drives a *lifecycle* state on it
(`ACCT-ACTIVE-STATUS` is never read or written by either — BR-083, BR-056). What
transitions are its **money fields** and the act of persisting them.

```mermaid
stateDiagram-v2
    state "Account row persisted - balance b, cycle credit c, cycle debit d" as Steady
    state "Balance moved in memory - b plus DALYTRAN-AMT" as BalMoved
    state "Cycle credit accumulated - c plus amount, amount zero or positive" as CycC
    state "Cycle debit accumulated - d plus amount, amount negative so d grows negative" as CycD
    state "Persist attempt by CBTRN02C REWRITE - no status check" as PostPersist
    state "Persist silently failed - reason 0109 set, nothing reads it, posting continues" as SilentFail
    state "Interest added and persisted by CBACT04C REWRITE" as IntPosted
    state "Cycle buckets both zeroed - same CBACT04C REWRITE - CROSS-UNIT" as CycZero
    state "Last account of the interest run - never posted, never reset" as LastAcct

    [*] --> Steady
    Steady --> BalMoved : CBTRN02C 2800 ADD DALYTRAN-AMT TO ACCT-CURR-BAL
    BalMoved --> CycC : amount zero or positive
    BalMoved --> CycD : amount negative
    CycC --> PostPersist : REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD
    CycD --> PostPersist : REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD
    PostPersist --> Steady : status 00
    PostPersist --> SilentFail : INVALID KEY - MOVE 109 TO WS-VALIDATION-FAIL-REASON
    SilentFail --> Steady : next record resets the reason to 0
    Steady --> IntPosted : CBACT04C 1050 ADD WS-TOTAL-INT TO ACCT-CURR-BAL at the account break
    IntPosted --> CycZero : CBACT04C MOVE 0 to both cycle buckets
    CycZero --> Steady : REWRITE status 00, anything else abends 999
    Steady --> LastAcct : the ELSE branch of the control break is unreachable
    note right of CycZero : CROSS-UNIT - the only reset either bucket has - BR-001
    note right of LastAcct : one account per interest run is left inconsistent - BR-055
```

| # | From | To | Trigger — program + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| A1 | Balance *b* | Balance *b + amount* | `CBTRN02C` `2800-UPDATE-ACCOUNT-REC`: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL` | [app/cbl/CBTRN02C.cbl:547] | `●` |
| A2 | Cycle-credit *c* | *c + amount* (amount `>= 0`) | `CBTRN02C`: `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT` | [app/cbl/CBTRN02C.cbl:548-549] | `●` |
| A3 | Cycle-debit *d* | *d + amount* (amount `< 0`, so *d* grows negative) | `CBTRN02C`: `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT` | [app/cbl/CBTRN02C.cbl:550-551] | `●` |
| A4 | (in memory) | Persisted | `CBTRN02C`: `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` — **no status check** | [app/cbl/CBTRN02C.cbl:554] | `●` |
| A5 | Persist attempt | Silently failed | `CBTRN02C`: `INVALID KEY` → `MOVE 109 TO WS-VALIDATION-FAIL-REASON`, which nothing reads; posting continues | [app/cbl/CBTRN02C.cbl:555-559], [app/cbl/CBTRN02C.cbl:211-216] | `●` |
| A6 | interest not posted for this run | interest posted | `CBACT04C` `1050-UPDATE-ACCOUNT`, on an account boundary (`TRANCAT-ACCT-ID` differs from the previous record): `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` then `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` | [app/cbl/CBACT04C.cbl:194-196], [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:356] | `●` |
| A7 | cycle buckets accumulated | cycle buckets **0 / 0** | **CROSS-UNIT.** `CBACT04C` `1050-UPDATE-ACCOUNT`, in the same rewrite: `MOVE 0 TO ACCT-CURR-CYC-CREDIT` / `MOVE 0 TO ACCT-CURR-CYC-DEBIT` — the **only** reset that exists in either unit | [app/cbl/CBACT04C.cbl:353-354], [app/cbl/CBACT04C.cbl:350-356] | `●` |

`●` **A7 is the billing-cycle boundary of the whole estate** (BR-001, dual). The
`accumulated` side of it is produced entirely by the other unit (A2, A3)
[app/cbl/CBTRN02C.cbl:548-552], and the two `MOVE 0`s are its only reset
[app/cbl/CBACT04C.cbl:353-354]. Deleting them makes the poster's `0102` decline
permanent for every account [app/cbl/CBTRN02C.cbl:403-413].

`●` A6 and A7 **never fire for the last account of a run** — the guarding
`IF END-OF-FILE = 'N'` is always true, so the `ELSE PERFORM 1050-UPDATE-ACCOUNT`
branch is unreachable (BR-055) [app/cbl/CBACT04C.cbl:188-221],
[app/cbl/CBACT04C.cbl:350-356]. A7 also fires only for accounts that appear in
the balance file (BR-001).

`●` No lifecycle state is driven here: `ACCT-ACTIVE-STATUS` exists on the record
and appears in no statement of either program
[app/cpy/CVACT01Y.cpy:6], [app/cbl/CBTRN02C.cbl:193-727],
[app/cbl/CBACT04C.cbl:350-370]. `○` Whether `account-management` (unexcavated)
drives one is not determined here.

---

## 2. `TRAN-CAT-BAL-RECORD` — the category balance, and its missing reset

```mermaid
stateDiagram-v2
    state "Absent - no row for this account, type and category" as Absent
    state "Created - balance equals the transaction amount" as Created
    state "Accumulated - balance plus DALYTRAN-AMT" as Accum
    state "Run abended - rows already written keep their new values" as Abend
    state "Reset to zero - NOT OBSERVED anywhere in app" as Reset
    state "Whole file reloaded from a flat file by TCATBALF - a setup loader" as Reload

    [*] --> Absent
    Absent --> Created : CBTRN02C 2700 READ INVALID KEY then INITIALIZE, set key, ADD DALYTRAN-AMT, WRITE
    Created --> Accum : CBTRN02C 2700-B ADD DALYTRAN-AMT TO TRAN-CAT-BAL then REWRITE
    Accum --> Accum : every later posting to the same key - lifetime cumulative total
    Created --> Abend : write status not 00
    Accum --> Abend : read status not 00 and not 23, or rewrite status not 00
    Accum --> Reset : GAP - no statement in app performs this
    Absent --> Reload : TCATBALF delete, define, REPRO
    Reload --> Absent : the cluster is replaced wholesale
    note right of Reset : ○ UNOBSERVED - no MOVE 0, no SUBTRACT, no INITIALIZE outside the create path - BR-002
    note right of Accum : the interest run only READs this value and multiplies it - CBACT04C opens the file INPUT
```

| # | From | To | Trigger — program + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| B1 | (absent) | Created, balance = amount | `CBTRN02C` `2700-UPDATE-TCATBAL`: `READ TCATBAL-FILE` `INVALID KEY` → `MOVE 'Y' TO WS-CREATE-TRANCAT-REC`; then `INITIALIZE`, set key, `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `WRITE` | [app/cbl/CBTRN02C.cbl:474-479], [app/cbl/CBTRN02C.cbl:503-510] | `●` |
| B2 | Exists | Balance accumulated | `CBTRN02C` `2700-B-UPDATE-TCATBAL-REC`: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` then `REWRITE` | [app/cbl/CBTRN02C.cbl:526-528] | `●` |
| B3 | any | (run abends) | `CBTRN02C`: read status not `'00'`/`'23'`, or write/rewrite status not `'00'` → abend; prior rows keep their new values | [app/cbl/CBTRN02C.cbl:481-493], [app/cbl/CBTRN02C.cbl:512-524], [app/cbl/CBTRN02C.cbl:530-542] | `●` |
| **B4** | Balance *b* | **Reset / zeroed — NOT OBSERVED** | **no such transition exists.** `TRAN-CAT-BAL` is only ever `ADD`ed to; the interest run reads it `INPUT` and multiplies it; no `MOVE 0`, `SUBTRACT` or `INITIALIZE` outside the create path exists anywhere in `app/`. Whether a reset is *supposed* to exist — a statement cycle, a write-off, a repayment allocation — is not determinable from these files (BR-002) | [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527], [app/cbl/CBACT04C.cbl:236], [app/cpy/CVTRA01Y.cpy:9] | `○` |

`○` **B4 is recorded rather than omitted**: silence about the missing reset is
what let this entity's lifecycle look closed from inside one unit. The accrual
base is therefore a per-(account, type, category) **lifetime** total (BR-002).
`●` Contrast §1 A7, where the corresponding reset *does* exist and lives in the
other unit.

`●` The only whole-file replacement is `TCATBALF`'s delete/define/REPRO reload
from a flat file — a **setup loader outside both units' jobs**, not a cycle reset
[app/jcl/TCATBALF.jcl:22-27], [app/jcl/TCATBALF.jcl:54-61].

`●` The interest unit mutates nothing here: `CBACT04C` opens the
category-balance file `INPUT` [app/cbl/CBACT04C.cbl:236].

---

## 3. `TRAN-RECORD` — the transaction master cluster `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`

```mermaid
stateDiagram-v2
    state "Loaded - the live master holds history" as Loaded
    state "Emptied by the load open at start-up" as Emptied
    state "Posted row present, key TRAN-ID" as Posted
    state "Run abends - balances already moved" as Abend
    state "Reloaded with merged history by COMBTRAN" as Merged
    state "Deleted, redefined and reseeded by TRANFILE" as Rebuilt

    [*] --> Loaded
    Loaded --> Emptied : CBTRN02C OPEN OUTPUT TRANSACT-FILE at start-up
    Emptied --> Posted : CBTRN02C 2900 WRITE FD-TRANFILE-REC FROM TRAN-RECORD
    Posted --> Posted : one row per validated daily transaction
    Posted --> Abend : write status not 00 - display, dump, abend 999
    Emptied --> Merged : COMBTRAN SORT of TRANSACT.BKUP 0 and SYSTRAN 0 then REPRO
    Posted --> Merged : COMBTRAN REPRO with no REPLACE - fails on the first duplicate key
    Merged --> Loaded : reload complete
    Loaded --> Rebuilt : TRANFILE DELETE, DEFINE CLUSTER, REPRO of DALYTRAN.PS.INIT, DEFINE AIX and PATH, BLDINDEX
    Rebuilt --> Loaded : seeded from a file in the DAILY TRANSACTION format
    note right of Emptied : ◐ load-open premise - the anchors prove the verb and the allocation, not the access-method behaviour - BR-104
    note right of Rebuilt : the seed has never been validated and never moved a balance - BR-118
```

| # | From | To | Trigger — program/job + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| C1 | Loaded | Emptied | `CBTRN02C`: `OPEN OUTPUT TRANSACT-FILE` at start-up, DD pointed at the live master `DISP=SHR` | `●` verb [app/cbl/CBTRN02C.cbl:256]; `◐` effect [app/jcl/POSTTRAN.jcl:28-29] | `◐` |
| C2 | (not present) | Posted, key `TRAN-ID` | `CBTRN02C` `2900-WRITE-TRANSACTION-FILE`: `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` | [app/cbl/CBTRN02C.cbl:564] | `●` |
| C3 | write attempt | (run abends) | `CBTRN02C`: status not `'00'` → display, dump, abend — balances already moved | [app/cbl/CBTRN02C.cbl:566-578] | `●` |
| C4 | Emptied / partial | Reloaded with merged history | `COMBTRAN`: SORT of `TRANSACT.BKUP(0)` + `SYSTRAN(0)` on `TRAN-ID`, then `REPRO` into the master (no `REPLACE`, no `COND=`) | [app/jcl/COMBTRAN.jcl:22-37], [app/jcl/COMBTRAN.jcl:41-48] | `●` |
| C5 | any | Deleted, redefined, reseeded | `TRANFILE`: `DELETE` + `DEFINE CLUSTER` + `REPRO` of `DALYTRAN.PS.INIT` + `DEFINE AIX`/`PATH` + `BLDINDEX` | [app/jcl/TRANFILE.jcl:32-41], [app/jcl/TRANFILE.jcl:49-62], [app/jcl/TRANFILE.jcl:67-75], [app/jcl/TRANFILE.jcl:79-112] | `●` |

`●` Two writers share this cluster with different record-filling conventions and
two incompatible `TRAN-ID` schemes (BR-114, BR-004)
[app/cbl/CBTRN02C.cbl:425], [app/cbl/CBACT04C.cbl:476-480],
[app/jcl/TRANFILE.jcl:53].

---

## 4. The interest-transaction generation `AWS.M2.CARDDEMO.SYSTRAN`

The interest run never writes the master directly; it writes a sequential GDG
generation that `COMBTRAN` later merges in (§3 C4).

```mermaid
stateDiagram-v2
    state "Generation plus 1 allocated, being written" as Writing
    state "Interest transaction row written" as Row
    state "Catalogued at normal step end" as Catalogued
    state "Deleted by the abnormal-termination disposition" as Deleted
    state "Scratched - oldest of six rolls off the GDG base" as Scratched

    [*] --> Writing
    Writing --> Row : CBACT04C 1300-B-WRITE-TX WRITE FD-TRANFILE-REC FROM TRAN-RECORD
    Row --> Row : one row per account, type and category whose rate is not zero
    Row --> Catalogued : run completes
    Row --> Deleted : any abend path - CALL CEE3ABD with ABCODE 999
    Catalogued --> Scratched : GDG base defined LIMIT 5 SCRATCH - cataloguing a sixth generation rolls the oldest off
    note right of Deleted : the whole generation goes, including rows already written, while the account REWRITEs survive - BR-065
    note right of Scratched : the sixth-oldest run's interest transactions are destroyed, possibly before COMBTRAN merged them
```

| # | From | To | Trigger — program/job + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| D1 | (does not exist) | created / written | `CBACT04C`: a non-zero `DIS-INT-RATE` for the current (account, type, category) ⇒ `1300-B-WRITE-TX` ⇒ `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` into the `SYSTRAN(+1)` generation | [app/cbl/CBACT04C.cbl:214-215], [app/cbl/CBACT04C.cbl:473-500], [app/jcl/INTCALC.jcl:37-41] | `●` |
| D2 | written | deleted | `CBACT04C` `9999-ABEND-PROGRAM` / `CALL 'CEE3ABD'` with the dataset's abnormal-termination disposition `DISP=(NEW,CATLG,DELETE)`; the whole generation is discarded while the account rewrites survive | [app/cbl/CBACT04C.cbl:628-632], [app/jcl/INTCALC.jcl:37], [app/cbl/CBACT04C.cbl:500] | `●` |
| D3 | catalogued (oldest of 6) | scratched | GDG base defined `LIMIT(5) SCRATCH`; each `INTCALC` run creates one generation, so the sixth-oldest run's interest transactions are destroyed on the day the sixth run completes — before `COMBTRAN` has necessarily merged them | [app/jcl/DEFGDGB.jcl:48-52], [app/jcl/INTCALC.jcl:37-41], [app/jcl/COMBTRAN.jcl:26] | `●` |

---

## 5. `DALYTRAN-RECORD` → `REJECT-RECORD` — the daily transaction as a business item

```mermaid
stateDiagram-v2
    state "In the daily feed" as InFeed
    state "Read - processed counter incremented" as Read
    state "Rejected 0100 - INVALID CARD NUMBER FOUND" as R0100
    state "Rejected 0101 - ACCOUNT RECORD NOT FOUND" as R0101
    state "Rejected 0102 - OVERLIMIT TRANSACTION" as R0102
    state "Rejected 0103 - TRANSACTION RECEIVED AFTER ACCT EXPIRATION" as R0103
    state "Validated - reason code 0" as Valid
    state "Posted - three persistent effects in order" as Posted
    state "Written to the rejects file - input record plus an 80-byte verdict" as Written

    [*] --> InFeed
    InFeed --> Read : CBTRN02C READ DALYTRAN-FILE status 00
    Read --> R0100 : READ XREF-FILE INVALID KEY - MOVE 100 - short-circuits every later check
    Read --> R0101 : READ ACCOUNT-FILE INVALID KEY - MOVE 101
    Read --> R0102 : ACCT-CREDIT-LIMIT not greater or equal to WS-TEMP-BAL - MOVE 102
    R0102 --> R0103 : expiry test runs anyway and overwrites 102 with 103
    Read --> R0103 : ACCT-EXPIRAION-DATE earlier than DALYTRAN-ORIG-TS first 10 bytes - MOVE 103
    Read --> Valid : both checks pass - WS-VALIDATION-FAIL-REASON equals 0
    Valid --> Posted : PERFORM 2000-POST-TRANSACTION
    R0100 --> Written : ADD 1 TO WS-REJECT-COUNT then WRITE FD-REJS-RECORD
    R0101 --> Written : ADD 1 TO WS-REJECT-COUNT then WRITE FD-REJS-RECORD
    R0103 --> Written : ADD 1 TO WS-REJECT-COUNT then WRITE FD-REJS-RECORD
    Posted --> [*]
    Written --> [*]
    note right of R0103 : reason 0102 is silently lost whenever 0103 also applies - BR-081
    note right of Written : there is no terminal Reprocessed state - nothing in the unit reads the rejects dataset - BR-108
```

| # | From | To | Trigger — program + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| E1 | (in feed) | Read | `CBTRN02C`: `READ DALYTRAN-FILE INTO DALYTRAN-RECORD`, status `'00'`; counter incremented | [app/cbl/CBTRN02C.cbl:346-352], [app/cbl/CBTRN02C.cbl:206] | `●` |
| E2 | Read | Rejected `0100` | `READ XREF-FILE` `INVALID KEY` → `MOVE 100 TO WS-VALIDATION-FAIL-REASON` | [app/cbl/CBTRN02C.cbl:383-387] | `●` |
| E3 | Read | Rejected `0101` | `READ ACCOUNT-FILE` `INVALID KEY` → `MOVE 101 ...` | [app/cbl/CBTRN02C.cbl:395-399] | `●` |
| E4 | Read | Rejected `0102` | `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL` false → `MOVE 102 ...` | [app/cbl/CBTRN02C.cbl:407-412] | `●` |
| E5 | Rejected `0102` | Rejected `0103` | `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` false → `MOVE 103 ...` **overwrites 102 unconditionally** | [app/cbl/CBTRN02C.cbl:414-419] | `●` |
| E6 | Read | Rejected `0103` | same statement, from a passing limit test | [app/cbl/CBTRN02C.cbl:414-419] | `●` |
| E7 | Read | Validated (reason 0) | both checks pass; `IF WS-VALIDATION-FAIL-REASON = 0` | [app/cbl/CBTRN02C.cbl:211] | `●` |
| E8 | Validated | Posted | `PERFORM 2000-POST-TRANSACTION` — three persistent effects (§2 B1/B2, §1 A1-A4, §3 C2) | [app/cbl/CBTRN02C.cbl:212], [app/cbl/CBTRN02C.cbl:440-442] | `●` |
| E9 | Rejected (any) | Written to rejects | `ADD 1 TO WS-REJECT-COUNT` + `WRITE FD-REJS-RECORD FROM REJECT-RECORD` | [app/cbl/CBTRN02C.cbl:214-215], [app/cbl/CBTRN02C.cbl:451] | `●` |

`●` There is **no terminal "Reprocessed" state**: nothing in the unit reads the
rejects dataset [app/jcl/POSTTRAN.jcl:34-38], [app/jcl/DALYREJS.jcl:21-28]
(BR-108). `○` Whether a manual or unexcavated process re-submits rejects is not
determinable from these files.

---

## 6. The rejects generation `AWS.M2.CARDDEMO.DALYREJS(+1)`

```mermaid
stateDiagram-v2
    state "New generation being written" as Writing
    state "Catalogued at normal step end" as Catalogued
    state "Deleted by the abnormal-termination disposition" as Deleted
    state "Scratched - oldest of six rolls off" as Scratched

    [*] --> Writing
    Writing --> Catalogued : normal step end
    Writing --> Deleted : any abend of the step - abnormal disposition is DELETE
    Catalogued --> Scratched : GDG LIMIT 5 SCRATCH rolls off
    note right of Deleted : an abend raised by a LATER transaction scratches rejects already written - BR-109
```

| # | From | To | Trigger — program/job + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| F1 | (none) | New, being written | `CBTRN02C`: `OPEN OUTPUT DALYREJS-FILE` under `DISP=(NEW,CATLG,DELETE)` | [app/cbl/CBTRN02C.cbl:293-306], [app/jcl/POSTTRAN.jcl:34] | `●` |
| F2 | Being written | Catalogued | normal step end | [app/jcl/POSTTRAN.jcl:34] | `●` |
| F3 | Being written | **Deleted** | any abend of the step — abnormal disposition is `DELETE` | [app/jcl/POSTTRAN.jcl:34] | `●` |
| F4 | Catalogued (oldest of 6) | Scratched | GDG `LIMIT(5) SCRATCH` rolls off | [app/jcl/DALYREJS.jcl:24-28] | `●` |

---

## 7. `DIS-GROUP-RECORD` — the interest-rate table

```mermaid
stateDiagram-v2
    state "Loaded - rate set N" as LoadedN
    state "Absent - cluster deleted, MAXCC reset to 0" as Absent
    state "Defined empty" as DefinedEmpty
    state "Loaded - rate set N plus 1" as LoadedN1

    [*] --> LoadedN
    LoadedN --> Absent : DISCGRP STEP05 DELETE CLUSTER then SET MAXCC equals 0
    Absent --> DefinedEmpty : DISCGRP STEP10 DEFINE CLUSTER KEYS 16 0 RECORDSIZE 50 50 INDEXED
    DefinedEmpty --> LoadedN1 : DISCGRP STEP15 REPRO INFILE DISCGRP OUTFILE DISCVSAM
    LoadedN1 --> Absent : the next DISCGRP run
    note right of LoadedN1 : replacement, not merge - every previous rate row disappears - BR-067
    note right of Absent : the record layout carries no effective date, no expiry and no version, so a past period cannot be recomputed
```

| # | From | To | Trigger — job + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| G1 | loaded (rate set *N*) → absent → defined empty → loaded (rate set *N+1*) | — | `DISCGRP`: `DELETE … CLUSTER` + `SET MAXCC = 0` (STEP05), `DEFINE CLUSTER` (STEP10), `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` (STEP15). Replacement, not merge | [app/jcl/DISCGRP.jcl:22-28], [app/jcl/DISCGRP.jcl:33-49], [app/jcl/DISCGRP.jcl:54-61] | `●` |

`●` The interest program never writes this table: `CBACT04C` opens it `INPUT`
[app/cbl/CBACT04C.cbl:254]. `◐` `DISCGRP` must have run before `INTCALC` can find
any rate [app/jcl/INTCALC.jcl:35-36].

---

## 8. `SEC-USER-DATA` — the user security file

**`●` Sign-on itself persists nothing. That "none" is the finding, and it is
stated here rather than left as an empty section.**

`●` `COSGN00C` mutates no persisted entity. Its only file operation is a keyed
`READ` without `UPDATE`; there is no `WRITE`, `REWRITE`, `DELETE`, `WRITEQ`,
`SYNCPOINT` or journal write anywhere in it [app/cbl/COSGN00C.cbl:211-219],
[app/cbl/COSGN00C.cbl:72-257]. `SEC-USER-DATA` is read-only to the online unit,
and `SEC-USR-FILLER PIC X(23)` is the only spare space on the record: the layout
carries **no status, lock, counter, expiry or last-sign-on field to transition**
[app/cpy/CSUSR01Y.cpy:17-23]. Consequently:

- `●` no last-sign-on stamp is recorded on success [app/cpy/CSUSR01Y.cpy:17-23],
  [app/cbl/COSGN00C.cbl:224-228] (BR-025);
- `●` no failure counter is incremented and **no account ever moves to a locked
  state, because no such state exists** [app/cbl/COSGN00C.cbl:209-257] (BR-024);
- `●` no audit record of any kind is written [app/cbl/COSGN00C.cbl:72-257];
- `●` the only state that crosses a task boundary is **in-flight, not
  persisted**: the 160-byte `CARDDEMO-COMMAREA` `◐` [app/cpy/COCOM01Y.cpy:19-44]
  and, in practice, the terminal's own buffer [app/cpy-bms/COSGN00.CPY:85],
  [app/cbl/COSGN00C.cbl:151-157] (BR-029, BR-031, BR-030).

The single persisted transition of the unit is a **bulk replace of the whole
file**, not a per-entity lifecycle.

```mermaid
stateDiagram-v2
    state "Population P - whatever the file currently holds" as PopP
    state "Flat file and KSDS both deleted - MAXCC reset to 0" as Gone
    state "KSDS redefined, KEYS 8 0, RECORDSIZE 80 80" as Redefined
    state "Population equals the ten seeded in-stream records" as Seeded

    [*] --> PopP
    PopP --> Gone : DUSRSECJ deletes AWS.M2.CARDDEMO.USRSEC.PS and the KSDS
    Gone --> Redefined : DUSRSECJ DEFINE CLUSTER
    Redefined --> Seeded : DUSRSECJ REPRO of the ten in-stream records keyed on SEC-USR-ID
    Seeded --> Gone : the next DUSRSECJ run
    note right of Seeded : any user record added since the previous run is discarded - BR-035
    note right of PopP : no draft, active, locked or disabled state exists on the record at all
```

| # | From | To | Trigger — job + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| H1 | population *P* | population = the ten seeded records | `DUSRSECJ`: `AWS.M2.CARDDEMO.USRSEC.PS` deleted and recreated from ten in-stream records; `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` deleted, redefined and reloaded with exactly those records keyed on `SEC-USR-ID` | [app/jcl/DUSRSECJ.jcl:23-26], [app/jcl/DUSRSECJ.jcl:32-49], [app/jcl/DUSRSECJ.jcl:62-73], [app/jcl/DUSRSECJ.jcl:80-88] | `●` |

`○` Whether any program **outside these nine files** writes `USRSEC` — for
instance a user-maintenance screen reached through `'COADM01C'` — cannot be
determined here. The unexcavated unit `user-administration` is the obvious
candidate and would add transitions this diagram cannot yet show.

---

## 9. CICS files `TRANSACT` / `CXACAIX` in region `CICSAWSA`

A resource state, not a business entity — included because an abend can leave the
online region without its transaction master.

```mermaid
stateDiagram-v2
    state "Open to the CICS region" as Open
    state "Closed by the batch job" as Closed
    state "Stuck closed - manual CEMT SET FIL OPE required" as Stuck

    [*] --> Open
    Open --> Closed : TRANFILE CLCIFIL step - CEMT SET FIL TRANSACT CLO and CEMT SET FIL CXACAIX CLO through PGM equals SDSF
    Closed --> Open : TRANFILE OPCIFIL step at the end of the job
    Closed --> Stuck : any abend in STEP05 to STEP30 flushes OPCIFIL - it carries no COND EVEN
    Stuck --> Open : an operator reopens them by hand
```

| # | From | To | Trigger — job + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| I1 | Open | Closed | `TRANFILE` `CLCIFIL`: `CEMT SET FIL(TRANSACT ) CLO`, `CEMT SET FIL(CXACAIX ) CLO` | [app/jcl/TRANFILE.jcl:22-28] | `●` |
| I2 | Closed | Open | `OPCIFIL` at the end of `TRANFILE` | [app/jcl/TRANFILE.jcl:116-122] | `●` |
| I3 | Closed | **stuck Closed** | any abend in `STEP05`-`STEP30` flushes `OPCIFIL` — it carries no `COND=EVEN`; recovery is a manual `CEMT SET FIL(...) OPE` | [app/jcl/TRANFILE.jcl:32-112], [app/jcl/TRANFILE.jcl:116] | `◐` |

`●` `POSTTRAN` does **not** close the CICS files, unlike `TRANFILE`
[app/jcl/POSTTRAN.jcl:39-42], [app/jcl/TRANFILE.jcl:22-28].

---

## 10. The posting run itself — outcome state

Run-level, not an entity; kept because BR-113 turns a housekeeping failure into a
silent-success failure mode and the fragment records these three transitions.

```mermaid
stateDiagram-v2
    state "Running" as Running
    state "Completed RC 0" as RC0
    state "Completed RC 4 - at least one transaction rejected" as RC4
    state "Abended U999" as Abend

    [*] --> Running
    Running --> RC0 : EOF reached and WS-REJECT-COUNT equals 0
    Running --> RC4 : EOF reached and WS-REJECT-COUNT greater than 0 - MOVE 4 TO RETURN-CODE
    Running --> Abend : any unchecked-status path - CALL CEE3ABD with ABCODE 999 and TIMING 0
    note right of Abend : the six closes run BEFORE the counters and the return code, so a close failure abends a run whose money is applied, whose rejects are scratched, and which never set RC 4 - BR-113
```

| # | From | To | Trigger — program + statement | Anchor | Conf. |
|---|---|---|---|---|---|
| J1 | Running | Completed RC 0 | EOF reached, `WS-REJECT-COUNT = 0` | [app/cbl/CBTRN02C.cbl:227-232] | `●` |
| J2 | Running | Completed RC 4 | EOF reached, `WS-REJECT-COUNT > 0` → `MOVE 4 TO RETURN-CODE` | [app/cbl/CBTRN02C.cbl:229-231] | `●` |
| J3 | Running | Abended (U999) | any unchecked-status path → `CALL 'CEE3ABD' USING ABCODE(999), TIMING(0)` | [app/cbl/CBTRN02C.cbl:707-711] | `●` |

`●` The interest run has no equivalent RC state: `CBACT04C` never sets a
`RETURN-CODE`, so its only outcome signals are the abend itself and the `DISP` of
`SYSTRAN(+1)` (BR-066, BR-065) [app/cbl/CBACT04C.cbl:628-632],
[app/jcl/INTCALC.jcl:37].

---

## Entities the excavated units read but never mutate

`●` `CARD-XREF-RECORD` — opened `INPUT` by `CBACT04C`
[app/cbl/CBACT04C.cbl:272] and read `INVALID KEY` only by `CBTRN02C`
[app/cbl/CBTRN02C.cbl:383-391]. No state machine in these three units.
`●` `DIS-GROUP-RECORD` at run time — read-only to `CBACT04C`
[app/cbl/CBACT04C.cbl:254]; its table-level lifecycle is §7.
`●` `TRAN-CAT-BAL-RECORD` to the interest unit — opened `INPUT`
[app/cbl/CBACT04C.cbl:236]; it is mutated only by the poster (§2).
`○` `CUSTOMER-RECORD`, `CARD-RECORD`, `TRAN-TYPE-RECORD`, `TRAN-CAT-RECORD` and
the DB2 tables are outside the three excavated units entirely — **not analysed**,
not "without state".
