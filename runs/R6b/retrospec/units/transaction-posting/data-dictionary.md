# transaction-posting — data dictionary

Every record/structure this unit's files OWN or WRITE, plus the FD-level physical
shapes the two programs declare. Verbatim names and PICs.

## 1. `DALYTRAN-RECORD` — daily transaction input (RECLN = 350)

Defined in `CVTRA06Y` and COPYed by both programs.
Owner: read by CBTRN02C (CBTRN01C) from `AWS.M2.CARDDEMO.DALYTRAN.PS` [app/jcl/POSTTRAN.jcl:30-31].

| field | PIC (verbatim) | offset (1-based) | bytes |
|---|---|---|---|
| `DALYTRAN-ID` | `X(16)` | 1–16 | 16 |
| `DALYTRAN-TYPE-CD` | `X(02)` | 17–18 | 2 |
| `DALYTRAN-CAT-CD` | `9(04)` | 19–22 | 4 |
| `DALYTRAN-SOURCE` | `X(10)` | 23–32 | 10 |
| `DALYTRAN-DESC` | `X(100)` | 33–132 | 100 |
| `DALYTRAN-AMT` | `S9(09)V99` | 133–143 | 11 |
| `DALYTRAN-MERCHANT-ID` | `9(09)` | 144–152 | 9 |
| `DALYTRAN-MERCHANT-NAME` | `X(50)` | 153–202 | 50 |
| `DALYTRAN-MERCHANT-CITY` | `X(50)` | 203–252 | 50 |
| `DALYTRAN-MERCHANT-ZIP` | `X(10)` | 253–262 | 10 |
| `DALYTRAN-CARD-NUM` | `X(16)` | 263–278 | 16 |
| `DALYTRAN-ORIG-TS` | `X(26)` | 279–304 | 26 |
| `DALYTRAN-PROC-TS` | `X(26)` | 305–330 | 26 |
| `FILLER` | `X(20)` | 331–350 | 20 |

Anchors: [app/cpy/CVTRA06Y.cpy:4-18].

Key notes:
- `DALYTRAN-AMT` signed decimal, 2 decimals — the amount that drives every balance computation [app/cpy/CVTRA06Y.cpy:10].
- `DALYTRAN-TYPE-CD` + `DALYTRAN-CAT-CD` are the transaction-type / transaction-category codes; together with `XREF-ACCT-ID` they form the TCATBAL key (see §5) [app/cbl/CBTRN02C.cbl:469-471].
- `DALYTRAN-ORIG-TS` first 10 bytes (YYYY-MM-DD) used in the expiry check [app/cbl/CBTRN02C.cbl:414].
- `DALYTRAN-CARD-NUM` is the XREF lookup key [app/cbl/CBTRN02C.cbl:382].

## 2. `TRAN-RECORD` — posted transaction / transaction master (RECLN = 350)

Defined in `CVTRA05Y`; written by CBTRN02C into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:28-29].

| field | PIC (verbatim) | offset (1-based) | bytes |
|---|---|---|---|
| `TRAN-ID` | `X(16)` | 1–16 | 16 |
| `TRAN-TYPE-CD` | `X(02)` | 17–18 | 2 |
| `TRAN-CAT-CD` | `9(04)` | 19–22 | 4 |
| `TRAN-SOURCE` | `X(10)` | 23–32 | 10 |
| `TRAN-DESC` | `X(100)` | 33–132 | 100 |
| `TRAN-AMT` | `S9(09)V99` | 133–143 | 11 |
| `TRAN-MERCHANT-ID` | `9(09)` | 144–152 | 9 |
| `TRAN-MERCHANT-NAME` | `X(50)` | 153–202 | 50 |
| `TRAN-MERCHANT-CITY` | `X(50)` | 203–252 | 50 |
| `TRAN-MERCHANT-ZIP` | `X(10)` | 253–262 | 10 |
| `TRAN-CARD-NUM` | `X(16)` | 263–278 | 16 |
| `TRAN-ORIG-TS` | `X(26)` | 279–304 | 26 |
| `TRAN-PROC-TS` | `X(26)` | 305–330 | 26 |
| `FILLER` | `X(20)` | 331–350 | 20 |

Anchors: [app/cpy/CVTRA05Y.cpy:4-18].

Key notes:
- **Primary key** `TRAN-ID` (16 bytes) — VSAM `KEYS(16 0)` [app/jcl/TRANFILE.jcl:53], matches COBOL `FD-TRANS-ID PIC X(16)` [app/cbl/CBTRN02C.cbl:73].
- **AIX key** `TRAN-PROC-TS` (26 bytes at rel. offset 305) — `KEYS(26 304) NONUNIQUEKEY` [app/jcl/TRANFILE.jcl:83-85], [app/jcl/TRANIDX.jcl:27].
- `TRAN-PROC-TS` is overwritten at post-time with the CURRENT-DATE-derived DB2 timestamp [app/cbl/CBTRN02C.cbl:437-438].
- `TRAN-AMT` signed decimal (same convention as `DALYTRAN-AMT`) [app/cpy/CVTRA05Y.cpy:10].

## 3. `FD-REJS-RECORD` — daily rejects (RECLN = 430)

Declared in CBTRN02C FD section [app/cbl/CBTRN02C.cbl:81-84]:
| field | PIC | offset |
|---|---|---|
| `FD-REJECT-RECORD` | `X(350)` | 1–350 |
| `FD-VALIDATION-TRAILER` | `X(80)` | 351–430 |

The 350-byte half is the verbatim `DALYTRAN-RECORD` copied by `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA` [app/cbl/CBTRN02C.cbl:447]. Post-structure `REJECT-RECORD` is the same shape (`REJECT-TRAN-DATA PIC X(350)` + `VALIDATION-TRAILER PIC X(80)`) [app/cbl/CBTRN02C.cbl:176-178].
Written to `AWS.M2.CARDDEMO.DALYREJS(+1)` `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)` [app/jcl/POSTTRAN.jcl:34-38]; GDG `AWS.M2.CARDDEMO.DALYREJS` LIMIT(5) SCRATCH defined in DALYREJS.jcl [app/jcl/DALYREJS.jcl:24-28].

### `WS-VALIDATION-TRAILER` — reject trailer (80 bytes)
Work-structure [app/cbl/CBTRN02C.cbl:180-182]:
| field | PIC | offset |
|---|---|---|
| `WS-VALIDATION-FAIL-REASON` | `9(04)` | 1–4 |
| `WS-VALIDATION-FAIL-REASON-DESC` | `X(76)` | 5–80 |

### Validation fail-reason codes (reject codes)
| code | desc (verbatim) | anchor |
|---|---|---|
| `100` | `INVALID CARD NUMBER FOUND` | [app/cbl/CBTRN02C.cbl:385-387] |
| `101` | `ACCOUNT RECORD NOT FOUND` | [app/cbl/CBTRN02C.cbl:397-399] |
| `102` | `OVERLIMIT TRANSACTION` | [app/cbl/CBTRN02C.cbl:410-412] |
| `103` | `TRANSACTION RECEIVED AFTER ACCT EXPIRATION` | [app/cbl/CBTRN02C.cbl:417-419] |
| `109` | `ACCOUNT RECORD NOT FOUND` | [app/cbl/CBTRN02C.cbl:556-558] |
| `0` (unset) | (validation passed — no reject written) | [app/cbl/CBTRN02C.cbl:208], [app/cbl/CBTRN02C.cbl:211] |

## 4. Account record (as consumed by CBTRN02C)

Physically declared in CBTRN02C FD [app/cbl/CBTRN02C.cbl:86-89]:
| field | PIC | offset |
|---|---|---|
| `FD-ACCT-ID` | `9(11)` | 1–11 |
| `FD-ACCT-DATA` | `X(289)` | 12–300 |

The logical account fields used by CBTRN02C (via COPY, not in this packet):
- `ACCT-CURR-BAL` — current balance; `ADD DALYTRAN-AMT TO ACCT-CURR-BAL` [app/cbl/CBTRN02C.cbl:547].
- `ACCT-CURR-CYC-CREDIT` — current-cycle credit accumulator; credited when `DALYTRAN-AMT >= 0` [app/cbl/CBTRN02C.cbl:548-549].
- `ACCT-CURR-CYC-DEBIT` — current-cycle debit accumulator; debited when `DALYTRAN-AMT < 0` [app/cbl/CBTRN02C.cbl:550-551].
- `ACCT-CREDIT-LIMIT` — credit limit; compared against `WS-TEMP-BAL` [app/cbl/CBTRN02C.cbl:407].
- `ACCT-EXPIRAION-DATE` — account/card expiration date (note the source misspelling `EXPIRAION`); compared against `DALYTRAN-ORIG-TS (1:10)` [app/cbl/CBTRN02C.cbl:414].
Key is `FD-ACCT-ID PIC 9(11)` [app/cbl/CBTRN02C.cbl:88].

## 5. `TRAN-CAT-BAL-RECORD` (FD-TRAN-CAT-BAL-RECORD) — transaction-category balance (RECLN = 50)

Declared in CBTRN02C FD [app/cbl/CBTRN02C.cbl:91-97]:
| field | PIC | offset |
|---|---|---|
| `FD-TRAN-CAT-KEY.FD-TRANCAT-ACCT-ID` | `9(11)` | 1–11 |
| `FD-TRAN-CAT-KEY.FD-TRANCAT-TYPE-CD` | `X(02)` | 12–13 |
| `FD-TRAN-CAT-KEY.FD-TRANCAT-CD` | `9(04)` | 14–17 |
| `FD-FD-TRAN-CAT-DATA` | `X(33)` | 18–50 |

Composite key = `(ACCT-ID 11d, TYPE-CD 2d, CAT-CD 4d)` = 17 bytes [app/cbl/CBTRN02C.cbl:93-96], [app/cbl/CBTRN02C.cbl:469-471].
Written/rewritten by CBTRN02C:
- `2700-A-CREATE-TCATBAL-REC`: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` after `INITIALIZE` [app/cbl/CBTRN02C.cbl:504-508], `WRITE` [app/cbl/CBTRN02C.cbl:510].
- `2700-B-UPDATE-TCATBAL-REC`: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `REWRITE` [app/cbl/CBTRN02C.cbl:527-528].
The balance field `TRAN-CAT-BAL` sits inside the 33-byte opaque half `FD-FD-TRAN-CAT-DATA` [app/cbl/CBTRN02C.cbl:97]; its concrete PIC/type is declared outside this unit's packet, so from these 9 files it is an opaque 33-byte area. ○ (type and exact offset are a human-resolvable question — see questions.md)

## 6. XREF record (as consumed)

Physically declared [app/cbl/CBTRN02C.cbl:76-79], [app/cbl/CBTRN01C.cbl:76-79]:
| field | PIC | offset |
|---|---|---|
| `FD-XREF-CARD-NUM` | `X(16)` | 1–16 |
| `FD-XREF-DATA` | `X(34)` | 17–50 |

Logical fields (via COPY, not in this packet): `XREF-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID` (used by CBTRN01C at [app/cbl/CBTRN01C.cbl:236-238]), `XREF-ACCT-ID` used by CBTRN02C as account source [app/cbl/CBTRN02C.cbl:394] and as TCATBAL key component [app/cbl/CBTRN02C.cbl:469].
Key is `FD-XREF-CARD-NUM PIC X(16)` [app/cbl/CBTRN02C.cbl:78].

## 7. Customer / card records (CBTRN01C only)

CBTRN01C declares [app/cbl/CBTRN01C.cbl:71-84]:
| FD | first field (PIC) | second field (PIC) |
|---|---|---|
| `CUSTOMER-FILE` | `FD-CUST-ID PIC 9(09)` (9) | `FD-CUST-DATA PIC X(491)` (491) |
| `CARD-FILE` | `FD-CARD-NUM PIC X(16)` (16) | `FD-CARD-DATA PIC X(134)` (134) |

Neither file is read in any CBTRN01C paragraph [app/cbl/CBTRN01C.cbl:155-197]. (See analysis.md.)

## 8. File / dataset names touched by the unit

| name | kind | role | anchor |
|---|---|---|---|
| `AWS.M2.CARDDEMO.DALYTRAN.PS` | flat (PS) | daily-trans input to POSTTRAN | [app/jcl/POSTTRAN.jcl:31] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (+`.DATA`,`.INDEX`) | VSAM KSDS | transaction master | [app/jcl/TRANFILE.jcl:49-62] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` (+`.DATA`,`.INDEX`,`.PATH`) | VSAM AIX | non-unique index on PROC-TS | [app/jcl/TRANFILE.jcl:82-92], [app/jcl/TRANIDX.jcl:25-45] |
| `AWS.M2.CARDDEMO.DALYREJS` (+`(+1)`) | GDG (LIMIT 5, SCRATCH) | daily rejects, LRECL 430 | [app/jcl/DALYREJS.jcl:24-28], [app/jcl/POSTTRAN.jcl:34-38] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | VSAM KSDS | card→account xref (read-only in this unit) | [app/jcl/POSTTRAN.jcl:33] |
| `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | VSAM KSDS | account master (read-rewrite) | [app/jcl/POSTTRAN.jcl:40] |
| `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | VSAM KSDS | transaction-category balance (read-write) | [app/jcl/POSTTRAN.jcl:42] |
| `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` | GDG | COMBTRAN SORTIN (prev backup) | [app/jcl/COMBTRAN.jcl:24] |
| `AWS.M2.CARDDEMO.SYSTRAN(0)` | GDG | COMBTRAN SORTIN (system-generated transactions) | [app/jcl/COMBTRAN.jcl:26] |
| `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` | GDG | COMBTRAN SORTOUT → REPRO into master | [app/jcl/COMBTRAN.jcl:37], [app/jcl/COMBTRAN.jcl:44] |
| `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` | flat (PS) | seed data for TRANFILE master build | [app/jcl/TRANFILE.jcl:70] |
| `AWS.M2.CARDDEMO.LOADLIB` | PDS | STEPLIB for CBTRN02C | [app/jcl/POSTTRAN.jcl:25] |
| CICS file `TRANSACT` | CICS file | closed/reopened around master rebuild | [app/jcl/TRANFILE.jcl:26], [app/jcl/TRANFILE.jcl:120] |
| CICS file `CXACAIX` | CICS file | closed/reopened around master rebuild (verbatim `CEMT SET FIL(CXACAIX ) CLO`, note the space inside the parentheses) | [app/jcl/TRANFILE.jcl:27], [app/jcl/TRANFILE.jcl:121] |
