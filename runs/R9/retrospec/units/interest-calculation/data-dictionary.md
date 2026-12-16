# interest-calculation — data dictionary

Records, structures and datasets this unit's packet files **own or write**, with verbatim native notation and anchors. Fields of copybooks outside the packet (`CVACT01Y`, `CVACT03Y`, `CVTRA05Y`) are listed in a cross-unit section — their layouts are ○ here.

## 1. TRAN-CAT-BAL-RECORD — transaction category balance (owned)

Copybook `CVTRA01Y`, header: `Data-structure for transaction category balance (RECLN = 50)` ● [app/cpy/CVTRA01Y.cpy:2-10]. Included by `CBACT04C` at ● [app/cbl/CBACT04C.cbl:97]; filled by `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD` ● [app/cbl/CBACT04C.cbl:326].

| Level | Field | PIC | Bytes | Role | Anchor |
|---|---|---|---|---|---|
| 01 | `TRAN-CAT-BAL-RECORD` | — | 50 | balance of one (account, tran type, tran category) | [app/cpy/CVTRA01Y.cpy:4] |
| 05 | `TRAN-CAT-KEY` | group | 17 | composite key | [app/cpy/CVTRA01Y.cpy:5] |
| 10 | `TRANCAT-ACCT-ID` | `PIC 9(11)` | 11 | account id | [app/cpy/CVTRA01Y.cpy:6] |
| 10 | `TRANCAT-TYPE-CD` | `PIC X(02)` | 2 | transaction type code | [app/cpy/CVTRA01Y.cpy:7] |
| 10 | `TRANCAT-CD` | `PIC 9(04)` | 4 | transaction category code | [app/cpy/CVTRA01Y.cpy:8] |
| 05 | `TRAN-CAT-BAL` | `PIC S9(09)V99` | 11 | balance, dollars.cents, zoned sign | [app/cpy/CVTRA01Y.cpy:9] |
| 05 | `FILLER` | `PIC X(22)` | 22 | padding | [app/cpy/CVTRA01Y.cpy:10] |

Length check: 11+2+4+11+22 = 50 = declared `RECLN = 50` ● [app/cpy/CVTRA01Y.cpy:2]. Key: `TRAN-CAT-KEY` (account, type, category) — same shape as the VSAM primary key `FD-TRAN-CAT-KEY` ● [app/cbl/CBACT04C.cbl:31] [app/cbl/CBACT04C.cbl:63-66].

## 2. DIS-GROUP-RECORD — disclosure group (owned)

Copybook `CVTRA02Y`, header: `Data-structure for disclosure group (RECLN = 50)` ● [app/cpy/CVTRA02Y.cpy:2-10]. Included by `CBACT04C` at ● [app/cbl/CBACT04C.cbl:107]; filled by `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` ● [app/cbl/CBACT04C.cbl:416] [app/cbl/CBACT04C.cbl:444].

| Level | Field | PIC | Bytes | Role | Anchor |
|---|---|---|---|---|---|
| 01 | `DIS-GROUP-RECORD` | — | 50 | rate row for one (group, type, category) | [app/cpy/CVTRA02Y.cpy:4] |
| 05 | `DIS-GROUP-KEY` | group | 16 | composite key | [app/cpy/CVTRA02Y.cpy:5] |
| 10 | `DIS-ACCT-GROUP-ID` | `PIC X(10)` | 10 | account group id (e.g. `DEFAULT   `, `ZEROAPR   `) | [app/cpy/CVTRA02Y.cpy:6] |
| 10 | `DIS-TRAN-TYPE-CD` | `PIC X(02)` | 2 | transaction type code | [app/cpy/CVTRA02Y.cpy:7] |
| 10 | `DIS-TRAN-CAT-CD` | `PIC 9(04)` | 4 | transaction category code | [app/cpy/CVTRA02Y.cpy:8] |
| 05 | `DIS-INT-RATE` | `PIC S9(04)V99` | 6 | annual interest rate, percent (zoned, overpunch sign) | [app/cpy/CVTRA02Y.cpy:9] |
| 05 | `FILLER` | `PIC X(28)` | 28 | padding | [app/cpy/CVTRA02Y.cpy:10] |

Length check: 10+2+4+6+28 = 50 = declared `RECLN = 50` ● [app/cpy/CVTRA02Y.cpy:2]. Key length 16 matches the KSDS definition `KEYS(16 0)` ● [app/jcl/DISCGRP.jcl:40].

## 3. FD records declared in CBACT04C

### 3.1 `FD-TRAN-CAT-BAL-RECORD` — TCATBALF record (input) ● [app/cbl/CBACT04C.cbl:61-67]

- `FD-TRAN-CAT-KEY` (group) ● [app/cbl/CBACT04C.cbl:63]
  - `FD-TRANCAT-ACCT-ID` `PIC 9(11)` ● [app/cbl/CBACT04C.cbl:64]
  - `FD-TRANCAT-TYPE-CD` `PIC X(02)` ● [app/cbl/CBACT04C.cbl:65]
  - `FD-TRANCAT-CD` `PIC 9(04)` ● [app/cbl/CBACT04C.cbl:66]
- `FD-FD-TRAN-CAT-DATA` `PIC X(33)` (opaque remainder: 11-byte balance + 22-byte filler of `TRAN-CAT-BAL-RECORD`) ● [app/cbl/CBACT04C.cbl:67]
- Record length 11+2+4+33 = 50; file organization INDEXED, ACCESS SEQUENTIAL, RECORD KEY `FD-TRAN-CAT-KEY`, status `TCATBALF-STATUS` ● [app/cbl/CBACT04C.cbl:28-32]

### 3.2 `FD-XREFFILE-REC` — card/account cross reference (input) ● [app/cbl/CBACT04C.cbl:69-74]

- `FD-XREF-CARD-NUM` `PIC X(16)` — primary record key ● [app/cbl/CBACT04C.cbl:37] [app/cbl/CBACT04C.cbl:71]
- `FD-XREF-CUST-NUM` `PIC 9(09)` ● [app/cbl/CBACT04C.cbl:72]
- `FD-XREF-ACCT-ID` `PIC 9(11)` — alternate record key ● [app/cbl/CBACT04C.cbl:38] [app/cbl/CBACT04C.cbl:73]
- `FD-XREF-FILLER` `PIC X(14)` ● [app/cbl/CBACT04C.cbl:74]
- Record length 16+9+11+14 = 50; organization INDEXED, ACCESS RANDOM; status `XREFFILE-STATUS` ● [app/cbl/CBACT04C.cbl:34-39]

### 3.3 `FD-DISCGRP-REC` — disclosure group VSAM record (input) ● [app/cbl/CBACT04C.cbl:76-82]

- `FD-DISCGRP-KEY` (group) ● [app/cbl/CBACT04C.cbl:78]
  - `FD-DIS-ACCT-GROUP-ID` `PIC X(10)` ● [app/cbl/CBACT04C.cbl:79]
  - `FD-DIS-TRAN-TYPE-CD` `PIC X(02)` ● [app/cbl/CBACT04C.cbl:80]
  - `FD-DIS-TRAN-CAT-CD` `PIC 9(04)` ● [app/cbl/CBACT04C.cbl:81]
- `FD-DISCGRP-DATA` `PIC X(34)` (opaque remainder: 6-byte rate + 28-byte filler of `DIS-GROUP-RECORD`) ● [app/cbl/CBACT04C.cbl:82]
- Record length 10+2+4+34 = 50; organization INDEXED, ACCESS RANDOM, RECORD KEY `FD-DISCGRP-KEY`, status `DISCGRP-STATUS` ● [app/cbl/CBACT04C.cbl:47-51]

### 3.4 `FD-ACCTFILE-REC` — account master record (input/rewrite) ● [app/cbl/CBACT04C.cbl:84-87]

- `FD-ACCT-ID` `PIC 9(11)` — record key ● [app/cbl/CBACT04C.cbl:44] [app/cbl/CBACT04C.cbl:86]
- `FD-ACCT-DATA` `PIC X(289)` — opaque remainder (account fields live in `ACCOUNT-RECORD`, copybook `CVACT01Y`, out of packet) ● [app/cbl/CBACT04C.cbl:87]
- Record length 11+289 = 300; organization INDEXED, ACCESS RANDOM; opened I-O; status `ACCTFILE-STATUS` ● [app/cbl/CBACT04C.cbl:41-45] [app/cbl/CBACT04C.cbl:291]

### 3.5 `FD-TRANFILE-REC` — output transaction record ● [app/cbl/CBACT04C.cbl:89-92]

- `FD-TRANS-ID` `PIC X(16)` ● [app/cbl/CBACT04C.cbl:91]
- `FD-ACCT-DATA` `PIC X(334)` — same name as §3.4's field with a different length (334 vs 289); holds the `TRAN-RECORD` body (copybook `CVTRA05Y`, out of packet) ● [app/cbl/CBACT04C.cbl:92]
- Record length 16+334 = 350 = `LRECL=350` in the JCL ● [app/cbl/CBACT04C.cbl:89-92], [app/jcl/INTCALC.jcl:39]; organization SEQUENTIAL, opened OUTPUT; status `TRANFILE-STATUS` ● [app/cbl/CBACT04C.cbl:53-56] [app/cbl/CBACT04C.cbl:309]

▲ anomaly-candidate: `FD-ACCT-DATA` declared twice with different lengths/meanings in two FD records [app/cbl/CBACT04C.cbl:87] [app/cbl/CBACT04C.cbl:92].

## 4. Working-storage structures in CBACT04C

| Item | Declaration (verbatim) | Role | Anchor |
|---|---|---|---|
| `TCATBALF-STATUS` | `05 TCATBALF-STAT1 PIC X.` / `05 TCATBALF-STAT2 PIC X.` | TCATBALF file status | [app/cbl/CBACT04C.cbl:98-100] |
| `XREFFILE-STATUS` | `05 XREFFILE-STAT1 PIC X.` / `05 XREFFILE-STAT2 PIC X.` | XREFFILE file status | [app/cbl/CBACT04C.cbl:103-105] |
| `DISCGRP-STATUS` | `05 DISCGRP-STAT1 PIC X.` / `05 DISCGRP-STAT2 PIC X.` | DISCGRP file status | [app/cbl/CBACT04C.cbl:108-110] |
| `ACCTFILE-STATUS` | `05 ACCTFILE-STAT1 PIC X.` / `05 ACCTFILE-STAT2 PIC X.` | ACCTFILE file status | [app/cbl/CBACT04C.cbl:113-115] |
| `TRANFILE-STATUS` | `05 TRANFILE-STAT1 PIC X.` / `05 TRANFILE-STAT2 PIC X.` | TRANSACT file status | [app/cbl/CBACT04C.cbl:118-120] |
| `IO-STATUS` | `05 IO-STAT1 PIC X.` / `05 IO-STAT2 PIC X.` | generic status copy for 9910 | [app/cbl/CBACT04C.cbl:122-124] |
| `TWO-BYTES-BINARY` | `PIC 9(4) BINARY` | binary reinterpretation buffer | [app/cbl/CBACT04C.cbl:125] |
| `TWO-BYTES-ALPHA` | `REDEFINES TWO-BYTES-BINARY`: `05 TWO-BYTES-LEFT PIC X.` / `05 TWO-BYTES-RIGHT PIC X.` | byte view of the buffer; `TWO-BYTES-LEFT` is never referenced | [app/cbl/CBACT04C.cbl:126-128] |
| `IO-STATUS-04` | `05 IO-STATUS-0401 PIC 9 VALUE 0.` / `05 IO-STATUS-0403 PIC 999 VALUE 0.` | 4-digit display of a file status | [app/cbl/CBACT04C.cbl:129-131] |
| `APPL-RESULT` | `PIC S9(9) COMP.` with `88 APPL-AOK VALUE 0.` / `88 APPL-EOF VALUE 16.` | operation result discriminator | [app/cbl/CBACT04C.cbl:133-135] |
| `END-OF-FILE` | `PIC X(01) VALUE 'N'.` | EOF flag for the main loop | [app/cbl/CBACT04C.cbl:137] |
| `ABCODE` | `PIC S9(9) BINARY.` | abend code (set to 999) | [app/cbl/CBACT04C.cbl:138] [app/cbl/CBACT04C.cbl:631] |
| `TIMING` | `PIC S9(9) BINARY.` | CEE3ABD second argument (set to 0) | [app/cbl/CBACT04C.cbl:139] [app/cbl/CBACT04C.cbl:630] [app/cbl/CBACT04C.cbl:632] |
| `COBOL-TS` | group: `COB-YYYY` X(04), `COB-MM`/`COB-DD`/`COB-HH`/`COB-MIN`/`COB-SS`/`COB-MIL` X(02), `COB-REST` X(05) (21 bytes) | receives `FUNCTION CURRENT-DATE` | [app/cbl/CBACT04C.cbl:141-149] [app/cbl/CBACT04C.cbl:614] |
| `DB2-FORMAT-TS` | `PIC X(26)` redefined as `DB2-YYYY` X(004), `DB2-STREEP-1` X, `DB2-MM` X(002), `DB2-STREEP-2` X, `DB2-DD` X(002), `DB2-STREEP-3` X, `DB2-HH` X(002), `DB2-DOT-1` X, `DB2-MIN` X(002), `DB2-DOT-2` X, `DB2-SS` X(002), `DB2-DOT-3` X, `DB2-MIL` `PIC 9(002)`, `DB2-REST` X(04) | assembled DB2-style timestamp `YYYY-MM-DD-HH.MM.SS.nn0000` | [app/cbl/CBACT04C.cbl:150-165] [app/cbl/CBACT04C.cbl:615-624] |
| `WS-MISC-VARS.WS-LAST-ACCT-NUM` | `PIC X(11) VALUE SPACES.` | control-break account id | [app/cbl/CBACT04C.cbl:167] [app/cbl/CBACT04C.cbl:194] [app/cbl/CBACT04C.cbl:201] |
| `WS-MISC-VARS.WS-MONTHLY-INT` | `PIC S9(09)V99.` | computed monthly interest (per row) | [app/cbl/CBACT04C.cbl:168] [app/cbl/CBACT04C.cbl:464-465] |
| `WS-MISC-VARS.WS-TOTAL-INT` | `PIC S9(09)V99.` | accumulated interest per account | [app/cbl/CBACT04C.cbl:169] [app/cbl/CBACT04C.cbl:200] [app/cbl/CBACT04C.cbl:352] [app/cbl/CBACT04C.cbl:467] |
| `WS-MISC-VARS.WS-FIRST-TIME` | `PIC X(01) VALUE 'Y'.` | suppresses flush before the first account | [app/cbl/CBACT04C.cbl:170] [app/cbl/CBACT04C.cbl:195-199] |
| `WS-COUNTERS.WS-RECORD-COUNT` | `PIC 9(09) VALUE 0.` | incremented, never read | [app/cbl/CBACT04C.cbl:172] [app/cbl/CBACT04C.cbl:192] |
| `WS-COUNTERS.WS-TRANID-SUFFIX` | `PIC 9(06) VALUE 0.` | run-local transaction-id counter | [app/cbl/CBACT04C.cbl:173] [app/cbl/CBACT04C.cbl:474] [app/cbl/CBACT04C.cbl:477] |

`COPY` directives in working storage: `CVTRA01Y` [app/cbl/CBACT04C.cbl:97], `CVACT03Y` [app/cbl/CBACT04C.cbl:102], `CVTRA02Y` [app/cbl/CBACT04C.cbl:107], `CVACT01Y` [app/cbl/CBACT04C.cbl:112], `CVTRA05Y` [app/cbl/CBACT04C.cbl:117] — of these, `CVTRA01Y` and `CVTRA02Y` are this unit's copybooks (§1, §2); the other three are cross-unit (§7) ●.

## 5. LINKAGE — EXTERNAL-PARMS (the program's PARM)

| Field | Declaration | Role | Anchor |
|---|---|---|---|
| `PARM-LENGTH` | `PIC S9(04) COMP.` | standard PARM length | [app/cbl/CBACT04C.cbl:177] |
| `PARM-DATE` | `PIC X(10)` | 10-char run parameter (`'2022071800'` in INTCALC); used as the interest `TRAN-ID` prefix | [app/cbl/CBACT04C.cbl:178] [app/cbl/CBACT04C.cbl:476-480], [app/jcl/INTCALC.jcl:22] |

## 6. Seed dataset: app/data/ASCII/discgrp.txt (owned by this unit)

- Physical format: 51 rows × exactly 50 bytes, fixed width, no delimiters ● [app/data/ASCII/discgrp.txt:1-51].
- Logical layout = `DIS-GROUP-RECORD` (§2): positions 1-10 group id, 11-12 type, 13-16 category, 17-22 `DIS-INT-RATE` zoned `S9(04)V99` with overpunch sign, 23-50 filler ● [app/data/ASCII/discgrp.txt:1-51], [app/cpy/CVTRA02Y.cpy:4-10].
- Rate values present (zoned overpunch, sign in the last byte): `00150{` = **+15.00** (15 rows), `00250{` = **+25.00** (6 rows), `00000{` = **+0.00** (30 rows); `{` is the positive-zero overpunch ● [app/data/ASCII/discgrp.txt:1-51].
- Group ids present: `A000000000` (rows 1-17), `DEFAULT   ` (rows 18-34), `ZEROAPR   ` (rows 35-51) ● [app/data/ASCII/discgrp.txt:1-51]. The literal `'DEFAULT'` moved by the program at [app/cbl/CBACT04C.cbl:437] is right-padded by MOVE rules to `DEFAULT   ` ◐ [app/cbl/CBACT04C.cbl:437].
- (type, cat) coverage per family — 17 combinations: type `01`×cats `0001`-`0004`; types `02`,`03`,`04`×cats `0001`-`0003`; type `05`×cat `0001`; type `06`×cats `0001`-`0002`; type `07`×cat `0001` ● [app/data/ASCII/discgrp.txt:1-51].
- ○ `app/data/EBCDIC/AWS.M2.CARDDEMO.DISCGRP.PS` (the PS loaded by `REPRO`) is outside the packet and unread; its byte-equality with this ASCII seed is unverified here.

## 7. Datasets and DD names used by the unit

| Dataset | Type/attributes | DD(s) | Role | Anchor |
|---|---|---|---|---|
| `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | KSDS, `KEYS(16 0)`, `RECORDSIZE(50 50)`, `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `SHAREOPTIONS(2 3)`, `ERASE` | `DISCGRP` (also `DISCVSAM` during provisioning) | disclosure-group rate table (read random) | [app/jcl/DISCGRP.jcl:25-49] [app/jcl/DISCGRP.jcl:56-61], [app/jcl/INTCALC.jcl:35-36], [app/cbl/CBACT04C.cbl:47-51] |
| `AWS.M2.CARDDEMO.DISCGRP.PS` | sequential flat file | `DISCGRP` (in DISCGRP.jcl STEP15 only) | seed rows REPRO'd into the KSDS | [app/jcl/DISCGRP.jcl:56-57] [app/jcl/DISCGRP.jcl:61] |
| `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | KSDS | `TCATBALF` | per-(account,type,category) balances (input, sequential) | [app/jcl/INTCALC.jcl:27-28], [app/cbl/CBACT04C.cbl:28-32] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | KSDS | `XREFFILE` | card↔account xref (input, random by primary or alternate key) | [app/jcl/INTCALC.jcl:29-30], [app/cbl/CBACT04C.cbl:34-39] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` | alternate index path | `XREFFIL1` | path for account-id keyed reads ◐ | [app/jcl/INTCALC.jcl:31-32], [app/cbl/CBACT04C.cbl:38] [app/cbl/CBACT04C.cbl:394-398] |
| `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | KSDS | `ACCTFILE` | account master (input + REWRITE) | [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:41-45] [app/cbl/CBACT04C.cbl:291] [app/cbl/CBACT04C.cbl:356] |
| `AWS.M2.CARDDEMO.SYSTRAN` | generation data group, output `RECFM=F`, `LRECL=350`, `BLKSIZE=0` | `TRANSACT` | new generation `(+1)` of system interest transactions | [app/jcl/INTCALC.jcl:37-41], [app/cbl/CBACT04C.cbl:53-56] [app/cbl/CBACT04C.cbl:309] [app/cbl/CBACT04C.cbl:500] |

## 8. Cross-unit records referenced (layouts ○ out of packet)

These fields are used by `CBACT04C` but defined in copybooks owned by other units; only the usage anchors are in-packet:

- **`ACCOUNT-RECORD`** (`COPY CVACT01Y` [app/cbl/CBACT04C.cbl:112]) — fields used: `ACCT-ID` [app/cbl/CBACT04C.cbl:486], `ACCT-GROUP-ID` [app/cbl/CBACT04C.cbl:210], `ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352], `ACCT-CURR-CYC-CREDIT` [app/cbl/CBACT04C.cbl:353], `ACCT-CURR-CYC-DEBIT` [app/cbl/CBACT04C.cbl:354]. Layout ○ (out of packet).
- **`CARD-XREF-RECORD`** (`COPY CVACT03Y` [app/cbl/CBACT04C.cbl:102]) — field used: `XREF-CARD-NUM` [app/cbl/CBACT04C.cbl:495]. Layout ○.
- **`TRAN-RECORD`** (`COPY CVTRA05Y` [app/cbl/CBACT04C.cbl:117]) — fields written: `TRAN-ID` [app/cbl/CBACT04C.cbl:479], `TRAN-TYPE-CD` [app/cbl/CBACT04C.cbl:482], `TRAN-CAT-CD` [app/cbl/CBACT04C.cbl:483], `TRAN-SOURCE` [app/cbl/CBACT04C.cbl:484], `TRAN-DESC` [app/cbl/CBACT04C.cbl:488], `TRAN-AMT` [app/cbl/CBACT04C.cbl:490], `TRAN-MERCHANT-ID` [app/cbl/CBACT04C.cbl:491], `TRAN-MERCHANT-NAME` [app/cbl/CBACT04C.cbl:492], `TRAN-MERCHANT-CITY` [app/cbl/CBACT04C.cbl:493], `TRAN-MERCHANT-ZIP` [app/cbl/CBACT04C.cbl:494], `TRAN-CARD-NUM` [app/cbl/CBACT04C.cbl:495], `TRAN-ORIG-TS` [app/cbl/CBACT04C.cbl:497], `TRAN-PROC-TS` [app/cbl/CBACT04C.cbl:498]. Layout ○; ◐ the 10+6 = 16 bytes STRINGed into `TRAN-ID` fit `FD-TRANS-ID PIC X(16)` exactly [app/cbl/CBACT04C.cbl:91] [app/cbl/CBACT04C.cbl:476-480].
