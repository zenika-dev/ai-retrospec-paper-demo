# State machines

One Mermaid `stateDiagram-v2` per entity whose state is **persisted and mutated**
by code read in this run's three excavated units (`interest-calculation`,
`transaction-posting`, `authentication-and-session`). States come from actual
field values/flags in the record layouts (copybook + field cited); every
observed transition carries the triggering program and a source anchor;
transitions assumed but not observed are marked `○`, not omitted. Glyphs and
anchor rules per `references/confidence.md`: `●` CONFIRMED, `◐` INFERRED,
`○` GAP/unobserved.

Entities out of scope for this file: **card** and **customer** records exist in
the layouts but no excavated program reads or writes them — `CBTRN01C` opens
`CUSTFILE` and `CARDFILE` and never reads either ● [app/cbl/CBTRN01C.cbl:155-162]
(its only `READ` statements target `DALYTRAN-FILE`, `XREF-FILE` and
`ACCOUNT-FILE` ● [app/cbl/CBTRN01C.cbl:202-250]) — so every `CARD-ACTIVE-STATUS`
[app/cpy/CVACT02Y.cpy:10] or customer-field transition is `○` unobserved and no
diagram is drawn. Read-only records (card xref ● [app/cpy/CVACT03Y.cpy:4-8],
disclosure-group rate table ● [app/cpy/CVTRA02Y.cpy:4-9]) and the `USRSEC` user
record (read-only in `COSGN00C` ● [app/cbl/COSGN00C.cbl:209-257]; provisioned
only as a bulk delete + define + `REPRO` ● [app/jcl/DUSRSECJ.jcl:58-88], no
per-record mutation, no lockout or disable mechanism ● — a wrong password simply
re-prompts [app/cbl/COSGN00C.cbl:241-246]) are likewise skipped.

---

## 1. Account — billing-cycle state

Record `ACCOUNT-RECORD` (copybook `CVACT01Y`, RECLN 300) ● [app/cpy/CVACT01Y.cpy:4-17],
dataset `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` opened I-O and `REWRITE`-en by both
batch writers ● [app/jcl/POSTTRAN.jcl:39-40] [app/jcl/INTCALC.jcl:33-34].
State-bearing fields (verbatim): `ACCT-CURR-BAL PIC S9(10)V99` ●
[app/cpy/CVACT01Y.cpy:7], `ACCT-CURR-CYC-CREDIT PIC S9(10)V99` ●
[app/cpy/CVACT01Y.cpy:13], `ACCT-CURR-CYC-DEBIT PIC S9(10)V99` ●
[app/cpy/CVACT01Y.cpy:14]. The record also carries a status flag
`ACCT-ACTIVE-STATUS PIC X(01)` ● [app/cpy/CVACT01Y.cpy:6] — no excavated program
reads or writes it, and no value domain for it exists in the excavated sources,
so its transitions are `○` unobserved (not drawn). `ACCT-CREDIT-LIMIT` ●
[app/cpy/CVACT01Y.cpy:8] and `ACCT-EXPIRAION-DATE` ● [app/cpy/CVACT01Y.cpy:11]
act as per-transaction validation gates, not account state changes (see note 3).

```mermaid
stateDiagram-v2
    state "Cycle zeroed - ACCT-CURR-CYC-CREDIT = 0 and ACCT-CURR-CYC-DEBIT = 0" as CycZero
    state "Cycle accumulating - cycle buckets hold this cycle's posted amounts" as CycAccum
    [*] --> CycZero : account creation ○ not observed in the excavated units
    CycZero --> CycAccum : CBTRN02C 2800-UPDATE-ACCOUNT-REC app/cbl/CBTRN02C.cbl:547-554
    CycAccum --> CycAccum : CBTRN02C 2800-UPDATE-ACCOUNT-REC app/cbl/CBTRN02C.cbl:547-554
    CycAccum --> CycZero : CBACT04C 1050-UPDATE-ACCOUNT app/cbl/CBACT04C.cbl:352-356
    note right of CycAccum
        CBACT04C flushes the PREVIOUS account at each account switch app/cbl/CBACT04C.cbl:194-196
        the final TCATBALF account never reaches CycZero: the EOF flush is a dead branch app/cbl/CBACT04C.cbl:219-221
    end note
```

| From → To | Trigger | Effect on persisted fields | Glyph / anchor |
|---|---|---|---|
| `[*]` → CycleZero | `○` no record-creating program in the three excavated units — `CBTRN02C` and `CBACT04C` only `REWRITE` records they previously `READ` by key (an account read miss is fatal in `CBACT04C` ● [app/cbl/CBACT04C.cbl:373-390], a validation reject in `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:396-399]) | — | ○ |
| CycleZero → CycAccum | `CBTRN02C` `2800-UPDATE-ACCOUNT-REC` (daily posting, job `POSTTRAN` ● [app/jcl/POSTTRAN.jcl:23]) | `ACCT-CURR-BAL += DALYTRAN-AMT`; amount `>= 0` → `ACCT-CURR-CYC-CREDIT += amount`, else `ACCT-CURR-CYC-DEBIT += amount`; `REWRITE` | ● [app/cbl/CBTRN02C.cbl:545-554] |
| CycAccum → CycAccum | same trigger, every subsequent posted transaction | same effect | ● [app/cbl/CBTRN02C.cbl:547-554] |
| CycAccum → CycZero | `CBACT04C` `1050-UPDATE-ACCOUNT` (monthly interest run, job `INTCALC` ● [app/jcl/INTCALC.jcl:22]), executed on each account switch in the `TCATBALF` sweep ● [app/cbl/CBACT04C.cbl:194-196] | `ACCT-CURR-BAL += WS-TOTAL-INT` (the account's accrued monthly interest); `ACCT-CURR-CYC-CREDIT = 0`; `ACCT-CURR-CYC-DEBIT = 0`; `REWRITE` | ● [app/cbl/CBACT04C.cbl:352-356] |

Notes:

1. **The last account of an interest run stays CycAccum.** The flush at
   end-of-input sits in an `ELSE` branch that is unreachable under pre-test
   `PERFORM UNTIL` ● [app/cbl/CBACT04C.cbl:219-221] — the final account's
   interest is never folded into `ACCT-CURR-BAL` and its buckets are never
   zeroed (branch structure ●, unreachability ◐ from COBOL `PERFORM UNTIL`
   semantics).
2. **Silent rewrite failure.** `CBTRN02C`'s account `REWRITE ... INVALID KEY`
   sets reason 109 `'ACCOUNT RECORD NOT FOUND'` that nothing consumes — no
   display, no reject, no abend; posting continues ● [app/cbl/CBTRN02C.cbl:554-559].
3. **Gates that reject, not states.** `CBTRN02C` refuses a transaction when
   `ACCT-CREDIT-LIMIT < ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT +
   DALYTRAN-AMT` (reason 102 `'OVERLIMIT TRANSACTION'`) ●
   [app/cbl/CBTRN02C.cbl:403-413] or when `ACCT-EXPIRAION-DATE <
   DALYTRAN-ORIG-TS (1:10)` (reason 103) ● [app/cbl/CBTRN02C.cbl:414-420];
   both leave the account record untouched — the *transaction* moves to
   `rejected` (entity 2), the account does not change state.
4. **Concurrent-update hazard on the state above.** Both writers open the
   master `DISP=SHR` while the CICS region holds the same file ●
   [app/jcl/POSTTRAN.jcl:39-40] [app/jcl/TRANFILE.jcl:116-122] — a lost update
   between a batch `READ` and `REWRITE` silently drops a state change ◐
   (consequence; the pattern is ● [app/cbl/CBTRN02C.cbl:547-554]).

---

## 2. Transaction — arrival → posted / rejected; system-generated interest

Two record layouts share the lifecycle: `DALYTRAN-RECORD` (350 bytes, copybook
`CVTRA06Y`) ● [app/cpy/CVTRA06Y.cpy:4-18] for arrivals in
`AWS.M2.CARDDEMO.DALYTRAN.PS` ● [app/jcl/POSTTRAN.jcl:30-31], and
`TRAN-RECORD` (350 bytes, copybook `CVTRA05Y`) ● [app/cpy/CVTRA05Y.cpy:4-18]
persisted in the master `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (key `TRAN-ID`
X(16) ● [app/cpy/CVTRA05Y.cpy:5]) and in `AWS.M2.CARDDEMO.SYSTRAN` generations
● [app/jcl/INTCALC.jcl:37-41]. The posted state is distinguished by
`TRAN-PROC-TS X(26)` stamped at posting ● [app/cpy/CVTRA05Y.cpy:17]
[app/cbl/CBTRN02C.cbl:437-438] — the master even carries a non-unique
alternate index on that timestamp (`KEYS(26 304)`) ● [app/jcl/TRANFILE.jcl:79-92].

```mermaid
stateDiagram-v2
    state "Daily arrival - DALYTRAN-RECORD in AWS.M2.CARDDEMO.DALYTRAN.PS" as Daily
    state "Posted - TRAN-RECORD in the master KSDS, TRAN-PROC-TS stamped" as Posted
    state "Rejected - 350-byte original + 80-byte reason trailer in DALYREJS +1" as Rejected
    state "System-generated - interest TRAN-RECORD in SYSTRAN +1" as SysGen
    [*] --> Daily : producer of the daily file ○ not in the excavated units
    Daily --> Posted : CBTRN02C 2000-POST-TRANSACTION + 2900 app/cbl/CBTRN02C.cbl:424-442
    Daily --> Rejected : CBTRN02C 2500-WRITE-REJECT-REC app/cbl/CBTRN02C.cbl:211-215
    [*] --> SysGen : CBACT04C 1300-B-WRITE-TX app/cbl/CBACT04C.cbl:473-515
    SysGen --> Posted : COMBTRAN STEP10 IDCAMS REPRO app/jcl/COMBTRAN.jcl:41-48
    Posted --> Closed : TRANFILE.jcl STEP05 IDCAMS DELETE cluster, bulk app/jcl/TRANFILE.jcl:32-41
    Rejected --> Closed : no excavated consumer ○, GDG LIMIT 5 app/jcl/DALYREJS.jcl:26
    Closed --> [*]
```

| From → To | Trigger | Persisted effect | Glyph / anchor |
|---|---|---|---|
| `[*]` → DailyArrival | `○` the producer of `AWS.M2.CARDDEMO.DALYTRAN.PS` is outside the excavated units | — | ○ |
| DailyArrival → Posted | `CBTRN02C` `2000-POST-TRANSACTION` then `2900-WRITE-TRANSACTION-FILE` (job `POSTTRAN`), when validation reason = 0 ● [app/cbl/CBTRN02C.cbl:211-212] | `DALYTRAN-*` copied to `TRAN-*` (id, type, category, source, description, amount, merchant fields, card number, orig ts); `TRAN-PROC-TS` = current time; `WRITE` to the master keyed `TRAN-ID` | ● [app/cbl/CBTRN02C.cbl:424-442] [app/cbl/CBTRN02C.cbl:562-578] |
| DailyArrival → Rejected | `CBTRN02C` `2500-WRITE-REJECT-REC`, when reason ≠ 0 ● [app/cbl/CBTRN02C.cbl:213-215] | original 350-byte record + 80-byte trailer (`reason PIC 9(04)` + `desc X(76)`) written to `AWS.M2.CARDDEMO.DALYREJS(+1)`; job ends `RETURN-CODE = 4` if any | ● [app/cbl/CBTRN02C.cbl:446-465] [app/cbl/CBTRN02C.cbl:229-231] [app/jcl/POSTTRAN.jcl:34-38] |
| `[*]` → SysGen | `CBACT04C` `1300-B-WRITE-TX` (job `INTCALC`), one row per rate-bearing category balance | `TRAN-ID` = `PARM-DATE` ++ 6-digit counter; type `'01'`, cat `'05'`, source `'System'`, desc `'Int. for a/c <id>'`, amount = monthly interest, card from xref, both timestamps = run time; `WRITE` to `AWS.M2.CARDDEMO.SYSTRAN(+1)` | ● [app/cbl/CBACT04C.cbl:473-515] [app/jcl/INTCALC.jcl:37-41] |
| SysGen → Posted | `COMBTRAN` STEP10 (IDCAMS `REPRO`) after STEP05R sorts `TRANSACT.BKUP(0)` + `SYSTRAN(0)` ascending on `TRAN-ID` | merged rows loaded into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | ● [app/jcl/COMBTRAN.jcl:22-48] |
| Posted → Closed | `TRANFILE.jcl` STEP05 (IDCAMS `DELETE ... CLUSTER`, with CICS files closed first) — a bulk lifecycle event, not a per-record transition | the whole master cluster is destroyed (then redefined and re-seeded from `DALYTRAN.PS.INIT` by STEP10/STEP15) | ● [app/jcl/TRANFILE.jcl:32-41] [app/jcl/TRANFILE.jcl:67-75] |
| Rejected → Closed | `○` no reader of `DALYREJS` exists in the excavated units; the GDG keeps `LIMIT(5)` generations, older ones scratched | — | ● for the limit [app/jcl/DALYREJS.jcl:26], ○ for any reprocessing |

Notes:

1. **Half-posted is reachable.** The posting order is TCATBAL → account →
   transaction record ● [app/cbl/CBTRN02C.cbl:440-442]; a `WRITE` failure at the
   last step (e.g. duplicate `TRAN-ID`, status `'22'`) abends the run with both
   balances already committed and the record unwritten — no rollback exists ◐
   consequence of ● [app/cbl/CBTRN02C.cbl:562-578].
2. **Reject reasons** (all observed ● [app/cbl/CBTRN02C.cbl:380-420]): 100
   `'INVALID CARD NUMBER FOUND'`, 101 `'ACCOUNT RECORD NOT FOUND'`, 102
   `'OVERLIMIT TRANSACTION'`, 103 `'TRANSACTION RECEIVED AFTER ACCT
   EXPIRATION'`; a transaction failing both 102 and 103 records only 103 (the
   later check overwrites) ● [app/cbl/CBTRN02C.cbl:407-420].
3. `CBTRN01C` claims the same posting function but contains no `WRITE` at all —
   it only reads and echoes, so it mutates no transaction state ●
   [app/cbl/CBTRN01C.cbl:154-494].

---

## 3. Transaction category balance row

Record `TRAN-CAT-BAL-RECORD` (50 bytes, copybook `CVTRA01Y`), key
`TRAN-CAT-KEY` = `TRANCAT-ACCT-ID PIC 9(11)` + `TRANCAT-TYPE-CD PIC X(02)` +
`TRANCAT-CD PIC 9(04)` ● [app/cpy/CVTRA01Y.cpy:4-10], balance field
`TRAN-CAT-BAL PIC S9(09)V99` ● [app/cpy/CVTRA01Y.cpy:9], dataset
`AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` opened I-O by `CBTRN02C` ●
[app/cbl/CBTRN02C.cbl:57-61] [app/jcl/POSTTRAN.jcl:41-42] and read
sequentially by `CBACT04C` ● [app/cbl/CBACT04C.cbl:28-32] [app/jcl/INTCALC.jcl:27-28].

```mermaid
stateDiagram-v2
    state "Row absent - no TCATBALF record for the key (account, type, category)" as RowAbsent
    state "Row present - TRAN-CAT-BAL holds the running balance" as RowPresent
    [*] --> RowAbsent : initial seeding of TCATBALF ○ not in the excavated units
    RowAbsent --> RowPresent : CBTRN02C 2700-A-CREATE-TCATBAL-REC app/cbl/CBTRN02C.cbl:503-524
    RowPresent --> RowPresent : CBTRN02C 2700-B-UPDATE-TCATBAL-REC app/cbl/CBTRN02C.cbl:526-542
    RowPresent --> [*] : no delete or zeroing of a row ○ observed
```

| From → To | Trigger | Persisted effect | Glyph / anchor |
|---|---|---|---|
| `[*]` → RowAbsent | `○` the initial seeding of `TCATBALF` is outside the excavated units | — | ○ |
| RowAbsent → RowPresent | `CBTRN02C` `2700-A-CREATE-TCATBAL-REC`, entered when the keyed `READ` returns status `'23'` (tolerated) ● [app/cbl/CBTRN02C.cbl:474-499] | `INITIALIZE TRAN-CAT-BAL-RECORD`, key fields set, `TRAN-CAT-BAL += DALYTRAN-AMT`, `WRITE` | ● [app/cbl/CBTRN02C.cbl:503-524] |
| RowPresent → RowPresent | `CBTRN02C` `2700-B-UPDATE-TCATBAL-REC`, on every posted transaction hitting an existing key | `TRAN-CAT-BAL += DALYTRAN-AMT`, `REWRITE` | ● [app/cbl/CBTRN02C.cbl:526-542] |
| RowPresent → `[*]` | `○` no excavated code deletes, zeroes or ages a row | — | ○ |

Note: the interest run (`CBACT04C`) consumes rows as accrual input
(`TRAN-CAT-BAL × DIS-INT-RATE / 1200` per row ● [app/cbl/CBACT04C.cbl:464-467])
but never writes `TCATBALF` — the file's only writer among the excavated
programs is `CBTRN02C` ● [app/cbl/CBACT04C.cbl:236] (TCATBALF opened INPUT).

---

## 4. User session — sign-on pseudo-conversation (transaction `CC00`)

Session state lives in the 160-byte ◐ `CARDDEMO-COMMAREA` (copybook
`COCOM01Y`) ● [app/cpy/COCOM01Y.cpy:19-44], retained by CICS across tasks via
`EXEC CICS RETURN TRANSID ('CC00') COMMAREA (CARDDEMO-COMMAREA)` ●
[app/cbl/COSGN00C.cbl:98-102] — persisted by the transaction monitor, not in a
dataset. State-bearing fields: `CDEMO-USER-TYPE PIC X(01)` with 88s
`CDEMO-USRTYP-ADMIN VALUE 'A'` / `CDEMO-USRTYP-USER VALUE 'U'` ●
[app/cpy/COCOM01Y.cpy:26-28], and `CDEMO-PGM-CONTEXT PIC 9(01)` with 88s
`CDEMO-PGM-ENTER VALUE 0` / `CDEMO-PGM-REENTER VALUE 1` ●
[app/cpy/COCOM01Y.cpy:29-31]. Credentials are checked against the read-only
`USRSEC` record (`SEC-USR-PWD PIC X(08)` compared by plain equality ●
[app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:223]).

```mermaid
stateDiagram-v2
    state "Unauthenticated - sign-on screen sent, terminal parked on CC00" as Unauth
    state "Auth failed - error message shown, no attempt counter" as AuthFail
    state "Session admin - CDEMO-USER-TYPE A, control XCTL to COADM01C" as SessAdmin
    state "Session user - CDEMO-USER-TYPE U, control XCTL to COMEN01C" as SessUser
    state "Ended - PF3, terminal released from CC00" as Ended
    [*] --> Unauth : first task, EIBCALEN = 0 app/cbl/COSGN00C.cbl:80-83
    Unauth --> Unauth : blank id, blank password or invalid key app/cbl/COSGN00C.cbl:117-130
    Unauth --> AuthFail : pwd mismatch, RESP 13 or other RESP app/cbl/COSGN00C.cbl:241-256
    AuthFail --> Unauth : re-send then RETURN TRANSID CC00 COMMAREA app/cbl/COSGN00C.cbl:98-102
    Unauth --> SessAdmin : pwd match, SEC-USR-TYPE A app/cbl/COSGN00C.cbl:223-234
    Unauth --> SessUser : pwd match, SEC-USR-TYPE U app/cbl/COSGN00C.cbl:235-239
    Unauth --> Ended : PF3 SEND TEXT + bare RETURN app/cbl/COSGN00C.cbl:162-172
    SessAdmin --> [*]
    SessUser --> [*]
```

| From → To | Trigger | Effect on session state | Glyph / anchor |
|---|---|---|---|
| `[*]` → Unauthenticated | terminal invokes transaction `CC00` (first task arrives with `EIBCALEN = 0`); the `CC00` → `COSGN00C` binding (PCT/RDO) is outside the excavated units ○ | screen `COSGN0A` sent, terminal parked on `CC00` with the commarea | ● [app/cbl/COSGN00C.cbl:80-83] [app/cbl/COSGN00C.cbl:98-102] |
| Unauth → Unauth | blank User ID or blank Password, or any attention key other than ENTER/PF3 | error line `ERRMSGO` set, screen re-sent, re-park | ● [app/cbl/COSGN00C.cbl:117-130] [app/cbl/COSGN00C.cbl:91-94] |
| Unauth → AuthFail | credential check: password mismatch (`SEC-USR-PWD ≠ WS-USER-PWD`), user not found (`RESP 13`), or other read `RESP` | distinct message per failure, cursor repositioned, screen re-sent; `CDEMO-USER-ID` already holds the attempted id (stamped before the check) ◐ | ● [app/cbl/COSGN00C.cbl:241-256] [app/cbl/COSGN00C.cbl:132-136] |
| AuthFail → Unauth | the quasi-conversational `RETURN TRANSID (WS-TRANID) COMMAREA ...` | terminal re-parks on `CC00` with the commarea retained — **no failure counter, delay or lockout exists anywhere in the read source** ● | ● [app/cbl/COSGN00C.cbl:98-102] |
| Unauth → SessionAdmin | ENTER with matching credentials and `SEC-USR-TYPE = 'A'` | commarea built: `CDEMO-FROM-TRANID 'CC00'`, `CDEMO-FROM-PROGRAM 'COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE 'A'`, `CDEMO-PGM-CONTEXT 0` (`CDEMO-PGM-ENTER`); `XCTL` to admin menu `COADM01C` with the commarea | ● [app/cbl/COSGN00C.cbl:223-234] |
| Unauth → SessionUser | same with `SEC-USR-TYPE = 'U'` | same, `CDEMO-USER-TYPE 'U'`; `XCTL` to user menu `COMEN01C` | ● [app/cbl/COSGN00C.cbl:235-239] |
| Unauth → Ended | PF3 | `SEND TEXT` thank-you message, then a bare `EXEC CICS RETURN` with no `TRANSID` — the terminal is released from `CC00` and the pseudo-conversation ends | ● [app/cbl/COSGN00C.cbl:88-90] [app/cbl/COSGN00C.cbl:162-172] |

Notes:

1. **Downstream session evolution is `○`.** The `CDEMO-PGM-ENTER` →
   `CDEMO-PGM-REENTER` toggle and any later commarea mutation belong to
   `COADM01C` / `COMEN01C`, which are outside the excavated units —
   whether they re-validate `CDEMO-USER-TYPE` is unknown ○.
2. The routing decision rests solely on the record byte `SEC-USR-TYPE` copied
   into `CDEMO-USER-TYPE` ● [app/cbl/COSGN00C.cbl:227] — a trusted commarea is
   the only authorization signal handed on ◐ (see `permissions.md` for the
   enforcement matrix).
3. `CBTRN01C`'s dead opens (`CUSTFILE`, `CARDFILE`, `TRANFILE`) and the
   card/customer records are covered in the scope note above; the `USRSEC`
   record has no mutable status field beyond `SEC-USR-TYPE` (set at seed time
   ● [app/jcl/DUSRSECJ.jcl:35-44]) and no disable/lock transition exists in
   the excavated code ○.
