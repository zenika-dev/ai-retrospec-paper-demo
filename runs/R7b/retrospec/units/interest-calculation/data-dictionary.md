# Data Dictionary: interest-calculation

## File definitions (FILE SECTION)

### TCATBAL-FILE — Transaction Category Balance

- **DD name:** TCATBALF ● [app/cbl/CBACT04C.cbl:28]
- **Organization:** INDEXED ● [app/cbl/CBACT04C.cbl:29]
- **Access:** SEQUENTIAL ● [app/cbl/CBACT04C.cbl:30]
- **Record key:** `FD-TRAN-CAT-KEY` ● [app/cbl/CBACT04C.cbl:31]
- **File status:** `TCATBALF-STATUS` (2 bytes) ● [app/cbl/CBACT04C.cbl:32]
- **Open mode:** INPUT ● [app/cbl/CBACT04C.cbl:236]

#### FD-TRAN-CAT-BAL-RECORD (FD record)

| Field | Level | PIC | Length | Anchor |
|---|---|---|---|---|
| `FD-TRAN-CAT-BAL-RECORD` | 01 | — | 50 | [app/cbl/CBACT04C.cbl:62] |
| `FD-TRAN-CAT-KEY` | 05 (group) | — | 17 | [app/cbl/CBACT04C.cbl:63] |
| `FD-TRANCAT-ACCT-ID` | 10 | `PIC 9(11)` | 11 | [app/cbl/CBACT04C.cbl:64] |
| `FD-TRANCAT-TYPE-CD` | 10 | `PIC X(02)` | 2 | [app/cbl/CBACT04C.cbl:65] |
| `FD-TRANCAT-CD` | 10 | `PIC 9(04)` | 4 | [app/cbl/CBACT04C.cbl:66] |
| `FD-FD-TRAN-CAT-DATA` | 05 | `PIC X(33)` | 33 | [app/cbl/CBACT04C.cbl:67] |

### XREF-FILE — Card Cross-Reference

- **DD name:** XREFFILE ● [app/cbl/CBACT04C.cbl:34]
- **Organization:** INDEXED ● [app/cbl/CBACT04C.cbl:35]
- **Access:** RANDOM ● [app/cbl/CBACT04C.cbl:36]
- **Record key:** `FD-XREF-CARD-NUM` ● [app/cbl/CBACT04C.cbl:37]
- **Alternate key:** `FD-XREF-ACCT-ID` ● [app/cbl/CBACT04C.cbl:38]
- **File status:** `XREFFILE-STATUS` (2 bytes) ● [app/cbl/CBACT04C.cbl:39]
- **Open mode:** INPUT ● [app/cbl/CBACT04C.cbl:254]

#### FD-XREFFILE-REC (FD record)

| Field | Level | PIC | Length | Anchor |
|---|---|---|---|---|
| `FD-XREFFILE-REC` | 01 | — | 50 | [app/cbl/CBACT04C.cbl:70] |
| `FD-XREF-CARD-NUM` | 05 | `PIC X(16)` | 16 | [app/cbl/CBACT04C.cbl:71] |
| `FD-XREF-CUST-NUM` | 05 | `PIC 9(09)` | 9 | [app/cbl/CBACT04C.cbl:72] |
| `FD-XREF-ACCT-ID` | 05 | `PIC 9(11)` | 11 | [app/cbl/CBACT04C.cbl:73] |
| `FD-XREF-FILLER` | 05 | `PIC X(14)` | 14 | [app/cbl/CBACT04C.cbl:74] |

### DISCGRP-FILE — Disclosure Group

- **DD name:** DISCGRP ● [app/cbl/CBACT04C.cbl:47]
- **Organization:** INDEXED ● [app/cbl/CBACT04C.cbl:48]
- **Access:** RANDOM ● [app/cbl/CBACT04C.cbl:49]
- **Record key:** `FD-DISCGRP-KEY` ● [app/cbl/CBACT04C.cbl:50]
- **File status:** `DISCGRP-STATUS` (2 bytes) ● [app/cbl/CBACT04C.cbl:51]
- **Open mode:** INPUT ● [app/cbl/CBACT04C.cbl:272]

#### FD-DISCGRP-REC (FD record)

| Field | Level | PIC | Length | Anchor |
|---|---|---|---|---|
| `FD-DISCGRP-REC` | 01 | — | 50 | [app/cbl/CBACT04C.cbl:77] |
| `FD-DISCGRP-KEY` | 05 (group) | — | 16 | [app/cbl/CBACT04C.cbl:78] |
| `FD-DIS-ACCT-GROUP-ID` | 10 | `PIC X(10)` | 10 | [app/cbl/CBACT04C.cbl:79] |
| `FD-DIS-TRAN-TYPE-CD` | 10 | `PIC X(02)` | 2 | [app/cbl/CBACT04C.cbl:80] |
| `FD-DIS-TRAN-CAT-CD` | 10 | `PIC 9(04)` | 4 | [app/cbl/CBACT04C.cbl:81] |
| `FD-DISCGRP-DATA` | 05 | `PIC X(34)` | 34 | [app/cbl/CBACT04C.cbl:82] |

### ACCOUNT-FILE — Account Master

- **DD name:** ACCTFILE ● [app/cbl/CBACT04C.cbl:41]
- **Organization:** INDEXED ● [app/cbl/CBACT04C.cbl:42]
- **Access:** RANDOM ● [app/cbl/CBACT04C.cbl:43]
- **Record key:** `FD-ACCT-ID` ● [app/cbl/CBACT04C.cbl:44]
- **File status:** `ACCTFILE-STATUS` (2 bytes) ● [app/cbl/CBACT04C.cbl:45]
- **Open mode:** I-O ● [app/cbl/CBACT04C.cbl:291]

#### FD-ACCTFILE-REC (FD record)

| Field | Level | PIC | Length | Anchor |
|---|---|---|---|---|
| `FD-ACCTFILE-REC` | 01 | — | 300 | [app/cbl/CBACT04C.cbl:85] |
| `FD-ACCT-ID` | 05 | `PIC 9(11)` | 11 | [app/cbl/CBACT04C.cbl:86] |
| `FD-ACCT-DATA` | 05 | `PIC X(289)` | 289 | [app/cbl/CBACT04C.cbl:87] |

### TRANSACT-FILE — Transaction Output

- **DD name:** TRANSACT ● [app/cbl/CBACT04C.cbl:53]
- **Organization:** SEQUENTIAL ● [app/cbl/CBACT04C.cbl:54]
- **Access:** SEQUENTIAL ● [app/cbl/CBACT04C.cbl:55]
- **File status:** `TRANFILE-STATUS` (2 bytes) ● [app/cbl/CBACT04C.cbl:56]
- **Open mode:** OUTPUT ● [app/cbl/CBACT04C.cbl:309]

#### FD-TRANFILE-REC (FD record)

| Field | Level | PIC | Length | Anchor |
|---|---|---|---|---|
| `FD-TRANFILE-REC` | 01 | — | 350 | [app/cbl/CBACT04C.cbl:90] |
| `FD-TRANS-ID` | 05 | `PIC X(16)` | 16 | [app/cbl/CBACT04C.cbl:91] |
| `FD-ACCT-DATA` | 05 | `PIC X(334)` | 334 | [app/cbl/CBACT04C.cbl:92] |

Note: `FD-ACCT-DATA` is defined twice — once in the ACCOUNT-FILE FD (289 bytes, [app/cbl/CBACT04C.cbl:87]) and once in the TRANSACT-FILE FD (334 bytes, [app/cbl/CBACT04C.cbl:92]). These are separate FD-level definitions that do not conflict in COBOL, but the name reuse is notable.

## Copybook structures

### CVTRA01Y — TRAN-CAT-BAL-RECORD

● [app/cpy/CVTRA01Y.cpy:1-13] (Record length = 50)

| Field | Level | PIC | Length | Notes | Anchor |
|---|---|---|---|---|---|
| `TRAN-CAT-BAL-RECORD` | 01 | — | 50 | Transaction category balance record | [app/cpy/CVTRA01Y.cpy:4] |
| `TRAN-CAT-KEY` | 05 (group) | — | 17 | Composite key | [app/cpy/CVTRA01Y.cpy:5] |
| `TRANCAT-ACCT-ID` | 10 | `PIC 9(11)` | 11 | Account ID | [app/cpy/CVTRA01Y.cpy:6] |
| `TRANCAT-TYPE-CD` | 10 | `PIC X(02)` | 2 | Transaction type code | [app/cpy/CVTRA01Y.cpy:7] |
| `TRANCAT-CD` | 10 | `PIC 9(04)` | 4 | Transaction category code | [app/cpy/CVTRA01Y.cpy:8] |
| `TRAN-CAT-BAL` | 05 | `PIC S9(09)V99` | 11 | Signed balance (implied decimal) | [app/cpy/CVTRA01Y.cpy:9] |
| `FILLER` | 05 | `PIC X(22)` | 22 | Padding | [app/cpy/CVTRA01Y.cpy:10] |

### CVTRA02Y — DIS-GROUP-RECORD

● [app/cpy/CVTRA02Y.cpy:1-13] (Record length = 50)

| Field | Level | PIC | Length | Notes | Anchor |
|---|---|---|---|---|---|
| `DIS-GROUP-RECORD` | 01 | — | 50 | Disclosure group record | [app/cpy/CVTRA02Y.cpy:4] |
| `DIS-GROUP-KEY` | 05 (group) | — | 16 | Composite key | [app/cpy/CVTRA02Y.cpy:5] |
| `DIS-ACCT-GROUP-ID` | 10 | `PIC X(10)` | 10 | Account group ID | [app/cpy/CVTRA02Y.cpy:6] |
| `DIS-TRAN-TYPE-CD` | 10 | `PIC X(02)` | 2 | Transaction type code | [app/cpy/CVTRA02Y.cpy:7] |
| `DIS-TRAN-CAT-CD` | 10 | `PIC 9(04)` | 4 | Transaction category code | [app/cpy/CVTRA02Y.cpy:8] |
| `DIS-INT-RATE` | 05 | `PIC S9(04)V99` | 6 | Signed interest rate (implied decimal, e.g. 0150 = 1.50%) | [app/cpy/CVTRA02Y.cpy:9] |
| `FILLER` | 05 | `PIC X(28)` | 28 | Padding | [app/cpy/CVTRA02Y.cpy:10] |

## WORKING-STORAGE variables

### File status variables

| Variable | PIC | Level-88s | Anchor |
|---|---|---|---|
| `TCATBALF-STATUS` | — (group, 2 bytes) | — | [app/cbl/CBACT04C.cbl:98] |
| `TCATBALF-STAT1` | `PIC X` | — | [app/cbl/CBACT04C.cbl:99] |
| `TCATBALF-STAT2` | `PIC X` | — | [app/cbl/CBACT04C.cbl:100] |
| `XREFFILE-STATUS` | — (group, 2 bytes) | — | [app/cbl/CBACT04C.cbl:103] |
| `XREFFILE-STAT1` | `PIC X` | — | [app/cbl/CBACT04C.cbl:104] |
| `XREFFILE-STAT2` | `PIC X` | — | [app/cbl/CBACT04C.cbl:105] |
| `DISCGRP-STATUS` | — (group, 2 bytes) | — | [app/cbl/CBACT04C.cbl:108] |
| `DISCGRP-STAT1` | `PIC X` | — | [app/cbl/CBACT04C.cbl:109] |
| `DISCGRP-STAT2` | `PIC X` | — | [app/cbl/CBACT04C.cbl:110] |
| `ACCTFILE-STATUS` | — (group, 2 bytes) | — | [app/cbl/CBACT04C.cbl:113] |
| `ACCTFILE-STAT1` | `PIC X` | — | [app/cbl/CBACT04C.cbl:114] |
| `ACCTFILE-STAT2` | `PIC X` | — | [app/cbl/CBACT04C.cbl:115] |
| `TRANFILE-STATUS` | — (group, 2 bytes) | — | [app/cbl/CBACT04C.cbl:118] |
| `TRANFILE-STAT1` | `PIC X` | — | [app/cbl/CBACT04C.cbl:119] |
| `TRANFILE-STAT2` | `PIC X` | — | [app/cbl/CBACT04C.cbl:120] |

### IO-STATUS utility

| Variable | PIC | Notes | Anchor |
|---|---|---|---|
| `IO-STATUS` | — (group, 2 bytes) | Generic status holder | [app/cbl/CBACT04C.cbl:122] |
| `IO-STAT1` | `PIC X` | First byte | [app/cbl/CBACT04C.cbl:123] |
| `IO-STAT2` | `PIC X` | Second byte | [app/cbl/CBACT04C.cbl:124] |
| `TWO-BYTES-BINARY` | `PIC 9(4) BINARY` | Binary conversion of status | [app/cbl/CBACT04C.cbl:125] |
| `TWO-BYTES-ALPHA` | REDEFINES `TWO-BYTES-BINARY` | — | [app/cbl/CBACT04C.cbl:126] |
| `TWO-BYTES-LEFT` | `PIC X` | — | [app/cbl/CBACT04C.cbl:127] |
| `TWO-BYTES-RIGHT` | `PIC X` | — | [app/cbl/CBACT04C.cbl:128] |
| `IO-STATUS-04` | — (group, 4 bytes) | Display buffer for status | [app/cbl/CBACT04C.cbl:129] |
| `IO-STATUS-0401` | `PIC 9 VALUE 0` | — | [app/cbl/CBACT04C.cbl:130] |
| `IO-STATUS-0403` | `PIC 999 VALUE 0` | — | [app/cbl/CBACT04C.cbl:131] |

### Application status

| Variable | PIC | Level-88s | Anchor |
|---|---|---|---|
| `APPL-RESULT` | `PIC S9(9) COMP` | `APPL-AOK VALUE 0`, `APPL-EOF VALUE 16` | [app/cbl/CBACT04C.cbl:133-135] |
| `END-OF-FILE` | `PIC X(01) VALUE 'N'` | — | [app/cbl/CBACT04C.cbl:137] |
| `ABCODE` | `PIC S9(9) BINARY` | Abend code (set to 999) | [app/cbl/CBACT04C.cbl:138] |
| `TIMING` | `PIC S9(9) BINARY` | Timing parameter for CEE3ABD (set to 0) | [app/cbl/CBACT04C.cbl:139] |

### Timestamp variables

| Variable | PIC / Structure | Notes | Anchor |
|---|---|---|---|
| `COBOL-TS` | 01 (group, 21 bytes) | Holds CURRENT-DATE output | [app/cbl/CBACT04C.cbl:141] |
| `COB-YYYY` | `PIC X(04)` | Year | [app/cbl/CBACT04C.cbl:142] |
| `COB-MM` | `PIC X(02)` | Month | [app/cbl/CBACT04C.cbl:143] |
| `COB-DD` | `PIC X(02)` | Day | [app/cbl/CBACT04C.cbl:144] |
| `COB-HH` | `PIC X(02)` | Hour | [app/cbl/CBACT04C.cbl:145] |
| `COB-MIN` | `PIC X(02)` | Minute | [app/cbl/CBACT04C.cbl:146] |
| `COB-SS` | `PIC X(02)` | Second | [app/cbl/CBACT04C.cbl:147] |
| `COB-MIL` | `PIC X(02)` | Millisecond | [app/cbl/CBACT04C.cbl:148] |
| `COB-REST` | `PIC X(05)` | Remaining chars | [app/cbl/CBACT04C.cbl:149] |
| `DB2-FORMAT-TS` | `PIC X(26)` | DB2 timestamp string | [app/cbl/CBACT04C.cbl:150] |
| `DB2-YYYY` | `PIC X(004)` | Year (in REDEFINES) | [app/cbl/CBACT04C.cbl:152] |
| `DB2-STREEP-1` | `PIC X` | Separator `-` | [app/cbl/CBACT04C.cbl:153] |
| `DB2-MM` | `PIC X(002)` | Month | [app/cbl/CBACT04C.cbl:154] |
| `DB2-STREEP-2` | `PIC X` | Separator `-` | [app/cbl/CBACT04C.cbl:155] |
| `DB2-DD` | `PIC X(002)` | Day | [app/cbl/CBACT04C.cbl:156] |
| `DB2-STREEP-3` | `PIC X` | Separator `-` | [app/cbl/CBACT04C.cbl:157] |
| `DB2-HH` | `PIC X(002)` | Hour | [app/cbl/CBACT04C.cbl:158] |
| `DB2-DOT-1` | `PIC X` | Separator `.` | [app/cbl/CBACT04C.cbl:159] |
| `DB2-MIN` | `PIC X(002)` | Minute | [app/cbl/CBACT04C.cbl:160] |
| `DB2-DOT-2` | `PIC X` | Separator `.` | [app/cbl/CBACT04C.cbl:161] |
| `DB2-SS` | `PIC X(002)` | Second | [app/cbl/CBACT04C.cbl:162] |
| `DB2-DOT-3` | `PIC X` | Separator `.` | [app/cbl/CBACT04C.cbl:163] |
| `DB2-MIL` | `PIC 9(002)` | Millisecond (numeric) | [app/cbl/CBACT04C.cbl:164] |
| `DB2-REST` | `PIC X(04)` | Remaining (set to '0000') | [app/cbl/CBACT04C.cbl:165] |

Note: `DB2-STREEP-1/2/3` — the name `STREEP` appears to be a typo for `STREEP` or intended as `STRIPE`/`DASH`. The source preserves it verbatim as `STREEP`. ● [app/cbl/CBACT04C.cbl:153,155,157]

### Business variables (WS-MISC-VARS)

| Variable | PIC | Initial value | Notes | Anchor |
|---|---|---|---|---|
| `WS-LAST-ACCT-NUM` | `PIC X(11)` | SPACES | Last seen account ID (for break detection) | [app/cbl/CBACT04C.cbl:167] |
| `WS-MONTHLY-INT` | `PIC S9(09)V99` | (none) | Computed monthly interest for one tran-cat record | [app/cbl/CBACT04C.cbl:168] |
| `WS-TOTAL-INT` | `PIC S9(09)V99` | (none) | Running total interest per account | [app/cbl/CBACT04C.cbl:169] |
| `WS-FIRST-TIME` | `PIC X(01)` | `'Y'` | First-account flag (skip update on first account) | [app/cbl/CBACT04C.cbl:170] |

### Counters (WS-COUNTERS)

| Variable | PIC | Initial value | Notes | Anchor |
|---|---|---|---|---|
| `WS-RECORD-COUNT` | `PIC 9(09)` | 0 | Count of TCATBALF records processed | [app/cbl/CBACT04C.cbl:172] |
| `WS-TRANID-SUFFIX` | `PIC 9(06)` | 0 | Suffix for generated transaction IDs | [app/cbl/CBACT04C.cbl:173] |

## LINKAGE SECTION

| Variable | PIC | Notes | Anchor |
|---|---|---|---|
| `EXTERNAL-PARMS` | 01 (group) | PARM from JCL | [app/cbl/CBACT04C.cbl:176] |
| `PARM-LENGTH` | `PIC S9(04) COMP` | PARM length (2 bytes) | [app/cbl/CBACT04C.cbl:177] |
| `PARM-DATE` | `PIC X(10)` | Date string from JCL PARM (e.g. `2022071800`) | [app/cbl/CBACT04C.cbl:178] |

## Datasets (from JCL)

### DSN: AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS

- **Type:** VSAM KSDS (INDEXED) ● [app/jcl/DISCGRP.jcl:36,44]
- **Key:** 16 bytes at offset 0 (`KEYS(16 0)`) ● [app/jcl/DISCGRP.jcl:40]
- **Record size:** 50 50 (fixed) ● [app/jcl/DISCGRP.jcl:41]
- **Volumes:** AWSHJ1 ● [app/jcl/DISCGRP.jcl:38]
- **Space:** 1 cylinder primary, 5 secondary ● [app/jcl/DISCGRP.jcl:37]
- **Share options:** 2 3 ● [app/jcl/DISCGRP.jcl:42]
- **Source flat file:** `AWS.M2.CARDDEMO.DISCGRP.PS` ● [app/jcl/DISCGRP.jcl:57]

### DSN: AWS.M2.CARDDEMO.SYSTRAN(+1)

- **Type:** Generation data group (GDG) ● [app/jcl/INTCALC.jcl:41]
- **Disposition:** NEW,CATLG,DELETE ● [app/jcl/INTCALC.jcl:37]
- **Record format:** F (fixed) ● [app/jcl/INTCALC.jcl:39]
- **Record length:** 350 ● [app/jcl/INTCALC.jcl:39]
- **Space:** 1 cylinder primary, 1 secondary, RLSE ● [app/jcl/INTCALC.jcl:40]

### Other DSNs (from INTCALC.jcl)

| DD name | DSN | Anchor |
|---|---|---|
| `STEPLIB` | `AWS.M2.CARDDEMO.LOADLIB` | [app/jcl/INTCALC.jcl:23-24] |
| `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | [app/jcl/INTCALC.jcl:27-28] |
| `XREFFILE` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | [app/jcl/INTCALC.jcl:29-30] |
| `XREFFIL1` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` | [app/jcl/INTCALC.jcl:31-32] |
| `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | [app/jcl/INTCALC.jcl:33-34] |
| `DISCGRP` | `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | [app/jcl/INTCALC.jcl:35-36] |
| `TRANSACT` | `AWS.M2.CARDDEMO.SYSTRAN(+1)` | [app/jcl/INTCALC.jcl:37-41] |

## Disclosure-group sample data (discgrp.txt)

50-byte records, 51 entries. ● [app/data/ASCII/discgrp.txt:1-51]

### Record layout (mapped to CVTRA02Y)

| Position | Length | Field | PIC | Anchor |
|---|---|---|---|---|
| 1-10 | 10 | `DIS-ACCT-GROUP-ID` | `PIC X(10)` | [app/cpy/CVTRA02Y.cpy:6] |
| 11-12 | 2 | `DIS-TRAN-TYPE-CD` | `PIC X(02)` | [app/cpy/CVTRA02Y.cpy:7] |
| 13-16 | 4 | `DIS-TRAN-CAT-CD` | `PIC 9(04)` | [app/cpy/CVTRA02Y.cpy:8] |
| 17-22 | 6 | `DIS-INT-RATE` | `PIC S9(04)V99` | [app/cpy/CVTRA02Y.cpy:9] |
| 23-50 | 28 | `FILLER` | `PIC X(28)` | [app/cpy/CVTRA02Y.cpy:10] |

### Account group IDs in sample data

| Group ID | Padded to 10 | Rate range | Records | Anchor |
|---|---|---|---|---|
| `A0000000001` | `A0000000001` | 1.50% - 2.50% | 4 | [app/data/ASCII/discgrp.txt:1-4] |
| `A0000000002` | `A0000000002` | 0.00% | 3 | [app/data/ASCII/discgrp.txt:5-7] |
| `A0000000003` | `A0000000003` | 0.00% | 3 | [app/data/ASCII/discgrp.txt:8-10] |
| `A0000000004` | `A0000000004` | 1.50% | 3 | [app/data/ASCII/discgrp.txt:11-13] |
| `A0000000005` | `A0000000005` | 1.50% | 1 | [app/data/ASCII/discgrp.txt:14] |
| `A0000000006` | `A0000000006` | 1.50% | 2 | [app/data/ASCII/discgrp.txt:15-16] |
| `A0000000007` | `A0000000007` | 1.50% | 1 | [app/data/ASCII/discgrp.txt:17] |
| `DEFAULT` | `DEFAULT   ` (padded) | 0.00% - 2.50% | 17 | [app/data/ASCII/discgrp.txt:18-34] |
| `ZEROAPR` | `ZEROAPR   ` (padded) | 0.00% | 17 | [app/data/ASCII/discgrp.txt:35-51] |

### Interest rate values observed

| Raw field | Numeric value | APR | Anchor |
|---|---|---|---|
| `0150{` | 01.50 | 1.50% | [app/data/ASCII/discgrp.txt:1] |
| `0250{` | 02.50 | 2.50% | [app/data/ASCII/discgrp.txt:2] |
| `0000{` | 00.00 | 0.00% | [app/data/ASCII/discgrp.txt:5] |

The `{` is the zone-overpunch sign for a positive number in the final digit position (representing +0 in the units position). ◐ [app/data/ASCII/discgrp.txt:1] (EBCDIC zone-overpunch convention inferred from the signed PIC clause)

## Fields from external copybooks (used but not defined in this unit)

The following fields are referenced in CBACT04C but defined in copybooks from other units. They are documented here for completeness with their usage anchors:

### From CVACT01Y (ACCOUNT-RECORD)

| Field | Usage | Anchor |
|---|---|---|
| `ACCT-GROUP-ID` | Moved to `FD-DIS-ACCT-GROUP-ID` for rate lookup | [app/cbl/CBACT04C.cbl:210] |
| `ACCT-ID` | Used in `TRAN-DESC` string | [app/cbl/CBACT04C.cbl:486] |
| `ACCT-CURR-BAL` | `WS-TOTAL-INT` added to it in account update | [app/cbl/CBACT04C.cbl:352] |
| `ACCT-CURR-CYC-CREDIT` | Set to 0 in account update | [app/cbl/CBACT04C.cbl:353] |
| `ACCT-CURR-CYC-DEBIT` | Set to 0 in account update | [app/cbl/CBACT04C.cbl:354] |

### From CVACT03Y (CARD-XREF-RECORD)

| Field | Usage | Anchor |
|---|---|---|
| `XREF-CARD-NUM` | Moved to `TRAN-CARD-NUM` in transaction record | [app/cbl/CBACT04C.cbl:495] |

### From CVTRA05Y (TRAN-RECORD)

| Field | Usage | Anchor |
|---|---|---|
| `TRAN-ID` | Built from PARM-DATE + suffix | [app/cbl/CBACT04C.cbl:479] |
| `TRAN-TYPE-CD` | Set to `'01'` | [app/cbl/CBACT04C.cbl:482] |
| `TRAN-CAT-CD` | Set to `'05'` | [app/cbl/CBACT04C.cbl:483] |
| `TRAN-SOURCE` | Set to `'System'` | [app/cbl/CBACT04C.cbl:484] |
| `TRAN-DESC` | Built from `'Int. for a/c ' + ACCT-ID` | [app/cbl/CBACT04C.cbl:488] |
| `TRAN-AMT` | Set to `WS-MONTHLY-INT` | [app/cbl/CBACT04C.cbl:490] |
| `TRAN-MERCHANT-ID` | Set to 0 | [app/cbl/CBACT04C.cbl:491] |
| `TRAN-MERCHANT-NAME` | Set to SPACES | [app/cbl/CBACT04C.cbl:492] |
| `TRAN-MERCHANT-CITY` | Set to SPACES | [app/cbl/CBACT04C.cbl:493] |
| `TRAN-MERCHANT-ZIP` | Set to SPACES | [app/cbl/CBACT04C.cbl:494] |
| `TRAN-CARD-NUM` | Set from `XREF-CARD-NUM` | [app/cbl/CBACT04C.cbl:495] |
| `TRAN-ORIG-TS` | Set from `DB2-FORMAT-TS` | [app/cbl/CBACT04C.cbl:497] |
| `TRAN-PROC-TS` | Set from `DB2-FORMAT-TS` | [app/cbl/CBACT04C.cbl:498] |
