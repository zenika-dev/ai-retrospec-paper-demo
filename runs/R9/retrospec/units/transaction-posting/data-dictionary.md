# transaction-posting — data dictionary

Single-packet unit: all structures owned or written by the packet's files, with verbatim field names and native notation. Out-of-packet layouts referenced by the programs are listed at the end (§8).

## 1. `TRAN-RECORD` — transaction master record (owned: `CVTRA05Y`)

RECLN = 350 ● [app/cpy/CVTRA05Y.cpy:2-18]. Written to the transaction master via `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` ● [app/cbl/CBTRN02C.cbl:564]; the VSAM cluster is defined `RECORDSIZE(350 350)`, `KEYS(16 0)` ● [app/jcl/TRANFILE.jcl:53-54].

| Field | PIC | Bytes | Pos (1-based) | Anchor |
|---|---|---|---|---|
| `TRAN-ID` | `X(16)` | 16 | 1 | ● [app/cpy/CVTRA05Y.cpy:5] |
| `TRAN-TYPE-CD` | `X(02)` | 2 | 17 | ● [app/cpy/CVTRA05Y.cpy:6] |
| `TRAN-CAT-CD` | `9(04)` | 4 | 19 | ● [app/cpy/CVTRA05Y.cpy:7] |
| `TRAN-SOURCE` | `X(10)` | 10 | 23 | ● [app/cpy/CVTRA05Y.cpy:8] |
| `TRAN-DESC` | `X(100)` | 100 | 33 | ● [app/cpy/CVTRA05Y.cpy:9] |
| `TRAN-AMT` | `S9(09)V99` | 11 | 133 | ● [app/cpy/CVTRA05Y.cpy:10] |
| `TRAN-MERCHANT-ID` | `9(09)` | 9 | 144 | ● [app/cpy/CVTRA05Y.cpy:11] |
| `TRAN-MERCHANT-NAME` | `X(50)` | 50 | 153 | ● [app/cpy/CVTRA05Y.cpy:12] |
| `TRAN-MERCHANT-CITY` | `X(50)` | 50 | 203 | ● [app/cpy/CVTRA05Y.cpy:13] |
| `TRAN-MERCHANT-ZIP` | `X(10)` | 10 | 253 | ● [app/cpy/CVTRA05Y.cpy:14] |
| `TRAN-CARD-NUM` | `X(16)` | 16 | 263 | ● [app/cpy/CVTRA05Y.cpy:15] |
| `TRAN-ORIG-TS` | `X(26)` | 26 | 279 | ● [app/cpy/CVTRA05Y.cpy:16] |
| `TRAN-PROC-TS` | `X(26)` | 26 | 305 | ● [app/cpy/CVTRA05Y.cpy:17] |
| `FILLER` | `X(20)` | 20 | 331 | ● [app/cpy/CVTRA05Y.cpy:18] |

Positions are ◐ derived by summing the PIC lengths (used for the AIX key math in analysis.md); the AIX on this record is `KEYS(26 304)` = `TRAN-PROC-TS` at 0-based displacement 304 ● [app/jcl/TRANFILE.jcl:84] [app/jcl/TRANFILE.jcl:76-78]. Key of the base cluster: `TRAN-ID` (16 bytes, offset 0) ● [app/jcl/TRANFILE.jcl:53].

## 2. `DALYTRAN-RECORD` — daily transaction record (owned: `CVTRA06Y`)

RECLN = 350 ● [app/cpy/CVTRA06Y.cpy:2-18]. Same field order and PICs as `TRAN-RECORD` with `DALYTRAN-` prefixes: `DALYTRAN-ID` X(16), `DALYTRAN-TYPE-CD` X(02), `DALYTRAN-CAT-CD` 9(04), `DALYTRAN-SOURCE` X(10), `DALYTRAN-DESC` X(100), `DALYTRAN-AMT` S9(09)V99, `DALYTRAN-MERCHANT-ID` 9(09), `DALYTRAN-MERCHANT-NAME` X(50), `DALYTRAN-MERCHANT-CITY` X(50), `DALYTRAN-MERCHANT-ZIP` X(10), `DALYTRAN-CARD-NUM` X(16), `DALYTRAN-ORIG-TS` X(26), `DALYTRAN-PROC-TS` X(26), `FILLER` X(20) ● [app/cpy/CVTRA06Y.cpy:5-18]. Filled by `READ DALYTRAN-FILE INTO DALYTRAN-RECORD` in both programs ● [app/cbl/CBTRN01C.cbl:203] [app/cbl/CBTRN02C.cbl:346]. Its file (`AWS.M2.CARDDEMO.DALYTRAN.PS`) is a flat sequential file of 350-byte records ◐ [app/jcl/POSTTRAN.jcl:30-31] (RECFM/LRECL of the PS dataset itself is not declared in this packet).

## 3. FD records declared in the programs

### 3.1 `CBTRN01C` file section ● [app/cbl/CBTRN01C.cbl:66-94]

| Record | File (DD) | Key | Fields | Anchor |
|---|---|---|---|---|
| `FD-TRAN-RECORD` | `DALYTRAN-FILE` (`DALYTRAN`) | — (seq.) | `FD-TRAN-ID` X(16), `FD-CUST-DATA` X(334) — 350 | ● [app/cbl/CBTRN01C.cbl:66-69] |
| `FD-CUSTFILE-REC` | `CUSTOMER-FILE` (`CUSTFILE`) | `FD-CUST-ID` | `FD-CUST-ID` 9(09), `FD-CUST-DATA` X(491) — 500 | ● [app/cbl/CBTRN01C.cbl:71-74] |
| `FD-XREFFILE-REC` | `XREF-FILE` (`XREFFILE`) | `FD-XREF-CARD-NUM` | `FD-XREF-CARD-NUM` X(16), `FD-XREF-DATA` X(34) — 50 | ● [app/cbl/CBTRN01C.cbl:76-79] |
| `FD-CARDFILE-REC` | `CARD-FILE` (`CARDFILE`) | `FD-CARD-NUM` | `FD-CARD-NUM` X(16), `FD-CARD-DATA` X(134) — 150 | ● [app/cbl/CBTRN01C.cbl:81-84] |
| `FD-ACCTFILE-REC` | `ACCOUNT-FILE` (`ACCTFILE`) | `FD-ACCT-ID` | `FD-ACCT-ID` 9(11), `FD-ACCT-DATA` X(289) — 300 | ● [app/cbl/CBTRN01C.cbl:86-89] |
| `FD-TRANFILE-REC` | `TRANSACT-FILE` (`TRANFILE`) | `FD-TRANS-ID` | `FD-TRANS-ID` X(16), `FD-ACCT-DATA` X(334) — 350 | ● [app/cbl/CBTRN01C.cbl:91-94] |

### 3.2 `CBTRN02C` file section ● [app/cbl/CBTRN02C.cbl:66-97]

`FD-TRAN-RECORD`, `FD-TRANFILE-REC`, `FD-XREFFILE-REC`, `FD-ACCTFILE-REC` are declared with identical layouts to §3.1 ● [app/cbl/CBTRN02C.cbl:66-79] [app/cbl/CBTRN02C.cbl:86-89] [app/cbl/CBTRN02C.cbl:71-74]. Additions:

| Record | File (DD) | Key | Fields | Anchor |
|---|---|---|---|---|
| `FD-REJS-RECORD` | `DALYREJS-FILE` (`DALYREJS`) | — (seq., OUTPUT) | `FD-REJECT-RECORD` X(350), `FD-VALIDATION-TRAILER` X(80) — 430 | ● [app/cbl/CBTRN02C.cbl:81-84] |
| `FD-TRAN-CAT-BAL-RECORD` | `TCATBAL-FILE` (`TCATBALF`) | `FD-TRAN-CAT-KEY` | `FD-TRAN-CAT-KEY`: `FD-TRANCAT-ACCT-ID` 9(11), `FD-TRANCAT-TYPE-CD` X(02), `FD-TRANCAT-CD` 9(04); `FD-FD-TRAN-CAT-DATA` X(33) — 50 | ● [app/cbl/CBTRN02C.cbl:91-97] |

- ● The reject file's `LRECL=430` in the JCL matches `FD-REJS-RECORD` [app/jcl/POSTTRAN.jcl:36].
- ● `FD-TRAN-CAT-KEY` (11+2+4 = 16 bytes at offset 0) mirrors the `TCATBALF` record key owned by `CVTRA01Y` (interest unit, canonical registry) — same subfield names with `FD-` prefixes ◐ [app/cbl/CBTRN02C.cbl:93-96].

Naming preserved verbatim: the DALYTRAN and transaction-master data areas are named `FD-CUST-DATA` / `FD-ACCT-DATA` respectively — misleading names inherited from the account/customer layouts, identical to the name-reuse recorded in the canonical registry for `CBACT04C` ● [app/cbl/CBTRN01C.cbl:69] [app/cbl/CBTRN01C.cbl:94] [app/cbl/CBTRN02C.cbl:69] [app/cbl/CBTRN02C.cbl:74].

## 4. Working-storage structures

### 4.1 File-status fields (both programs)

Two-byte statuses per file: `DALYTRAN-STATUS` (`DALYTRAN-STAT1/STAT2` X each) ● [app/cbl/CBTRN01C.cbl:100-102] [app/cbl/CBTRN02C.cbl:103-105]; `CUSTFILE-STATUS` ● [app/cbl/CBTRN01C.cbl:105-107]; `XREFFILE-STATUS` ● [app/cbl/CBTRN01C.cbl:110-112] [app/cbl/CBTRN02C.cbl:113-115]; `CARDFILE-STATUS` ● [app/cbl/CBTRN01C.cbl:115-117]; `ACCTFILE-STATUS` ● [app/cbl/CBTRN01C.cbl:120-122] [app/cbl/CBTRN02C.cbl:122-124]; `TRANFILE-STATUS` ● [app/cbl/CBTRN01C.cbl:125-127] [app/cbl/CBTRN02C.cbl:108-110]; `DALYREJS-STATUS` ● [app/cbl/CBTRN02C.cbl:117-119]; `TCATBALF-STATUS` ● [app/cbl/CBTRN02C.cbl:127-129].

### 4.2 Common structures

- `IO-STATUS` (`IO-STAT1`, `IO-STAT2` PIC X each) ● [app/cbl/CBTRN01C.cbl:129-131] [app/cbl/CBTRN02C.cbl:131-133].
- `TWO-BYTES-BINARY` `PIC 9(4) BINARY` redefined as `TWO-BYTES-LEFT`/`TWO-BYTES-RIGHT` PIC X each (binary unpack of status byte 2) ● [app/cbl/CBTRN01C.cbl:133-136] [app/cbl/CBTRN02C.cbl:134-137].
- `IO-STATUS-04`: `IO-STATUS-0401` `PIC 9 VALUE 0`, `IO-STATUS-0403` `PIC 999 VALUE 0` (displayed as `FILE STATUS IS: NNNN`) ● [app/cbl/CBTRN01C.cbl:138-140] [app/cbl/CBTRN02C.cbl:138-140].
- `APPL-RESULT` `PIC S9(9) COMP` with level-88s `APPL-AOK VALUE 0`, `APPL-EOF VALUE 16` ● [app/cbl/CBTRN01C.cbl:142-144] [app/cbl/CBTRN02C.cbl:142-144].
- `ABCODE`, `TIMING` `PIC S9(9) BINARY` (abend operands, code 999) ● [app/cbl/CBTRN01C.cbl:147-148] [app/cbl/CBTRN02C.cbl:147-148].

### 4.3 `CBTRN01C`-specific

- `END-OF-DAILY-TRANS-FILE` `PIC X(01) VALUE 'N'` ● [app/cbl/CBTRN01C.cbl:146].
- `WS-MISC-VARIABLES`: `WS-XREF-READ-STATUS` `PIC 9(04)`, `WS-ACCT-READ-STATUS` `PIC 9(04)` — 0 = ok, 4 = invalid key ● [app/cbl/CBTRN01C.cbl:149-151] [app/cbl/CBTRN01C.cbl:233] [app/cbl/CBTRN01C.cbl:247].
- Copybooks brought into WS: `CVTRA06Y` [app/cbl/CBTRN01C.cbl:99], `CVCUS01Y` [app/cbl/CBTRN01C.cbl:104], `CVACT03Y` [app/cbl/CBTRN01C.cbl:109], `CVACT02Y` [app/cbl/CBTRN01C.cbl:114], `CVACT01Y` [app/cbl/CBTRN01C.cbl:119], `CVTRA05Y` [app/cbl/CBTRN01C.cbl:124] ● (layouts out of packet, §8).

### 4.4 `CBTRN02C`-specific

- `END-OF-FILE` `PIC X(01) VALUE 'N'` ● [app/cbl/CBTRN02C.cbl:146].
- `COBOL-TS` (21 bytes from `FUNCTION CURRENT-DATE`): `COB-YYYY` X(04), `COB-MM` X(02), `COB-DD` X(02), `COB-HH` X(02), `COB-MIN` X(02), `COB-SS` X(02), `COB-MIL` X(02), `COB-REST` X(05) ● [app/cbl/CBTRN02C.cbl:149-158] [app/cbl/CBTRN02C.cbl:693].
- `DB2-FORMAT-TS` `PIC X(26)` with redefines: `DB2-YYYY` X(004), `DB2-STREEP-1` X (`'-'`), `DB2-MM` X(002), `DB2-STREEP-2` X, `DB2-DD` X(002), `DB2-STREEP-3` X, `DB2-HH` X(002), `DB2-DOT-1` X (`'.'`), `DB2-MIN` X(002), `DB2-DOT-2` X, `DB2-SS` X(002), `DB2-DOT-3` X, `DB2-MIL` 9(002), `DB2-REST` X(004) (set to literal `'0000'`) — net format `YYYY-MM-DD-HH.MIN.SS.hh0000` ● [app/cbl/CBTRN02C.cbl:159-174] [app/cbl/CBTRN02C.cbl:692-705].
- `REJECT-RECORD` (430 bytes): `REJECT-TRAN-DATA` X(350), `VALIDATION-TRAILER` X(80) ● [app/cbl/CBTRN02C.cbl:176-178].
- `WS-VALIDATION-TRAILER` (80 bytes): `WS-VALIDATION-FAIL-REASON` `PIC 9(04)`, `WS-VALIDATION-FAIL-REASON-DESC` `PIC X(76)` ● [app/cbl/CBTRN02C.cbl:180-182].
- `WS-COUNTERS`: `WS-TRANSACTION-COUNT` `PIC 9(09) VALUE 0`, `WS-REJECT-COUNT` `PIC 9(09) VALUE 0`, `WS-TEMP-BAL` `PIC S9(09)V99` ● [app/cbl/CBTRN02C.cbl:184-187].
- `WS-FLAGS`: `WS-CREATE-TRANCAT-REC` `PIC X(01) VALUE 'N'` (`'Y'` = TCATBAL row must be created) ● [app/cbl/CBTRN02C.cbl:189-190] [app/cbl/CBTRN02C.cbl:473-478].
- Copybooks brought into WS: `CVTRA06Y` [app/cbl/CBTRN02C.cbl:102], `CVTRA05Y` [app/cbl/CBTRN02C.cbl:107], `CVACT03Y` [app/cbl/CBTRN02C.cbl:112], `CVACT01Y` [app/cbl/CBTRN02C.cbl:121], `CVTRA01Y` [app/cbl/CBTRN02C.cbl:126] ● (layouts out of packet, §8).

### 4.5 Validation reason codes (`WS-VALIDATION-FAIL-REASON`)

Unnamed literals (no named constants — recorded with anchors):

| Value | Meaning (verbatim description) | Anchor |
|---|---|---|
| `0` | valid | ● [app/cbl/CBTRN02C.cbl:208] [app/cbl/CBTRN02C.cbl:211] |
| `100` | `INVALID CARD NUMBER FOUND` | ● [app/cbl/CBTRN02C.cbl:385-387] |
| `101` | `ACCOUNT RECORD NOT FOUND` | ● [app/cbl/CBTRN02C.cbl:397-399] |
| `102` | `OVERLIMIT TRANSACTION` | ● [app/cbl/CBTRN02C.cbl:410-412] |
| `103` | `TRANSACTION RECEIVED AFTER ACCT EXPIRATION` | ● [app/cbl/CBTRN02C.cbl:417-419] |
| `109` | `ACCOUNT RECORD NOT FOUND` (account `REWRITE INVALID KEY`; never consumed — see analysis.md D7) | ● [app/cbl/CBTRN02C.cbl:554-559] |

## 5. Datasets and DD names used by the unit

| DD | Dataset | JCL | Anchor |
|---|---|---|---|
| `TRANFILE` | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (+ `.DATA`/`.INDEX` components) | POSTTRAN, TRANFILE, COMBTRAN (`TRANVSAM`) | ● [app/jcl/POSTTRAN.jcl:28-29] [app/jcl/TRANFILE.jcl:49-62] [app/jcl/COMBTRAN.jcl:45-46] |
| `DALYTRAN` | `AWS.M2.CARDDEMO.DALYTRAN.PS` | POSTTRAN | ● [app/jcl/POSTTRAN.jcl:30-31] |
| `XREFFILE` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | POSTTRAN | ● [app/jcl/POSTTRAN.jcl:32-33] |
| `DALYREJS` | `AWS.M2.CARDDEMO.DALYREJS(+1)` — GDG (LIMIT 5, SCRATCH), `RECFM=F,LRECL=430` | POSTTRAN, DALYREJS | ● [app/jcl/POSTTRAN.jcl:34-38] [app/jcl/DALYREJS.jcl:24-28] |
| `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | POSTTRAN | ● [app/jcl/POSTTRAN.jcl:39-40] |
| `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | POSTTRAN | ● [app/jcl/POSTTRAN.jcl:41-42] |
| `STEPLIB` | `AWS.M2.CARDDEMO.LOADLIB` | POSTTRAN | ● [app/jcl/POSTTRAN.jcl:24-25] |
| `SORTIN` | `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` ++ `AWS.M2.CARDDEMO.SYSTRAN(0)` | COMBTRAN | ● [app/jcl/COMBTRAN.jcl:23-26] |
| `SORTOUT` | `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` | COMBTRAN | ● [app/jcl/COMBTRAN.jcl:33-37] |
| `TRANSACT` (IDCAMS) | in: `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` (TRANFILE.jcl) / `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` (COMBTRAN.jcl) | TRANFILE, COMBTRAN | ● [app/jcl/TRANFILE.jcl:69-70] [app/jcl/COMBTRAN.jcl:43-44] |
| `TRANVSAM` | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (REPRO target) | TRANFILE, COMBTRAN | ● [app/jcl/TRANFILE.jcl:71-72] [app/jcl/COMBTRAN.jcl:45-46] |
| — | `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` (+ `.DATA`/`.INDEX`) and `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` | TRANFILE, TRANIDX | ● [app/jcl/TRANFILE.jcl:82-101] [app/jcl/TRANIDX.jcl:25-44] |

`SORTIN`/`SORTOUT`/`SYMNAMES`/`SYSIN`/`SYSOUT`/`SYSPRINT`/`ISFIN`/`ISFOUT`/`CMDOUT` are utility DDs ● [app/jcl/COMBTRAN.jcl:27-32] [app/jcl/TRANFILE.jcl:22-28].

## 6. Sort field definition (COMBTRAN)

`SYMNAMES`: `TRAN-ID,1,16,CH` (character field, position 1, length 16) ● [app/jcl/COMBTRAN.jcl:27-28]; `SORT FIELDS=(TRAN-ID,A)` — ascending on the transaction id ● [app/jcl/COMBTRAN.jcl:29-30].

## 7. IDCAMS definitions (keys and limits)

- ● KSDS `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`: `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(350 350)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED` [app/jcl/TRANFILE.jcl:49-62].
- ● AIX `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX`: `RELATE(...KSDS)`, `KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE`, `RECORDSIZE(350,350)`, `VOLUMES(AWSHJ1)`, `CYLINDERS(5,1)` [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANIDX.jcl:25-34].
- ● PATH `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` with `PATHENTRY(...AIX)` [app/jcl/TRANFILE.jcl:99-101] [app/jcl/TRANIDX.jcl:42-44].
- ● GDG `AWS.M2.CARDDEMO.DALYREJS`: `LIMIT(5)`, `SCRATCH` [app/jcl/DALYREJS.jcl:24-28].
- ● Deletes with `IF MAXCC LE 08 THEN SET MAXCC = 0` (idempotent re-create) [app/jcl/TRANFILE.jcl:35-40].

## 8. Cross-unit records referenced (layouts out of this packet)

Used by the programs via `COPY`, declared elsewhere (canonical registry attributes `CVACT01Y`/`CVACT03Y`/`CVTRA01Y` layouts to the interest and account units):

- `ACCOUNT-RECORD` (`COPY CVACT01Y`) — fields referenced here: `ACCT-ID` (CBTRN01C only), `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-CURR-BAL`, and `ACCT-EXPIRAION-DATE` (verbatim, typo preserved) ● usages: [app/cbl/CBTRN01C.cbl:119] [app/cbl/CBTRN02C.cbl:121] [app/cbl/CBTRN01C.cbl:175] [app/cbl/CBTRN01C.cbl:242] [app/cbl/CBTRN02C.cbl:403-407] [app/cbl/CBTRN02C.cbl:414] [app/cbl/CBTRN02C.cbl:547-552]. Layout ○ out of packet.
- `CARD-XREF-RECORD` (`COPY CVACT03Y`) — fields referenced: `XREF-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID` ● usages: [app/cbl/CBTRN01C.cbl:109] [app/cbl/CBTRN02C.cbl:112] [app/cbl/CBTRN01C.cbl:171-175] [app/cbl/CBTRN01C.cbl:228-238] [app/cbl/CBTRN02C.cbl:382-394]. Layout ○ out of packet.
- `TRAN-CAT-BAL-RECORD` (`COPY CVTRA01Y`) — fields referenced: `TRANCAT-ACCT-ID`, `TRANCAT-TYPE-CD`, `TRANCAT-CD`, `TRAN-CAT-BAL` ● usages: [app/cbl/CBTRN02C.cbl:126] [app/cbl/CBTRN02C.cbl:474] [app/cbl/CBTRN02C.cbl:504-508] [app/cbl/CBTRN02C.cbl:527]. Layout ◐ per canonical registry (`PIC S9(09)V99` balance, RECLN 50 — matches this FD's 50-byte mirror) [app/cbl/CBTRN02C.cbl:91-97].
- `CARD-RECORD` (`COPY CVACT02Y`) — `COPY` only, no field of it is referenced in either program ● [app/cbl/CBTRN01C.cbl:114]. Layout ○ out of packet.
- `CUSTOMER-RECORD` (`COPY CVCUS01Y`) — `COPY` only, no field referenced ● [app/cbl/CBTRN01C.cbl:104]. Layout ○ out of packet.
