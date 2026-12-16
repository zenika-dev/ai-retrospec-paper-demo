# State machines - CardDemo (Lens 2)

## Scope, method, legend

- Scope: entities whose state is PERSISTED (a field of a VSAM/sequential record, or the CICS commarea carried across pseudo-conversational tasks) AND MUTATED, as seen from the three excavated units `interest-calculation` (`CBACT04C`), `transaction-posting` (`CBTRN02C`), `authentication-and-session` (`COSGN00C`, `DUSRSECJ`). Writers that belong to the 12 out-of-scope units (`COACTUPC`, `COCRDUPC`, `COUSR01C/02C/03C`, `COMEN01C`, `COADM01C`, `CBIMPORT`, `COBIL00C`, `COTRN02C`) are named when they are the only writer of a state; only the cited span was read, and the transition is graded accordingly.
- Rules applied: every state is a value (or value class) of a named persisted field with its PIC clause; every arrow is labelled with the program/paragraph that fires it and has a row in the table under the diagram; transitions that the data model allows but that were NOT observed in excavated code are drawn and marked `○ unobserved`, never omitted.
- Glyphs: `●` read in source (anchor proves it) · `◐` inferred / span of an out-of-scope program · `○` gap. Anchors `[app/path:lines]`.
- Rule references `BR-NNN` point to `retrospec/system/rules.md`; `Q-NNN` to `retrospec/questions.md`.

Machines: 5 entities (6 diagrams - the account has two orthogonal state variables). Entities considered and rejected are listed in section 6.

---

## 1. Account (`ACCOUNT-RECORD`, `app/cpy/CVACT01Y.cpy`, RECLN 300, dataset `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`)

Two independent state variables live on the same record:
- `ACCT-ACTIVE-STATUS PIC X(01)` ● [app/cpy/CVACT01Y.cpy:6] - the business status. Read by NEITHER excavated program (BR-023, BR-052).
- The money/cycle triple `ACCT-CURR-BAL PIC S9(10)V99`, `ACCT-CURR-CYC-CREDIT PIC S9(10)V99`, `ACCT-CURR-CYC-DEBIT PIC S9(10)V99` ● [app/cpy/CVACT01Y.cpy:7] [app/cpy/CVACT01Y.cpy:13-14] - mutated by both excavated batch programs.

### 1a. `ACCT-ACTIVE-STATUS`

Value domain: the copybook declares no level-88. The only writer found, `COACTUPC` (unit account-management, out of scope), edits the new value through `1220-EDIT-YESNO` whose flag accepts `VALUES 'Y', 'N'` ◐ [app/cbl/COACTUPC.cbl:76-80] [app/cbl/COACTUPC.cbl:1473-1476]. Hence states `Y`, `N`, and "any other byte" (nothing in excavated code rejects it).

```mermaid
stateDiagram-v2
    state "ACCT-ACTIVE-STATUS = Y" as Active
    state "ACCT-ACTIVE-STATUS = N" as Inactive
    state "ACCT-ACTIVE-STATUS = other byte" as Other
    [*] --> Active : CBIMPORT import or initial load - unobserved
    [*] --> Inactive : CBIMPORT import or initial load - unobserved
    Active --> Inactive : COACTUPC account update REWRITE - unobserved
    Inactive --> Active : COACTUPC account update REWRITE - unobserved
    Active --> Active : CBTRN02C posts, CBACT04C accrues, status ignored
    Inactive --> Inactive : CBTRN02C posts, CBACT04C accrues, status ignored
    Other --> Other : CBTRN02C posts, CBACT04C accrues, status ignored
```

| From | To | Trigger (program / paragraph) | Confidence | Anchors | Notes |
|---|---|---|---|---|---|
| `[*]` | `Y` / `N` | Initial load or `CBIMPORT` (`MOVE EXP-ACCT-ACTIVE-STATUS TO ACCT-ACTIVE-STATUS`) | ○ unobserved | [app/cbl/CBIMPORT.cbl:329] [app/cpy/CVACT01Y.cpy:6] | Unit customer-data-management, out of scope; the line was found by search, the program was not read. |
| `Y` | `N` and `N` -> `Y` | `COACTUPC` account update: new value edited as Y/N, record rewritten with `REWRITE FILE(LIT-ACCTFILENAME)` | ○ unobserved (statements ◐) | [app/cbl/COACTUPC.cbl:1473-1476] [app/cbl/COACTUPC.cbl:4066] [app/cbl/COACTUPC.cbl:4115] | Unit account-management, out of scope; the edit and the REWRITE statements were read, the path between them was not. |
| any | same | `CBTRN02C 1500-VALIDATE-TRAN` never references the field; an inactive account posts normally (BR-052) | ● | [app/cbl/CBTRN02C.cbl:370-422] [app/cpy/CVACT01Y.cpy:6] | Q-008. |
| any | same | `CBACT04C 1050-UPDATE-ACCOUNT` rewrites the record with the status byte unchanged; inactive accounts accrue interest (BR-023) | ● | [app/cbl/CBACT04C.cbl:350-356] [app/cpy/CVACT01Y.cpy:5-17] | |

Conclusion for the rewrite: in the excavated scope the status is a pass-through attribute, not a guard. Whether it should gate posting or accrual is an open question (Q-008, interest unit questions.md).

### 1b. Balance and cycle buckets

States are value classes of the two cycle buckets; `ACCT-CURR-BAL` moves in every transition but has no discrete states.

```mermaid
stateDiagram-v2
    state "Cycle reset - CYC-CREDIT = 0 and CYC-DEBIT = 0" as Reset
    state "Cycle accumulating - a bucket is non-zero" as Accum
    state "Cycle never closed - last account in TCATBALF key order" as Stuck
    [*] --> Reset : initial load - unobserved
    Reset --> Accum : CBTRN02C 2800-UPDATE-ACCOUNT-REC posts amount
    Accum --> Accum : CBTRN02C 2800-UPDATE-ACCOUNT-REC posts amount
    Accum --> Reset : CBACT04C 1050-UPDATE-ACCOUNT flush - bal += total interest, buckets = 0
    Reset --> Reset : CBACT04C 1050-UPDATE-ACCOUNT flush with zero-rated rows
    Accum --> Stuck : CBACT04C EOF - dead branch, no flush
    Stuck --> Accum : next INTCALC run if another account sorts after it
    Accum --> Accum : COACTUPC or COBIL00C online update - unobserved
```

| From | To | Trigger (program / paragraph) | Confidence | Anchors | Notes |
|---|---|---|---|---|---|
| `[*]` | Reset | Initial account load | ○ unobserved | [app/cpy/CVACT01Y.cpy:13-14] | No loader of `ACCTDATA` in the excavated packets. |
| Reset / Accum | Accum | `CBTRN02C 2800-UPDATE-ACCOUNT-REC`: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`; `>= 0` -> `ACCT-CURR-CYC-CREDIT`, `< 0` -> `ACCT-CURR-CYC-DEBIT`; `REWRITE` (BR-044) | ● | [app/cbl/CBTRN02C.cbl:545-554] | Guard before the transition: overlimit test on the same buckets `ACCT-CREDIT-LIMIT >= CYC-CREDIT - CYC-DEBIT + DALYTRAN-AMT` (BR-035) [app/cbl/CBTRN02C.cbl:403-413]. |
| Accum | Accum (unchanged) | `CBTRN02C` account `REWRITE` raises `INVALID KEY` -> reason 109, no abend, category balance and transaction master already/still written (BR-045) | ● | [app/cbl/CBTRN02C.cbl:554-559] | Q-005: the account silently misses the posting. |
| Accum | Reset | `CBACT04C 1050-UPDATE-ACCOUNT` at account break: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`, `MOVE 0` to both buckets, `REWRITE` (BR-019, BR-020) | ● | [app/cbl/CBACT04C.cbl:350-369] [app/cbl/CBACT04C.cbl:194-200] | Not idempotent: a rerun adds interest again (BR-027). |
| Reset | Reset | Same flush when every row of the account was zero-rated (`DIS-INT-RATE = 0`), `WS-TOTAL-INT` = 0 (BR-009) | ● | [app/cbl/CBACT04C.cbl:214-217] [app/cbl/CBACT04C.cbl:350-356] | Record rewritten with no value change. |
| Accum | Stuck | `CBACT04C` main loop at EOF: `ELSE PERFORM 1050-UPDATE-ACCOUNT` is dead code, the last account in key order is never flushed (BR-022) | ● | [app/cbl/CBACT04C.cbl:188-222] [app/cbl/CBACT04C.cbl:340] | Its interest transactions ARE written to `SYSTRAN(+1)` (BR-010): Σ `TRAN-AMT` ≠ Σ balance deltas every run. |
| Stuck | Accum / Reset | Next `INTCALC` run: the account is flushed only if a higher-keyed account now exists in `TCATBALF` | ◐ | [app/cbl/CBACT04C.cbl:194-196] | Inferred from the break logic; no run history in the repo. |
| any | any | Online update of balance/limits by `COACTUPC` (account-management) or `ACCT-CURR-BAL` by `COBIL00C` (bill-payment) | ○ unobserved | [app/cbl/COACTUPC.cbl:4066] [app/cbl/COACTUPC.cbl:4115] | Out-of-scope units; `COBIL00C` is named as a `CVACT01Y` user by the posting fragment (BR-044), its code was not read. |

---

## 2. Daily transaction (`DALYTRAN-RECORD` -> `TRAN-RECORD` or `REJECT-RECORD`)

The "state" is the dataset that holds the record plus, for rejects, the persisted reason `WS-VALIDATION-FAIL-REASON PIC 9(04)` in the 80-byte trailer ● [app/cbl/CBTRN02C.cbl:176-182] [app/cbl/CBTRN02C.cbl:446-451]. Layouts: `DALYTRAN-RECORD` ● [app/cpy/CVTRA06Y.cpy:4-18]; `TRAN-RECORD` ● [app/cpy/CVTRA05Y.cpy:4-18]. Datasets: `AWS.M2.CARDDEMO.DALYTRAN.PS` (input), `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (master), `AWS.M2.CARDDEMO.DALYREJS(+1)` (rejects), `AWS.M2.CARDDEMO.SYSTRAN(+1)` (interest) ● [app/jcl/POSTTRAN.jcl:28-38] [app/jcl/INTCALC.jcl:37-41].

```mermaid
stateDiagram-v2
    state "In daily file DALYTRAN.PS" as Daily
    state "Validating - CBTRN02C 1500-VALIDATE-TRAN" as Validating
    state "Posted - TRAN-RECORD in TRANSACT KSDS" as Posted
    state "Rejected 0100 - invalid card" as R100
    state "Rejected 0101 - account not found" as R101
    state "Rejected 0102 - overlimit" as R102
    state "Rejected 0103 - after account expiration" as R103
    state "Interest generated - TRAN-RECORD in SYSTRAN GDG" as Sys
    state "Merged - TRANSACT.COMBINED then REPRO into TRANSACT" as Merged
    state "Master wiped - TRANFILE DELETE CLUSTER" as Wiped
    [*] --> Daily : producer of DALYTRAN.PS - unobserved
    Daily --> Validating : CBTRN02C 1000-DALYTRAN-GET-NEXT
    Validating --> R100 : XREF READ INVALID KEY
    Validating --> R101 : ACCOUNT READ INVALID KEY
    Validating --> R102 : credit limit lower than cycle volume plus amount
    Validating --> R103 : ORIG-TS date after ACCT-EXPIRAION-DATE - overwrites 0102
    Validating --> Posted : reason still 0 - 2000-POST-TRANSACTION
    Posted --> Posted : account REWRITE INVALID KEY - reason 109 not persisted
    [*] --> Sys : CBACT04C 1300-B-WRITE-TX
    Sys --> Merged : COMBTRAN STEP05R SORT and STEP10 REPRO
    Merged --> Posted : loaded into TRANSACT KSDS
    [*] --> Posted : COTRN02C online add - unobserved
    [*] --> Posted : TRANFILE STEP15 REPRO of DALYTRAN.PS.INIT
    Posted --> Wiped : TRANFILE STEP05 DELETE CLUSTER
    R100 --> [*] : no consumer found - Q-014
    R101 --> [*] : no consumer found - Q-014
    R102 --> [*] : no consumer found - Q-014
    R103 --> [*] : no consumer found - Q-014
```

| From | To | Trigger (program / paragraph) | Confidence | Anchors | Notes |
|---|---|---|---|---|---|
| `[*]` | Daily | Producer of `AWS.M2.CARDDEMO.DALYTRAN.PS` | ○ unobserved | [app/jcl/POSTTRAN.jcl:30-31] | Q-013. |
| Daily | Validating | `CBTRN02C 1000-DALYTRAN-GET-NEXT` (`READ DALYTRAN-FILE`), counters and reason slot reset (BR-037, BR-050) | ● | [app/cbl/CBTRN02C.cbl:345-369] [app/cbl/CBTRN02C.cbl:202-219] | |
| Validating | R100 | `READ XREF-FILE` `INVALID KEY` -> reason `100` `'INVALID CARD NUMBER FOUND'` (BR-032) | ● | [app/cbl/CBTRN02C.cbl:380-392] | Card master never opened. |
| Validating | R101 | `READ ACCOUNT-FILE` `INVALID KEY` -> reason `101` `'ACCOUNT RECORD NOT FOUND'` (BR-033) | ● | [app/cbl/CBTRN02C.cbl:393-399] | Only when reason still 0 (BR-034). |
| Validating | R102 | `ACCT-CREDIT-LIMIT < WS-TEMP-BAL` -> reason `102` `'OVERLIMIT TRANSACTION'` (BR-035) | ● | [app/cbl/CBTRN02C.cbl:403-413] | Q-003, Q-010. |
| Validating | R103 | `ACCT-EXPIRAION-DATE < DALYTRAN-ORIG-TS(1:10)` -> reason `103` (BR-036); overwrites a 102 set just before (BR-034) | ● | [app/cbl/CBTRN02C.cbl:414-420] [app/cbl/CBTRN02C.cbl:400-421] | Q-004, Q-009. |
| R100..R103 | written | `2500-WRITE-REJECT-REC`: 350-byte input + 80-byte trailer to `DALYREJS(+1)` (BR-038); WRITE failure abends (BR-039) | ● | [app/cbl/CBTRN02C.cbl:446-464] [app/jcl/POSTTRAN.jcl:34-38] | RC=4 when at least one reject (BR-048). |
| Validating | Posted | Reason 0 -> `2000-POST-TRANSACTION`: TCATBAL update, account update, then `2900-WRITE-TRANSACTION-FILE` (BR-040, BR-041, BR-046) | ● | [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:425-438] [app/cbl/CBTRN02C.cbl:562-579] | Duplicate `TRAN-ID` abends after the two earlier updates. |
| Posted | Posted | Account `REWRITE` `INVALID KEY` -> reason `109` in working storage only; transaction still written; reason reset next iteration (BR-045) | ● | [app/cbl/CBTRN02C.cbl:554-559] [app/cbl/CBTRN02C.cbl:208-216] | The 109 state is never persisted anywhere - Q-005. |
| `[*]` | Sys | `CBACT04C 1300-B-WRITE-TX`: one `TRAN-RECORD` per non-zero-rate category row, type `'01'` cat `'05'` source `'System'` (BR-010, BR-013) | ● | [app/cbl/CBACT04C.cbl:474-514] [app/jcl/INTCALC.jcl:37-41] | Ids unique only within a run (BR-012). |
| Sys | Merged | `COMBTRAN STEP05R` SORT of `TRANSACT.BKUP(0)` + `SYSTRAN(0)` on `TRAN-ID`, `STEP10 REPRO` into the KSDS (BR-053) | ● | [app/jcl/COMBTRAN.jcl:22-37] [app/jcl/COMBTRAN.jcl:41-49] | No de-duplication; ◐ REPRO rejects duplicate keys. Q-002. |
| `[*]` | Posted | `TRANFILE STEP15 REPRO` from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` (BR-054) | ● | [app/jcl/TRANFILE.jcl:67-75] | Q-013 (seed dataset naming). |
| `[*]` | Posted | Online transaction add `COTRN02C` (unit transaction-inquiry) | ○ unobserved | [app/cpy/CVTRA05Y.cpy:4-18] | Program not read; it is listed as a `TRAN-RECORD` user by the posting fragment (BR-040). |
| Posted | Wiped | `TRANFILE STEP05` `DELETE ... TRANSACT.VSAM.KSDS CLUSTER` after `CEMT SET FIL(TRANSACT) CLO` (BR-054) | ● | [app/jcl/TRANFILE.jcl:22-28] [app/jcl/TRANFILE.jcl:32-41] | Also: `CBTRN02C` opens the master `OUTPUT` (load mode), which presumes an empty cluster (BR-047) - Q-001. |
| Posted | Posted (immutable) | Neither `CBTRN02C` nor `CBACT04C` contains a `REWRITE`/`DELETE` on `TRANSACT-FILE` | ● | [app/cbl/CBTRN02C.cbl:562-579] [app/cbl/CBACT04C.cbl:500-514] | A posted transaction has no later state in the excavated scope. |

---

## 3. Transaction-category balance row (`TRAN-CAT-BAL-RECORD`, `app/cpy/CVTRA01Y.cpy`, RECLN 50, dataset `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`)

State field: `TRAN-CAT-BAL PIC S9(09)V99` ● [app/cpy/CVTRA01Y.cpy:9]; key `TRANCAT-ACCT-ID 9(11)` + `TRANCAT-TYPE-CD X(02)` + `TRANCAT-CD 9(04)` ● [app/cpy/CVTRA01Y.cpy:5-8].

```mermaid
stateDiagram-v2
    state "Absent - no row for account, type, category" as Absent
    state "Created - TRAN-CAT-BAL = first DALYTRAN-AMT" as Created
    state "Accumulated - TRAN-CAT-BAL += DALYTRAN-AMT" as Accum
    [*] --> Absent
    Absent --> Created : CBTRN02C 2700-UPDATE-TCATBAL INVALID KEY then 2700-A-CREATE-TCATBAL-REC WRITE
    Created --> Accum : CBTRN02C 2700-B-UPDATE-TCATBAL-REC REWRITE
    Accum --> Accum : CBTRN02C 2700-B-UPDATE-TCATBAL-REC REWRITE
    Created --> Created : CBACT04C 1200-GET-INTEREST-RATE and 1300-COMPUTE-INTEREST read only
    Accum --> Accum : CBACT04C 1200-GET-INTEREST-RATE and 1300-COMPUTE-INTEREST read only
    Accum --> Absent : cycle reset or reload - unobserved Q-015
    Created --> Absent : cycle reset or reload - unobserved Q-015
```

| From | To | Trigger (program / paragraph) | Confidence | Anchors | Notes |
|---|---|---|---|---|---|
| Absent | Created | `CBTRN02C 2700-UPDATE-TCATBAL`: random READ `INVALID KEY` (status `'23'`) -> `WS-CREATE-TRANCAT-REC = 'Y'` -> `2700-A-CREATE-TCATBAL-REC`: `INITIALIZE`, key set, `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `WRITE` (BR-042) | ● | [app/cbl/CBTRN02C.cbl:467-501] [app/cbl/CBTRN02C.cbl:503-510] [app/jcl/POSTTRAN.jcl:41-42] | Any type/category pair creates a row - Q-016. WRITE failure abends (BR-043). |
| Created / Accum | Accum | `2700-B-UPDATE-TCATBAL-REC`: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `REWRITE` (BR-042) | ● | [app/cbl/CBTRN02C.cbl:526-542] | No `ON SIZE ERROR` (◐ silent truncation). |
| Created / Accum | same | `CBACT04C` reads every row sequentially (`OPEN INPUT`), computes interest, never writes the file (BR-023, BR-025) | ● | [app/cbl/CBACT04C.cbl:236] [app/cbl/CBACT04C.cbl:188-217] [app/cbl/CBACT04C.cbl:464-467] | The balance is NOT consumed or reset by charging interest. |
| Created / Accum | Absent | Cycle reset, reload or purge of `TCATBALF` | ○ unobserved | [app/cbl/CBTRN02C.cbl:508] [app/cbl/CBTRN02C.cbl:527] | Q-015. ◐ A scheduler job named `TCATBALF` exists in the CA7 listing [app/scheduler/CardDemo.ca7:271]; its JCL is not in an excavated packet, so what it does is ○. |

Consequence for interest: because no excavated job resets the row, the interest base is a running lifetime total unless an unexcavated job resets it (BR-003, BR-029).

---

## 4. User security record (`SEC-USER-DATA`, `app/cpy/CSUSR01Y.cpy`, 80 bytes, dataset `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, CICS file `USRSEC`)

State fields: `SEC-USR-TYPE PIC X(01)` ● [app/cpy/CSUSR01Y.cpy:22] (role) and existence of the record under key `SEC-USR-ID PIC X(08)` ● [app/cpy/CSUSR01Y.cpy:18]. `SEC-USR-PWD PIC X(08)` ● [app/cpy/CSUSR01Y.cpy:21] is an attribute, not a state (no lockout/expiry state exists, BR-073). Domain of the type: `A` and `U` in the seed ● [app/jcl/DUSRSECJ.jcl:35-44]; the record field has no level-88, only the commarea mirror has them (BR-079).

```mermaid
stateDiagram-v2
    state "Absent" as Absent
    state "Present - SEC-USR-TYPE = A" as TypeA
    state "Present - SEC-USR-TYPE = U" as TypeU
    state "Present - SEC-USR-TYPE other" as TypeX
    [*] --> Absent : DUSRSECJ STEP02 DELETE and DEFINE CLUSTER
    Absent --> TypeA : DUSRSECJ STEP03 REPRO seed ADMIN001..ADMIN005
    Absent --> TypeU : DUSRSECJ STEP03 REPRO seed USER0001..USER0005
    Absent --> TypeA : COUSR01C WRITE-USER-SEC-FILE - out of scope
    Absent --> TypeU : COUSR01C WRITE-USER-SEC-FILE - out of scope
    Absent --> TypeX : COUSR01C WRITE-USER-SEC-FILE - type only checked non-blank - unobserved
    TypeA --> TypeU : COUSR02C UPDATE-USER-SEC-FILE REWRITE - out of scope
    TypeU --> TypeA : COUSR02C UPDATE-USER-SEC-FILE REWRITE - out of scope
    TypeA --> Absent : COUSR03C DELETE-USER-SEC-FILE - out of scope
    TypeU --> Absent : COUSR03C DELETE-USER-SEC-FILE - out of scope
    TypeA --> Absent : DUSRSECJ rerun - reset to seed
    TypeU --> Absent : DUSRSECJ rerun - reset to seed
    TypeA --> TypeA : COSGN00C READ-USER-SEC-FILE - read only
    TypeU --> TypeU : COSGN00C READ-USER-SEC-FILE - read only
    TypeX --> TypeX : COSGN00C READ-USER-SEC-FILE - routed as standard user
```

| From | To | Trigger (program / paragraph) | Confidence | Anchors | Notes |
|---|---|---|---|---|---|
| `[*]` | Absent | `DUSRSECJ STEP02` `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, `SET MAXCC = 0`, `DEFINE CLUSTER ... KEYS(8,0) RECORDSIZE(80,80) REUSE` (BR-083) | ● | [app/jcl/DUSRSECJ.jcl:62-73] | |
| Absent | `A` / `U` | `DUSRSECJ STEP03` `REPRO INFILE(IN) OUTFILE(OUT)` of the ten in-stream seed records (BR-082) | ● | [app/jcl/DUSRSECJ.jcl:80-87] [app/jcl/DUSRSECJ.jcl:35-44] | Five `A`, five `U`, all `PASSWORD`. |
| `A` / `U` | Absent | `DUSRSECJ` rerun: the DELETE step wipes users created online (BR-083) | ● | [app/jcl/DUSRSECJ.jcl:62-63] | One-time seed vs reset procedure ○. |
| Absent | `A` / `U` / other | `COUSR01C` (user-administration, out of scope): `MOVE USRTYPEI OF COUSR1AI TO SEC-USR-TYPE`, `WRITE-USER-SEC-FILE` `EXEC CICS WRITE DATASET(WS-USRSEC-FILE)` | ◐ (spans read; program not) | [app/cbl/COUSR01C.cbl:154-159] [app/cbl/COUSR01C.cbl:240-247] | The only test on the type in the span read is `SPACES OR LOW-VALUES` [app/cbl/COUSR01C.cbl:142-147]; a value outside `A`/`U` therefore appears storable (`TypeX`, ○ unobserved at runtime). |
| `A` | `U` (and `U` -> `A`) | `COUSR02C` (out of scope): `IF USRTYPEI OF COUSR2AI NOT = SEC-USR-TYPE MOVE USRTYPEI ... TO SEC-USR-TYPE`, then `UPDATE-USER-SEC-FILE` `EXEC CICS REWRITE` | ◐ | [app/cbl/COUSR02C.cbl:231-233] [app/cbl/COUSR02C.cbl:360-365] | Takes effect at the user's next sign-on only (BR-077). |
| `A` / `U` | Absent | `COUSR03C` (out of scope): `DELETE-USER-SEC-FILE` `EXEC CICS DELETE DATASET(WS-USRSEC-FILE)` | ◐ | [app/cbl/COUSR03C.cbl:307-310] | A signed-on user whose record is deleted keeps its commarea privilege until sign-off (BR-077). |
| any present | same | `COSGN00C READ-USER-SEC-FILE`: non-`UPDATE` `EXEC CICS READ`; no write-back, no counter, no last-logon (BR-064, BR-073) | ● | [app/cbl/COSGN00C.cbl:209-219] [app/cbl/COSGN00C.cbl:72-257] | `TypeX` is routed to `COMEN01C` as a standard user (BR-069) [app/cbl/COSGN00C.cbl:230-240]. |

---

## 5. CICS session / commarea (`CARDDEMO-COMMAREA`, `app/cpy/COCOM01Y.cpy`)

Persistence: not a file - the commarea is carried by CICS between tasks of the pseudo-conversation via `EXEC CICS RETURN TRANSID(...) COMMAREA(...)` and by `XCTL ... COMMAREA(...)` between programs ● [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COMEN01C.cbl:107-110]. It has no `VALUE` clauses ● [app/cpy/COCOM01Y.cpy:19-44].
State fields: `CDEMO-USER-TYPE PIC X(01)` with `88 CDEMO-USRTYP-ADMIN VALUE 'A'`, `88 CDEMO-USRTYP-USER VALUE 'U'` ● [app/cpy/COCOM01Y.cpy:26-28]; `CDEMO-PGM-CONTEXT PIC 9(01)` with `88 CDEMO-PGM-ENTER VALUE 0`, `88 CDEMO-PGM-REENTER VALUE 1` ● [app/cpy/COCOM01Y.cpy:29-31]; `CDEMO-USER-ID PIC X(08)` ● [app/cpy/COCOM01Y.cpy:25]; plus `EIBCALEN = 0` as the "no session" state.

```mermaid
stateDiagram-v2
    state "No session - EIBCALEN = 0" as None
    state "Sign-on pending - commarea returned by CC00, USER-TYPE undefined, USER-ID = attempted id" as Pending
    state "Signed on admin - USER-TYPE = A, PGM-CONTEXT = 0" as Admin
    state "Signed on user - USER-TYPE not A, PGM-CONTEXT = 0" as User
    state "In menu - PGM-CONTEXT = 1" as Menu
    state "Direct entry as user - USER-TYPE forced to U by target program" as Direct
    state "Ended - RETURN without TRANSID" as Ended
    [*] --> None
    None --> Pending : COSGN00C MAIN-PARA sends COSGN0A, RETURN TRANSID CC00
    Pending --> Pending : COSGN00C rejected ENTER or invalid key
    Pending --> Ended : COSGN00C PF3 SEND TEXT then RETURN
    Pending --> Admin : COSGN00C READ-USER-SEC-FILE match and SEC-USR-TYPE = A, XCTL COADM01C
    Pending --> User : COSGN00C READ-USER-SEC-FILE match and SEC-USR-TYPE not A, XCTL COMEN01C
    Admin --> Menu : COADM01C MAIN-PARA SET CDEMO-PGM-REENTER
    User --> Menu : COMEN01C MAIN-PARA SET CDEMO-PGM-REENTER
    Menu --> Menu : COMEN01C or COADM01C PROCESS-ENTER-KEY XCTL to option with PGM-CONTEXT 0, type unchanged
    Menu --> None : COMEN01C or COADM01C PF3 RETURN-TO-SIGNON-SCREEN XCTL without COMMAREA
    None --> None : COMEN01C or COADM01C entered with EIBCALEN = 0, XCTL COSGN00C
    None --> Direct : COACTUPC or COCRDLIC entered with EIBCALEN = 0 - out of scope
    Ended --> [*]
```

| From | To | Trigger (program / paragraph) | Confidence | Anchors | Notes |
|---|---|---|---|---|---|
| None | Pending | `COSGN00C MAIN-PARA`: `EIBCALEN = 0` -> blank map, `RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)` (BR-058) | ● | [app/cbl/COSGN00C.cbl:80-83] [app/cbl/COSGN00C.cbl:98-102] | Commarea content undefined on this leg (no `INITIALIZE`). |
| Pending | Pending | Rejected ENTER (blank id/password, user not found, wrong password, file error) or invalid AID; `CDEMO-USER-ID` already holds the attempted id (BR-059, BR-061, BR-062, BR-065, BR-066, BR-067, BR-070) | ● | [app/cbl/COSGN00C.cbl:117-130] [app/cbl/COSGN00C.cbl:132-134] [app/cbl/COSGN00C.cbl:241-256] | No attempt counter: the loop is unbounded (BR-073). |
| Pending | Ended | PF3: `SEND TEXT ... ERASE FREEKB`, `EXEC CICS RETURN` with no `TRANSID` (BR-060) | ● | [app/cbl/COSGN00C.cbl:88-90] [app/cbl/COSGN00C.cbl:162-172] | |
| Pending | Admin | Password match and `CDEMO-USRTYP-ADMIN`: five fields set, `XCTL PROGRAM('COADM01C') COMMAREA(...)` (BR-068, BR-069) | ● | [app/cbl/COSGN00C.cbl:224-234] | |
| Pending | User | Password match and any other `SEC-USR-TYPE`: `XCTL PROGRAM('COMEN01C')` (BR-069) | ● | [app/cbl/COSGN00C.cbl:224-228] [app/cbl/COSGN00C.cbl:235-239] | Blank/unknown type lands here (anomaly candidate). |
| Admin / User | Menu | `COADM01C` / `COMEN01C MAIN-PARA`: `MOVE DFHCOMMAREA(1:EIBCALEN) TO CARDDEMO-COMMAREA`, `IF NOT CDEMO-PGM-REENTER SET CDEMO-PGM-REENTER TO TRUE`, send menu (BR-076, BR-078) | ● (spans of out-of-scope units) | [app/cbl/COADM01C.cbl:90-94] [app/cbl/COMEN01C.cbl:86-90] | Only `EIBCALEN > 0` is checked; the type is not re-derived (BR-077). |
| Menu | Menu | Option selected: `MOVE ZEROS TO CDEMO-PGM-CONTEXT`, `XCTL PROGRAM(option) COMMAREA(...)`; `CDEMO-USER-TYPE` carried unchanged | ● (spans) | [app/cbl/COMEN01C.cbl:177-187] [app/cbl/COADM01C.cbl:140-148] | The target program's own re-entry cycle is out of scope. |
| Menu | None | PF3 on either menu: `MOVE 'COSGN00C' TO CDEMO-TO-PROGRAM`, `RETURN-TO-SIGNON-SCREEN` `XCTL PROGRAM(CDEMO-TO-PROGRAM)` with no `COMMAREA` (BR-075) | ● (spans) | [app/cbl/COMEN01C.cbl:96-98] [app/cbl/COMEN01C.cbl:196-203] [app/cbl/COADM01C.cbl:100-102] [app/cbl/COADM01C.cbl:163-170] | Sign-off = dropping the commarea; nothing invalidated server-side. |
| None | None | Menu transaction started with `EIBCALEN = 0` -> `XCTL COSGN00C` | ● (spans) | [app/cbl/COMEN01C.cbl:82-84] [app/cbl/COADM01C.cbl:86-88] | Typing `CM00`/`CA00` at a terminal is bounced to sign-on. |
| None | Direct | `COACTUPC` (`CAUP`) and `COCRDLIC` (`CCLI`) entered with `EIBCALEN = 0`: `SET CDEMO-USRTYP-USER TO TRUE`, `SET CDEMO-PGM-ENTER TO TRUE`, proceed | ◐ (spans of out-of-scope units; grep shows the same statement in `COACTVWC`, `COCRDSLC`, `COCRDUPC`) | [app/cbl/COACTUPC.cbl:937-951] [app/cbl/COCRDLIC.cbl:315-321] [app/cbl/COACTVWC.cbl:344] [app/cbl/COCRDSLC.cbl:326] [app/cbl/COCRDUPC.cbl:464] | A "signed-on user" session is fabricated without any `USRSEC` read - see `permissions.md` flag (ii). |

---

## 6. Entities considered and rejected

| Entity (copybook) | Why no machine |
|---|---|
| Card `CARD-RECORD` (`app/cpy/CVACT02Y.cpy`), field `CARD-ACTIVE-STATUS PIC X(01)` ● [app/cpy/CVACT02Y.cpy:10] | Persisted status exists, but NO excavated program reads or writes the card master: `CBTRN02C` does not open `CARDFILE` ● [app/cbl/CBTRN02C.cbl:28-61]; `CBACT04C` opens only `TCATBALF`, `XREFFILE`, `DISCGRP`, `ACCTFILE`, `TRANSACT` ● [app/cbl/CBACT04C.cbl:182-186]; `CBTRN01C` opens `CARDFILE` but never reads it (BR-057). The only writer found is `COCRDUPC` (card-management, out of scope) with a `Y`/`N` edit and `REWRITE FILE(LIT-CARDFILENAME)` ◐ [app/cbl/COCRDUPC.cbl:195-196] [app/cbl/COCRDUPC.cbl:850-872] [app/cbl/COCRDUPC.cbl:1478]. Its lifecycle is ○ for this scope. |
| Card cross-reference `CARD-XREF-RECORD` (`app/cpy/CVACT03Y.cpy`) | Read-only in both batch programs (by card in posting, by account alternate key in interest) ● [app/cbl/CBTRN02C.cbl:380-392] [app/cbl/CBACT04C.cbl:394-395]; no status field, no mutation. |
| Customer (`app/cpy/CVCUS01Y.cpy`) | Not opened by `CBTRN02C` or `CBACT04C`; `CBTRN01C` opens `CUSTFILE` and never reads it (BR-057). No status field seen by excavated code. |
| Disclosure-group rate `DIS-GROUP-RECORD` (`app/cpy/CVTRA02Y.cpy`) | No state field (no effective date, no status); replaced wholesale by `DISCGRP` DELETE/DEFINE/REPRO (BR-028) ● [app/jcl/DISCGRP.jcl:22-61]; read-only in `CBACT04C` (BR-025). |
| Transaction master record `TRAN-RECORD` as its own entity | Write-once in the excavated scope (no REWRITE/DELETE in either program); its lifecycle is the terminal `Posted` state of machine 2, with the wholesale wipe by `TRANFILE`. |
| Reject record `REJECT-RECORD` | Write-once, terminal state of machine 2; no consumer found (Q-014). |
| Program working-storage flags (`END-OF-FILE`, `WS-FIRST-TIME`, `WS-ERR-FLG`, `WS-VALIDATION-FAIL-REASON` in memory, `WS-CREATE-TRANCAT-REC`) | Not persisted; they drive the machines above but are reset every run/task. |
| `CDEMO-ACCT-STATUS PIC X(01)` in the commarea ● [app/cpy/COCOM01Y.cpy:39] | A runtime copy of `ACCT-ACTIVE-STATUS` written by `COACTUPC` [app/cbl/COACTUPC.cbl:3810] (out of scope); never written by the excavated programs (BR-068). Covered by machine 1a's field, not a separate machine. |
