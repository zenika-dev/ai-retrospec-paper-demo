# interest-calculation — data dictionary

Every record/structure the packet's files own or write, verbatim, with native notation.
Structures whose declarations live outside this unit's packet (CVACT01Y, CVACT03Y, CVTRA05Y)
are documented at usage level only, with their ○ gaps marked.

---

## 1. `TCATBAL-FILE` — transaction category balance (input, KSDS, read sequentially)

- FD record `FD-TRAN-CAT-BAL-RECORD` ● [app/cbl/CBACT04C.cbl:61-67]:
  - `FD-TRAN-CAT-KEY` ● [app/cbl/CBACT04C.cbl:63] (RECORD KEY of the file ● [app/cbl/CBACT04C.cbl:31])
    - `FD-TRANCAT-ACCT-ID PIC 9(11)` ● [app/cbl/CBACT04C.cbl:64]
    - `FD-TRANCAT-TYPE-CD PIC X(02)` ● [app/cbl/CBACT04C.cbl:65]
    - `FD-TRANCAT-CD PIC 9(04)` ● [app/cbl/CBACT04C.cbl:66]
  - `FD-FD-TRAN-CAT-DATA PIC X(33)` ● [app/cbl/CBACT04C.cbl:67]
- READ target layout `TRAN-CAT-BAL-RECORD` (CVTRA01Y, RECLN = 50) ● [app/cpy/CVTRA01Y.cpy:2-10]:
  - `TRAN-CAT-KEY` ● [app/cpy/CVTRA01Y.cpy:5]
    - `TRANCAT-ACCT-ID PIC 9(11)` ● [app/cpy/CVTRA01Y.cpy:6]
    - `TRANCAT-TYPE-CD PIC X(02)` ● [app/cpy/CVTRA01Y.cpy:7]
    - `TRANCAT-CD PIC 9(04)` ● [app/cpy/CVTRA01Y.cpy:8]
  - `TRAN-CAT-BAL PIC S9(09)V99` ● [app/cpy/CVTRA01Y.cpy:9]
  - `FILLER PIC X(22)` ● [app/cpy/CVTRA01Y.cpy:10]
- Key: account id + transaction type + category (17 bytes) ◐ arithmetic from [app/cpy/CVTRA01Y.cpy:5-9]. File status: `TCATBALF-STAT1/STAT2 PIC X` each ● [app/cbl/CBACT04C.cbl:98-100]. Dataset: `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:27-28]. The KSDS cluster definition for this file is not in the packet ○.

## 2. `XREF-FILE` — card/account cross reference (input, KSDS, read randomly by alternate key)

- FD record `FD-XREFFILE-REC` ● [app/cbl/CBACT04C.cbl:69-74]:
  - `FD-XREF-CARD-NUM PIC X(16)` — primary RECORD KEY ● [app/cbl/CBACT04C.cbl:71, 37]
  - `FD-XREF-CUST-NUM PIC 9(09)` ● [app/cbl/CBACT04C.cbl:72]
  - `FD-XREF-ACCT-ID PIC 9(11)` — ALTERNATE RECORD KEY (no DUPLICATES clause) ● [app/cbl/CBACT04C.cbl:73, 38] — without `WITH DUPLICATES` the alternate key must be unique: at most one card row per account for the account→card lookup ◐ [app/cbl/CBACT04C.cbl:38]
  - `FD-XREF-FILLER PIC X(14)` ● [app/cbl/CBACT04C.cbl:74]
- READ target `CARD-XREF-RECORD` is declared in CVACT03Y (outside this packet) ○; only `XREF-CARD-NUM` is used here ● [app/cbl/CBACT04C.cbl:394-398, 495].
- File status: `XREFFILE-STAT1/STAT2 PIC X` ● [app/cbl/CBACT04C.cbl:103-105]. Datasets: base `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` (DD XREFFILE) and alternate-index path `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` (DD XREFFIL1) ● [app/jcl/INTCALC.jcl:29-32].

## 3. `DISCGRP-FILE` — disclosure group rate table (input, KSDS, read randomly)

- FD record `FD-DISCGRP-REC` ● [app/cbl/CBACT04C.cbl:76-82]:
  - `FD-DISCGRP-KEY` ● [app/cbl/CBACT04C.cbl:78] (RECORD KEY ● [app/cbl/CBACT04C.cbl:50])
    - `FD-DIS-ACCT-GROUP-ID PIC X(10)` ● [app/cbl/CBACT04C.cbl:79]
    - `FD-DIS-TRAN-TYPE-CD PIC X(02)` ● [app/cbl/CBACT04C.cbl:80]
    - `FD-DIS-TRAN-CAT-CD PIC 9(04)` ● [app/cbl/CBACT04C.cbl:81]
  - `FD-DISCGRP-DATA PIC X(34)` ● [app/cbl/CBACT04C.cbl:82]
- READ target layout `DIS-GROUP-RECORD` (CVTRA02Y, RECLN = 50) ● [app/cpy/CVTRA02Y.cpy:2-10]:
  - `DIS-GROUP-KEY` ● [app/cpy/CVTRA02Y.cpy:5]
    - `DIS-ACCT-GROUP-ID PIC X(10)` ● [app/cpy/CVTRA02Y.cpy:6]
    - `DIS-TRAN-TYPE-CD PIC X(02)` ● [app/cpy/CVTRA02Y.cpy:7]
    - `DIS-TRAN-CAT-CD PIC 9(04)` ● [app/cpy/CVTRA02Y.cpy:8]
  - `DIS-INT-RATE PIC S9(04)V99` — annual percentage rate, 2 decimals ● [app/cpy/CVTRA02Y.cpy:9], monthly conversion /1200 ◐ [app/cbl/CBACT04C.cbl:464-465]
  - `FILLER PIC X(28)` ● [app/cpy/CVTRA02Y.cpy:10]
- Key: group id + transaction type + category (16 bytes) ◐ arithmetic from [app/cpy/CVTRA02Y.cpy:5-9]; matches KSDS `KEYS(16 0)` ● [app/jcl/DISCGRP.jcl:40], `RECORDSIZE(50 50)` ● [app/jcl/DISCGRP.jcl:41].
- File status: `DISCGRP-STAT1/STAT2 PIC X` ● [app/cbl/CBACT04C.cbl:108-110]. Dataset: `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:35-36].
- Valid key values (from seed data ● [app/data/ASCII/discgrp.txt:1-51]): group ∈ {'A000000000', 'DEFAULT', 'ZEROAPR'} (padded to X(10) with spaces); type ∈ {'01','02','03','04','05','06','07'}; category ∈ {'0001','0002','0003','0004'}; rate ∈ {15.00, 25.00, 0.00}.

## 4. `ACCOUNT-FILE` — account master (I-O, KSDS, read randomly + REWRITE)

- FD record `FD-ACCTFILE-REC` ● [app/cbl/CBACT04C.cbl:84-87]:
  - `FD-ACCT-ID PIC 9(11)` — RECORD KEY ● [app/cbl/CBACT04C.cbl:86, 44]
  - `FD-ACCT-DATA PIC X(289)` ● [app/cbl/CBACT04C.cbl:87]
- READ/REWRITE target `ACCOUNT-RECORD` is declared in CVACT01Y (outside this packet) ○ [app/cbl/CBACT04C.cbl:112]. Fields used here (anchored at usage):
  - `ACCT-GROUP-ID` — disclosure-group lookup key component ● [app/cbl/CBACT04C.cbl:210]
  - `ACCT-CURR-BAL` — `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` ● [app/cbl/CBACT04C.cbl:352]
  - `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` — reset to 0 at interest posting ● [app/cbl/CBACT04C.cbl:353-354]
  - `ACCT-ID` — concatenated into `TRAN-DESC` ● [app/cbl/CBACT04C.cbl:485-489]
- File status: `ACCTFILE-STAT1/STAT2 PIC X` ● [app/cbl/CBACT04C.cbl:113-115]. Dataset: `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:33-34].

## 5. `TRANSACT-FILE` — system transactions output (OUTPUT, QSAM sequential)

- FD record `FD-TRANFILE-REC` ● [app/cbl/CBACT04C.cbl:89-92]:
  - `FD-TRANS-ID PIC X(16)` ● [app/cbl/CBACT04C.cbl:91]
  - `FD-ACCT-DATA PIC X(334)` (same identifier as the account FD payload, different length) ● [app/cbl/CBACT04C.cbl:92]
- WRITE source `TRAN-RECORD` is declared in CVTRA05Y (outside this packet) ○ [app/cbl/CBACT04C.cbl:117]. Fields written (anchored at assignment):
  - `TRAN-ID` ← PARM-DATE + 6-digit suffix ● [app/cbl/CBACT04C.cbl:476-480]
  - `TRAN-TYPE-CD` ← '01' ● [app/cbl/CBACT04C.cbl:482]; `TRAN-CAT-CD` ← '05' ● [app/cbl/CBACT04C.cbl:483]; `TRAN-SOURCE` ← 'System' ● [app/cbl/CBACT04C.cbl:484]
  - `TRAN-DESC` ← 'Int. for a/c ' + ACCT-ID ● [app/cbl/CBACT04C.cbl:485-489]
  - `TRAN-AMT` ← WS-MONTHLY-INT ● [app/cbl/CBACT04C.cbl:490]
  - `TRAN-MERCHANT-ID` ← 0; `TRAN-MERCHANT-NAME`/`TRAN-MERCHANT-CITY`/`TRAN-MERCHANT-ZIP` ← SPACES ● [app/cbl/CBACT04C.cbl:491-494]
  - `TRAN-CARD-NUM` ← XREF-CARD-NUM ● [app/cbl/CBACT04C.cbl:495]
  - `TRAN-ORIG-TS`, `TRAN-PROC-TS` ← DB2-FORMAT-TS ● [app/cbl/CBACT04C.cbl:497-498]
  - PIC declarations of all `TRAN-*` fields: ○ (CVTRA05Y outside packet)
- File status: `TRANFILE-STAT1/STAT2 PIC X` ● [app/cbl/CBACT04C.cbl:118-120]. Dataset: `AWS.M2.CARDDEMO.SYSTRAN(+1)`, `RECFM=F,LRECL=350,BLKSIZE=0`, `SPACE=(CYL,(1,1),RLSE)` ● [app/jcl/INTCALC.jcl:37-41] — LRECL 350 = X(16) + X(334) ◐ arithmetic.

## 6. discgrp.txt — disclosure-group seed rows (flat, 50 bytes each)

- Record layout = `DIS-GROUP-RECORD` (section 3) ● [app/cpy/CVTRA02Y.cpy:5-10]; 51 rows, all exactly 50 bytes ● [app/data/ASCII/discgrp.txt:1-51].
- Rate encoding: 6-byte zoned decimal `S9(04)V99`, trailing overpunch '{' = positive digit 0 ◐ [app/data/ASCII/discgrp.txt:1, 2].
- Effective rate table ● [app/data/ASCII/discgrp.txt:1-51]:

| Group | Type | Cat | Rate |
|---|---|---|---|
| A000000000 | 01 | 0001 | 15.00 |
| A000000000 | 01 | 0002,0003,0004 | 25.00 |
| A000000000 | 02 | 0001,0002,0003 | 0.00 |
| A000000000 | 03 | 0001,0002,0003 | 0.00 |
| A000000000 | 04 | 0001,0002,0003 | 15.00 |
| A000000000 | 05 | 0001 | 15.00 |
| A000000000 | 06 | 0001,0002 | 15.00 |
| A000000000 | 07 | 0001 | 15.00 |
| DEFAULT | 01 | 0001 | 15.00 |
| DEFAULT | 01 | 0002,0003,0004 | 25.00 |
| DEFAULT | 02, 03 | all | 0.00 |
| DEFAULT | 04 | 0001,0002,0003 | 15.00 |
| DEFAULT | 05 | 0001 | 15.00 |
| DEFAULT | 06 | 0001,0002 | 15.00 |
| DEFAULT | 07 | 0001 | 0.00 (diverges from A000000000) |
| ZEROAPR | 01-07 | all listed | 0.00 |

## 7. VSAM cluster `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (defined in DISCGRP.jcl)

- `DEFINE CLUSTER ... CYLINDERS(1 5) VOLUMES(AWSHJ1) KEYS(16 0) RECORDSIZE(50 50) SHAREOPTIONS(2 3) ERASE INDEXED` with DATA and INDEX components `...DISCGRP.VSAM.KSDS.DATA` / `.INDEX` ● [app/jcl/DISCGRP.jcl:36-49].
- Loaded by `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` from `AWS.M2.CARDDEMO.DISCGRP.PS` ● [app/jcl/DISCGRP.jcl:54-62].
- `DELETE ... CLUSTER` + `SET MAXCC = 0` first, so re-running the job replaces the cluster ● [app/jcl/DISCGRP.jcl:25-27].

## 8. Working-storage structures owned by CBACT04C

- `APPL-RESULT PIC S9(9) COMP` with 88s: `APPL-AOK VALUE 0`, `APPL-EOF VALUE 16` ● [app/cbl/CBACT04C.cbl:133-135]; values 8 (set before open/close ops, e.g. ● [app/cbl/CBACT04C.cbl:235]) and 12 (set on file-op error, e.g. ● [app/cbl/CBACT04C.cbl:240]) — meanings "in progress"/"error" inferred from usage ◐.
- `END-OF-FILE PIC X(01) VALUE 'N'` — flag values 'N'/'Y' ● [app/cbl/CBACT04C.cbl:137].
- `ABCODE PIC S9(9) BINARY` — set to 999 for the abend call ● [app/cbl/CBACT04C.cbl:138, 631]; `TIMING PIC S9(9) BINARY` — set 0, second arg of CEE3ABD ● [app/cbl/CBACT04C.cbl:139, 630, 632].
- `COBOL-TS` — `COB-YYYY X(04), COB-MM X(02), COB-DD X(02), COB-HH X(02), COB-MIN X(02), COB-SS X(02), COB-MIL X(02), COB-REST X(05)`; receives `FUNCTION CURRENT-DATE` ● [app/cbl/CBACT04C.cbl:141-149, 614].
- `DB2-FORMAT-TS PIC X(26)` and redefinition: `DB2-YYYY X(004)`, `DB2-STREEP-1 X`, `DB2-MM X(002)`, `DB2-STREEP-2 X`, `DB2-DD X(002)`, `DB2-STREEP-3 X`, `DB2-HH X(002)`, `DB2-DOT-1 X`, `DB2-MIN X(002)`, `DB2-DOT-2 X`, `DB2-SS X(002)`, `DB2-DOT-3 X`, `DB2-MIL 9(002)`, `DB2-REST X(004)` — separators '-'/'.' and `DB2-REST='0000'` filled at runtime ● [app/cbl/CBACT04C.cbl:150-165, 622-624]. ('STREEP' and trailing margin characters after the PICs are preserved verbatim.)
- `WS-MISC-VARS` ● [app/cbl/CBACT04C.cbl:166-170]:
  - `WS-LAST-ACCT-NUM PIC X(11) VALUE SPACES` — previous account id for break detection
  - `WS-MONTHLY-INT PIC S9(09)V99` — interest of the current category row
  - `WS-TOTAL-INT PIC S9(09)V99` — accumulated interest for the current account
  - `WS-FIRST-TIME PIC X(01) VALUE 'Y'` — flags the first account
- `WS-COUNTERS` ● [app/cbl/CBACT04C.cbl:171-173]:
  - `WS-RECORD-COUNT PIC 9(09) VALUE 0` — incremented per record, never consumed ● [app/cbl/CBACT04C.cbl:172, 192]
  - `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` — transaction id counter, +1 per written transaction ● [app/cbl/CBACT04C.cbl:173, 474]
- `IO-STATUS` (`IO-STAT1`, `IO-STAT2 PIC X`) ● [app/cbl/CBACT04C.cbl:122-124]; `TWO-BYTES-BINARY PIC 9(4) BINARY` redefined as `TWO-BYTES-LEFT/RIGHT PIC X` ● [app/cbl/CBACT04C.cbl:125-128]; `IO-STATUS-04` (`IO-STATUS-0401 PIC 9 VALUE 0`, `IO-STATUS-0403 PIC 999 VALUE 0`) ● [app/cbl/CBACT04C.cbl:129-131] — status decode for display ● [app/cbl/CBACT04C.cbl:635-648].
- File status two-byte fields per file: `TCATBALF-STATUS` ● [app/cbl/CBACT04C.cbl:98-100], `XREFFILE-STATUS` ● [app/cbl/CBACT04C.cbl:103-105], `DISCGRP-STATUS` ● [app/cbl/CBACT04C.cbl:108-110], `ACCTFILE-STATUS` ● [app/cbl/CBACT04C.cbl:113-115], `TRANFILE-STATUS` ● [app/cbl/CBACT04C.cbl:118-120].

## 9. LINKAGE — `EXTERNAL-PARMS` ● [app/cbl/CBACT04C.cbl:176-178]

- `PARM-LENGTH PIC S9(04) COMP` — never referenced in the procedure division ● [app/cbl/CBACT04C.cbl:177]
- `PARM-DATE PIC X(10)` — receives JCL PARM '2022071800'; feeds only the TRAN-ID prefix ● [app/cbl/CBACT04C.cbl:178, 476-480; app/jcl/INTCALC.jcl:22]

## 10. Valid values and constants observed in this unit

- File statuses handled: '00' success, '10' EOF (TCATBALF only), '23' record not found (tolerated for DISCGRP first read only) ● [app/cbl/CBACT04C.cbl:327-335, 422, 436].
- Hard-coded constants written: `TRAN-TYPE-CD='01'`, `TRAN-CAT-CD='05'`, `TRAN-SOURCE='System'`, `TRAN-DESC` prefix 'Int. for a/c ', fallback group id 'DEFAULT' ● [app/cbl/CBACT04C.cbl:482-489, 437].
- Abend code: 999 via CEE3ABD ● [app/cbl/CBACT04C.cbl:631-632].
