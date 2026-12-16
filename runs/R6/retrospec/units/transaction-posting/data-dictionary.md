# transaction-posting — data dictionary

Record/structure shapes the unit files own or write. Field names and PIC
clauses are verbatim (including the `ACCT-EXPIRAION-DATE` typo). Anchors are
relative to the repo root.

## `DALYTRAN-RECORD` — daily transaction input record (RECLN 350)
Defined in copybook `CVTRA06Y`, COPY'd into both programs.

| Field | PIC | Anchor |
|---|---|---|
| `DALYTRAN-ID` | `X(16)` | [app/cpy/CVTRA06Y.cpy:5] |
| `DALYTRAN-TYPE-CD` | `X(02)` | [app/cpy/CVTRA06Y.cpy:6] |
| `DALYTRAN-CAT-CD` | `9(04)` | [app/cpy/CVTRA06Y.cpy:7] |
| `DALYTRAN-SOURCE` | `X(10)` | [app/cpy/CVTRA06Y.cpy:8] |
| `DALYTRAN-DESC` | `X(100)` | [app/cpy/CVTRA06Y.cpy:9] |
| `DALYTRAN-AMT` | `S9(09)V99` | [app/cpy/CVTRA06Y.cpy:10] |
| `DALYTRAN-MERCHANT-ID` | `9(09)` | [app/cpy/CVTRA06Y.cpy:11] |
| `DALYTRAN-MERCHANT-NAME` | `X(50)` | [app/cpy/CVTRA06Y.cpy:12] |
| `DALYTRAN-MERCHANT-CITY` | `X(50)` | [app/cpy/CVTRA06Y.cpy:13] |
| `DALYTRAN-MERCHANT-ZIP` | `X(10)` | [app/cpy/CVTRA06Y.cpy:14] |
| `DALYTRAN-CARD-NUM` | `X(16)` | [app/cpy/CVTRA06Y.cpy:15] |
| `DALYTRAN-ORIG-TS` | `X(26)` | [app/cpy/CVTRA06Y.cpy:16] |
| `DALYTRAN-PROC-TS` | `X(26)` | [app/cpy/CVTRA06Y.cpy:17] |
| `FILLER` | `X(20)` | [app/cpy/CVTRA06Y.cpy:18] |

Key: `DALYTRAN-ID` (positions 1–16) — used as the SORT field in COMBTRAN
[app/jcl/COMBTRAN.jcl:28, 30] and as the VSAM record key in
`FD-TRANS-ID`/`FD-TRAN-ID` [app/cbl/CBTRN01C.cbl:68][app/cbl/CBTRN02C.cbl:68]. ●

## `TRAN-RECORD` — posted transaction master record (RECLN 350)
Defined in copybook `CVTRA05Y`; the **output** record written by CBTRN02C to
`TRANSACT-FILE` [app/cbl/CBTRN02C.cbl:564].

| Field | PIC | Anchor |
|---|---|---|
| `TRAN-ID` | `X(16)` | [app/cpy/CVTRA05Y.cpy:5] |
| `TRAN-TYPE-CD` | `X(02)` | [app/cpy/CVTRA05Y.cpy:6] |
| `TRAN-CAT-CD` | `9(04)` | [app/cpy/CVTRA05Y.cpy:7] |
| `TRAN-SOURCE` | `X(10)` | [app/cpy/CVTRA05Y.cpy:8] |
| `TRAN-DESC` | `X(100)` | [app/cpy/CVTRA05Y.cpy:9] |
| `TRAN-AMT` | `S9(09)V99` | [app/cpy/CVTRA05Y.cpy:10] |
| `TRAN-MERCHANT-ID` | `9(09)` | [app/cpy/CVTRA05Y.cpy:11] |
| `TRAN-MERCHANT-NAME` | `X(50)` | [app/cpy/CVTRA05Y.cpy:12] |
| `TRAN-MERCHANT-CITY` | `X(50)` | [app/cpy/CVTRA05Y.cpy:13] |
| `TRAN-MERCHANT-ZIP` | `X(10)` | [app/cpy/CVTRA05Y.cpy:14] |
| `TRAN-CARD-NUM` | `X(16)` | [app/cpy/CVTRA05Y.cpy:15] |
| `TRAN-ORIG-TS` | `X(26)` | [app/cpy/CVTRA05Y.cpy:16] |
| `TRAN-PROC-TS` | `X(26)` | [app/cpy/CVTRA05Y.cpy:17] |
| `FILLER` | `X(20)` | [app/cpy/CVTRA05Y.cpy:18] |

Key: `TRAN-ID` (positions 1–16, matches VSAM `KEYS(16 0)` declared on the
base cluster [app/jcl/TRANFILE.jcl:53]). ●
Alternate-index key: `TRAN-PROC-TS` at record offset 304, length 26 —
matches the AIX `KEYS(26 304)` declared in TRANFILE/TRANIDX [app/jcl/TRANFILE.jcl:84][app/jcl/TRANIDX.jcl:27]
(`TRAN-PROC-TS` begins at byte offset 304: 16+2+4+10+100+11+9+50+50+10+16+26 = 304). ● (offset computed from the layout above)

## `FD-TRAN-RECORD` — program-local FD wrapper for DALYTRAN-FILE
[app/cbl/CBTRN01C.cbl:66-69][app/cbl/CBTRN02C.cbl:66-69].
`FD-TRAN-ID PIC X(16)` + `FD-CUST-DATA PIC X(334)` → 350 = RECLN
[app/cpy/CVTRA06Y.cpy]. ●

## `FD-CUSTFILE-REC` (01C only)
[app/cbl/CBTRN01C.cbl:71-74].
`FD-CUST-ID PIC 9(09)` + `FD-CUST-DATA PIC X(491)` → 500. ●
(Opened INPUT in 01C [app/cbl/CBTRN01C.cbl:271-287]; never read in the
main loop — see analysis anomaly note. ◐)

## `FD-XREFFILE-REC`
[app/cbl/CBTRN01C.cbl:76-79][app/cbl/CBTRN02C.cbl:76-79].
`FD-XREF-CARD-NUM PIC X(16)` + `FD-XREF-DATA PIC X(34)` → 50 (matches
`CARD-XREF-RECORD` RECLN 50 [app/cpy/CVACT03Y.cpy]). ●

## `FD-CARDFILE-REC` (01C only)
[app/cbl/CBTRN01C.cbl:81-84].
`FD-CARD-NUM PIC X(16)` + `FD-CARD-DATA PIC X(134)` → 150. ●

## `FD-ACCTFILE-REC`
[app/cbl/CBTRN01C.cbl:86-89][app/cbl/CBTRN02C.cbl:86-89].
`FD-ACCT-ID PIC 9(11)` + `FD-ACCT-DATA PIC X(289)` → 300 (matches
`ACCOUNT-RECORD` RECLN 300 [app/cpy/CVACT01Y.cpy]). ●

## `FD-TRANFILE-REC`
[app/cbl/CBTRN01C.cbl:91-94][app/cbl/CBTRN02C.cbl:71-74].
`FD-TRANS-ID PIC X(16)` + `FD-ACCT-DATA PIC X(334)` → 350 (matches
`TRAN-RECORD` RECLN 350 [app/cpy/CVTRA05Y.cpy]). ●

## `ACCOUNT-RECORD` — account master (RECLN 300)
Defined in copybook `CVACT01Y`, COPY'd into 01C and 02C; read in 1500-B and
REWRITE-ten in 2800 [app/cbl/CBTRN02C.cbl:395, 554].

| Field | PIC | Anchor |
|---|---|---|
| `ACCT-ID` | `9(11)` | [app/cpy/CVACT01Y.cpy:5] |
| `ACCT-ACTIVE-STATUS` | `X(01)` | [app/cpy/CVACT01Y.cpy:6] |
| `ACCT-CURR-BAL` | `S9(10)V99` | [app/cpy/CVACT01Y.cpy:7] |
| `ACCT-CREDIT-LIMIT` | `S9(10)V99` | [app/cpy/CVACT01Y.cpy:8] |
| `ACCT-CASH-CREDIT-LIMIT` | `S9(10)V99` | [app/cpy/CVACT01Y.cpy:9] |
| `ACCT-OPEN-DATE` | `X(10)` | [app/cpy/CVACT01Y.cpy:10] |
| `ACCT-EXPIRAION-DATE` | `X(10)` (verbatim typo) | [app/cpy/CVACT01Y.cpy:11] |
| `ACCT-REISSUE-DATE` | `X(10)` | [app/cpy/CVACT01Y.cpy:12] |
| `ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | [app/cpy/CVACT01Y.cpy:13] |
| `ACCT-CURR-CYC-DEBIT` | `S9(10)V99` | [app/cpy/CVACT01Y.cpy:14] |
| `ACCT-ADDR-ZIP` | `X(10)` | [app/cpy/CVACT01Y.cpy:15] |
| `ACCT-GROUP-ID` | `X(10)` | [app/cpy/CVACT01Y.cpy:16] |
| `FILLER` | `X(178)` | [app/cpy/CVACT01Y.cpy:17] |

Key: `ACCT-ID` (positions 1–11) — used as `FD-ACCT-ID` [app/cbl/CBTRN01C.cbl:55]
[app/cbl/CBTRN02C.cbl:54] and `FD-TRANCAT-ACCT-ID`
[app/cbl/CBTRN02C.cbl:469]. ●

## `CARD-XREF-RECORD` — card↔customer↔account cross-reference (RECLN 50)
Defined in copybook `CVACT03Y`.

| Field | PIC | Anchor |
|---|---|---|
| `XREF-CARD-NUM` | `X(16)` | [app/cpy/CVACT03Y.cpy:5] |
| `XREF-CUST-ID` | `9(09)` | [app/cpy/CVACT03Y.cpy:6] |
| `XREF-ACCT-ID` | `9(11)` | [app/cpy/CVACT03Y.cpy:7] |
| `FILLER` | `X(14)` | [app/cpy/CVACT03Y.cpy:8] |

Key: `XREF-CARD-NUM` (primary, `FD-XREF-CARD-NUM`) [app/cbl/CBTRN01C.cbl:43]
[app/cbl/CBTRN02C.cbl:43]. ●
`XREF-ACCT-ID` is what the posting loop uses to derive the account —
moved into `FD-ACCT-ID` [app/cbl/CBTRN02C.cbl:394]. ●

## `TRAN-CAT-BAL-RECORD` — category-balance record (RECLN 50)
Defined in copybook `CVTRA01Y`; read/written by 2700
[app/cbl/CBTRN02C.cbl:474-528].

| Field | PIC | Anchor |
|---|---|---|
| `TRAN-CAT-KEY` (group) | — | [app/cpy/CVTRA01Y.cpy:5] |
| `TRANCAT-ACCT-ID` | `9(11)` | [app/cpy/CVTRA01Y.cpy:6] |
| `TRANCAT-TYPE-CD` | `X(02)` | [app/cpy/CVTRA01Y.cpy:7] |
| `TRANCAT-CD` | `9(04)` | [app/cpy/CVTRA01Y.cpy:8] |
| `TRAN-CAT-BAL` | `S9(09)V99` | [app/cpy/CVTRA01Y.cpy:9] |
| `FILLER` | `X(22)` | [app/cpy/CVTRA01Y.cpy:10] |

Key: composite `TRANCAT-ACCT-ID` + `TRANCAT-TYPE-CD` + `TRANCAT-CD` —
exposed in the program as `FD-TRAN-CAT-KEY` / `FD-TRANCAT-ACCT-ID` /
`FD-TRANCAT-TYPE-CD` / `FD-TRANCAT-CD` [app/cbl/CBTRN02C.cbl:92-97]
[app/cbl/CBTRN02C.cbl:469-471]. ●

## `FD-REJS-RECORD` / `REJECT-RECORD` — daily rejects record
Program-local: `FD-REJS-RECORD` = `FD-REJECT-RECORD PIC X(350)` +
`FD-VALIDATION-TRAILER PIC X(80)` [app/cbl/CBTRN02C.cbl:81-84].
Working-area `REJECT-RECORD` = `REJECT-TRAN-DATA PIC X(350)` +
`VALIDATION-TRAILER PIC X(80)` [app/cbl/CBTRN02C.cbl:176-178].
Total **430** bytes → matches JCL `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)`
[app/jcl/POSTTRAN.jcl:36]. ●
`WS-VALIDATION-TRAILER` breakdown: `WS-VALIDATION-FAIL-REASON PIC 9(04)` +
`WS-VALIDATION-FAIL-REASON-DESC PIC X(76)` [app/cbl/CBTRN02C.cbl:180-182].
Known reason codes set: 100 (invalid card), 101 (account not found),
102 (over-limit), 103 (post-expiration), 109 (rewrite miss)
[app/cbl/CBTRN02C.cbl:385, 397, 410, 417, 556]. ●

## `COBOL-TS` / `DB2-FORMAT-TS` — timestamp working storage
`COBOL-TS` subfields `COB-YYYY/MM/DD/HH/MIN/SS/MIL/REST`
[app/cbl/CBTRN02C.cbl:150-158].
`DB2-FORMAT-TS PIC X(26)` and FILLER-redef `DB2-YYYY`, `DB2-STREEP-1..3`,
`DB2-MM`, `DB2-DD`, `DB2-HH`, `DB2-DOT-1..3`, `DB2-MIN`, `DB2-SS`,
`DB2-MIL`, `DB2-REST` [app/cbl/CBTRN02C.cbl:159-174]. ●

## Datasets / VSAM touched by the unit's JCL
- `AWS.M2.CARDDEMO.DALYTRAN.PS` — flat-file daily feed (SORTIN-like input;
  also source for the master's initial REPRO)
  [app/jcl/POSTTRAN.jcl:31][app/jcl/TRANFILE.jcl:70]. ●
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — transaction master (base cluster),
  `KEYS(16 0)`, `RECORDSIZE(350 350)`, `CYLINDERS(1 5)`, `ERASE`
  [app/jcl/TRANFILE.jcl:49-58]. ●
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` — alternate index on `TRAN-PROC-TS`,
  `KEYS(26 304)`, `NONUNIQUEKEY` [app/jcl/TRANFILE.jcl:82-91]
  [app/jcl/TRANIDX.jcl:25-34]. ●
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` — path for the AIX
  [app/jcl/TRANFILE.jcl:99-101][app/jcl/TRANIDX.jcl:42-44]. ●
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` — GDG output from COMBTRAN sort
  (merged `TRANSACT.BKUP(0)` + `SYSTRAN(0)`) [app/jcl/COMBTRAN.jcl:24, 26, 37]. ●
- `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` — backup feed input to COMBTRAN
  [app/jcl/COMBTRAN.jcl:24]. ●
- `AWS.M2.CARDDEMO.SYSTRAN(0)` — system-generated feed input to COMBTRAN
  [app/jcl/COMBTRAN.jcl:26]. ●
- `AWS.M2.CARDDEMO.DALYREJS` GDG (`LIMIT(5) SCRATCH`); new generation
  `AWS.M2.CARDDEMO.DALYREJS(+1)` is the OUTPUT DD of POSTTRAN
  [app/jcl/DALYREJS.jcl:24-28][app/jcl/POSTTRAN.jcl:34-38]. ●
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — XREF master read by both COBOL
  programs [app/jcl/POSTTRAN.jcl:33]. ●
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master read+written
  [app/jcl/POSTTRAN.jcl:40]. ●
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — category balances read+written
  [app/jcl/POSTTRAN.jcl:42]. ●
- `AWS.M2.CARDDEMO.LOADLIB` — COBOL load library for STEP15
  [app/jcl/POSTTRAN.jcl:25]. ●
- `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — initial seed data for the master
  (input to the `REPRO` in TRANFILE) [app/jcl/TRANFILE.jcl:70]. ●
- CICS regions: `CICSAWSA` — used by the `CEMT SET FIL(TRANSACT|CXACAIX)`
  close/open commands bracketing the IDCAMS re-build
  [app/jcl/TRANFILE.jcl:26-27, 120-121]. ●
