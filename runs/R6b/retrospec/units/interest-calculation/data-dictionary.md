# interest-calculation — data dictionary (packet interest-calculation.p1)

## TRAN-CAT-BAL-RECORD (transaction category balance) — RECLN 50 ●
Defined in [app/cpy/CVTRA01Y.cpy:4-10]; RECLN 50 per header comment
[app/cpy/CVTRA01Y.cpy:2]; field sum 11+2+4+11+22 = 50.

| Field | PIC | Offset (1-based) | Role |
|---|---|---|---|
| `TRAN-CAT-KEY` | group | 1-17 | record key |
| `TRANCAT-ACCT-ID` | `9(11)` | 1-11 | account id |
| `TRANCAT-TYPE-CD` | `X(02)` | 12-13 | transaction type code |
| `TRANCAT-CD` | `9(04)` | 14-17 | transaction category code |
| `TRAN-CAT-BAL` | `S9(09)V99` | 18-28 | signed balance, 2 decimals — the operand of the interest formula [app/cbl/CBACT04C.cbl:465] |
| `FILLER` | `X(22)` | 29-50 | — |

FD mirror in the program: `FD-TRAN-CAT-BAL-RECORD` — `FD-TRAN-CAT-KEY`
(`FD-TRANCAT-ACCT-ID 9(11)`, `FD-TRANCAT-TYPE-CD X(02)`, `FD-TRANCAT-CD 9(04)`)
+ `FD-FD-TRAN-CAT-DATA PIC X(33)` [app/cbl/CBACT04C.cbl:61-67].
VSAM backing: `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`, KSDS, sequential access
[app/jcl/INTCALC.jcl:27-28; app/cbl/CBACT04C.cbl:28-32]. Order of records
drives the run (read strictly sequentially) [app/cbl/CBACT04C.cbl:326].

## DIS-GROUP-RECORD (disclosure group / rate table) — RECLN 50 ●
Defined in [app/cpy/CVTRA02Y.cpy:4-10]; RECLN 50 per header comment
[app/cpy/CVTRA02Y.cpy:2]; field sum 10+2+4+6+28 = 50.

| Field | PIC | Offset (1-based) | Role |
|---|---|---|---|
| `DIS-GROUP-KEY` | group | 1-16 | record key |
| `DIS-ACCT-GROUP-ID` | `X(10)` | 1-10 | account group id; valid seed values `A000000000`, `DEFAULT`, `ZEROAPR` [app/data/ASCII/discgrp.txt:1, 18, 35] |
| `DIS-TRAN-TYPE-CD` | `X(02)` | 11-12 | transaction type; seed values `01`-`07` [app/data/ASCII/discgrp.txt:1-17] |
| `DIS-TRAN-CAT-CD` | `9(04)` | 13-16 | transaction category; seed values `0001`-`0004` [app/data/ASCII/discgrp.txt:1-17] |
| `DIS-INT-RATE` | `S9(04)V99` | 17-22 | signed 4+2 numeric rate field [app/cpy/CVTRA02Y.cpy:9]; numeric scale ("annual percentage") is inferred, not stated ○; **seed rows (cols 17-22) read `00000{` / `00150{` / `00250{` — byte 22 is `{`, a non-digit inside this field** [app/data/ASCII/discgrp.txt:1-51] ●; if REPROed verbatim [app/jcl/DISCGRP.jcl:61] the runtime value is undefined ○; value `0` gates interest computation [app/cbl/CBACT04C.cbl:214] |
| `FILLER` | `X(28)` | 23-50 | filler; cols 23-50 are `0` in all seed rows — the `{` character is at byte **22**, i.e. in `DIS-INT-RATE`, not here [app/data/ASCII/discgrp.txt:1-51; app/cpy/CVTRA02Y.cpy:10] ● |

FD mirror in the program: `FD-DISCGRP-REC` — `FD-DISCGRP-KEY`
(`FD-DIS-ACCT-GROUP-ID X(10)`, `FD-DIS-TRAN-TYPE-CD X(02)`,
`FD-DIS-TRAN-CAT-CD 9(04)`) + `FD-DISCGRP-DATA PIC X(34)`
[app/cbl/CBACT04C.cbl:76-82].
VSAM backing: `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`, KSDS, `KEYS(16 0)`,
`RECORDSIZE(50 50)`, volume `AWSHJ1` [app/jcl/DISCGRP.jcl:36-49;
app/jcl/INTCALC.jcl:35-36]. Key = `DIS-ACCT-GROUP-ID(10) | DIS-TRAN-TYPE-CD(2)
| DIS-TRAN-CAT-CD(4)` [app/cbl/CBACT04C.cbl:78-81].

## FD-XREFFILE-REC (card cross-reference) ●
[app/cbl/CBACT04C.cbl:69-74] — `FD-XREF-CARD-NUM PIC X(16)` (primary key,
[app/cbl/CBACT04C.cbl:37]), `FD-XREF-CUST-NUM PIC 9(09)`, `FD-XREF-ACCT-ID
PIC 9(11)` (alternate key, [app/cbl/CBACT04C.cbl:38]), `FD-XREF-FILLER PIC
X(14)`. Read on `KEY IS FD-XREF-ACCT-ID` to obtain the card number for the
transaction record [app/cbl/CBACT04C.cbl:393-398, 495]. VSAM backing:
`AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` plus alternate-index path member
`AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` [app/jcl/INTCALC.jcl:29-32].

## FD-ACCTFILE-REC (account master) ●
[app/cbl/CBACT04C.cbl:84-87] — `FD-ACCT-ID PIC 9(11)` (key,
[app/cbl/CBACT04C.cbl:43-44]), `FD-ACCT-DATA PIC X(289)`; record length 300.
Read I-O, rewritten in `1050-UPDATE-ACCOUNT` [app/cbl/CBACT04C.cbl:291, 356].
**Read mechanism note:** `1100-GET-ACCT-DATA` issues `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` with only `INVALID KEY END-READ` — **no `KEY IS` phrase** [app/cbl/CBACT04C.cbl:373-376], unlike `1110-GET-XREF-DATA` which explicitly uses `KEY IS FD-XREF-ACCT-ID` [app/cbl/CBACT04C.cbl:394-395]. The SELECT for this file is `ACCESS MODE IS RANDOM` with `RECORD KEY IS FD-ACCT-ID` [app/cbl/CBACT04C.cbl:41-45]; the program `MOVE TRANCAT-ACCT-ID TO FD-ACCT-ID` immediately before the call [app/cbl/CBACT04C.cbl:202] — a keyed lookup is the clear intent ◐, but the effective key is not written as a `KEY IS` clause in the `READ` itself and is not proven from the statements visible here ○.
Fields `ACCT-GROUP-ID`, `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`,
`ACCT-CURR-CYC-DEBIT` used by the program are defined in copybook `CVACT01Y`
(outside this packet) [app/cbl/CBACT04C.cbl:112, 210, 352-354]. VSAM backing:
`AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` [app/jcl/INTCALC.jcl:33-34]. ○ The layout
of the 289 data bytes is not in this packet.

## FD-TRANFILE-REC (written transaction) ●
[app/cbl/CBACT04C.cbl:89-92] — `FD-TRANS-ID PIC X(16)` (composed `PARM-DATE(10)
+ WS-TRANID-SUFFIX(6)`, [app/cbl/CBACT04C.cbl:476-480]), `FD-ACCT-DATA PIC
X(334)` (same identifier as the account-master field — shadowing, see
questions). Structured `TRAN-RECORD` (fields `TRAN-TYPE-CD`, `TRAN-CAT-CD`,
`TRAN-SOURCE`, `TRAN-DESC`, `TRAN-AMT`, `TRAN-MERCHANT-ID/NAME/CITY/ZIP`,
`TRAN-CARD-NUM`, `TRAN-ORIG-TS`, `TRAN-PROC-TS`) lives in copybook `CVTRA05Y`
(outside this packet) [app/cbl/CBACT04C.cbl:117, 482-498]. Written RECFM=F,
LRECL=350, to `AWS.M2.CARDDEMO.SYSTRAN(+1)` [app/jcl/INTCALC.jcl:37-41].

## Working storage (CBACT04C) ● [app/cbl/CBACT04C.cbl:122-178]

| Item | PIC | Notes |
|---|---|---|
| `APPL-RESULT` | `S9(9) COMP`, `88 APPL-AOK VALUE 0`, `88 APPL-EOF VALUE 16` | [app/cbl/CBACT04C.cbl:133-135] |
 | `END-OF-FILE` | `X(01) VALUE 'N'` | loop sentinel [app/cbl/CBACT04C.cbl:137] |
 | `ABCODE` | `S9(9) BINARY` | code value passed to the abnormal-termination service: `MOVE 999 TO ABCODE` then `CALL 'CEE3ABD' USING ABCODE, TIMING` [app/cbl/CBACT04C.cbl:138, 631-632] ● |
 | `TIMING` | `S9(9) BINARY` | timing value passed alongside `ABCODE` in the same call: `MOVE 0 TO TIMING` then `CALL 'CEE3ABD' USING ABCODE, TIMING` [app/cbl/CBACT04C.cbl:139, 630-632] ● |
 | `WS-LAST-ACCT-NUM` | `X(11) VALUE SPACES` | account-change detector [app/cbl/CBACT04C.cbl:167] |
| `WS-MONTHLY-INT` / `WS-TOTAL-INT` | `S9(09)V99` | [app/cbl/CBACT04C.cbl:168-169] |
| `WS-FIRST-TIME` | `X(01) VALUE 'Y'` | suppress first flush [app/cbl/CBACT04C.cbl:170] |
| `WS-RECORD-COUNT` | `9(09) VALUE 0` | incremented [app/cbl/CBACT04C.cbl:192], never read or displayed anywhere — dead working item ● [app/cbl/CBACT04C.cbl:172] |
| `WS-TRANID-SUFFIX` | `9(06) VALUE 0` | incremented without bound/overflow guard [app/cbl/CBACT04C.cbl:474]; wraps past `999999`, repeating `TRAN-ID` [app/cbl/CBACT04C.cbl:474-480] ● |
 | `COBOL-TS` | `YYYY(4) MM(2) DD(2) HH(2) MIN(2) SS(2) MIL(2) REST(5)` component layout | holds `FUNCTION CURRENT-DATE` [app/cbl/CBACT04C.cbl:141-149, 614] |
  | `COB-REST` | `X(05)` | 8th (final) component of the `COBOL-TS` record [app/cbl/CBACT04C.cbl:149]; the record is 21 bytes total (`YYYY 4 + MM 2 + DD 2 + HH 2 + MIN 2 + SS 2 + MIL 2 + REST 5`) so a `MOVE FUNCTION CURRENT-DATE TO COBOL-TS` [app/cbl/CBACT04C.cbl:614, 141-149] that fills `COB-REST` writes 5 bytes into it ●. The *length and left/right alignment* of the `FUNCTION CURRENT-DATE` value itself, and whether its tail represents fractional-seconds sub-digits beyond `COB-MIL`, is platform/runtime-defined and **not established** by this unit's sources ○. What the source does prove: `Z-GET-DB2-FORMAT-TIMESTAMP` never moves `COB-REST` — it transfers only `COB-YYYY/COB-MM/COB-DD/COB-HH/COB-MIN/COB-SS/COB-MIL` and hard-fills `DB2-REST` with the literal `'0000'` — so all five `COB-REST` bytes are dropped from the emitted `DB2-FORMAT-TS` [app/cbl/CBACT04C.cbl:614-622] ●.
| `DB2-FORMAT-TS` | `X(26)` | target of `Z-GET-DB2-FORMAT-TIMESTAMP`; **format actually built by the code**: `YYYY(4) '-' MM(2) '-' DD(2) '-' HH(2) '.' MIN(2) '.' SS(2) '.' MIL(2) '0000'(4)` = `YYYY-MM-DD-HH.MIN.SS.MM0000` [app/cbl/CBACT04C.cbl:151-165, 613-624] ●. The source comment at [app/cbl/CBACT04C.cbl:140] says `EEEE-MM-DD-UU.MM.SS.HH0000`, which does not match the bytes the code emits (hour position, separators) ● |
| `DB2-YYYY`, `DB2-MM`, `DB2-DD`, `DB2-HH`, `DB2-MIN`, `DB2-SS`, `DB2-MIL` | `X(004)`/`X(002)`/`X(002)`/`X(002)`/`X(002)`/`X(002)`/`9(002)` | components of `DB2-FORMAT-TS` via `FILLER REDEFINES DB2-FORMAT-TS`; `DB2-MIL` is `PIC 9(002)` — it only stores the two leading digits of the millisecond component of `COB-MIL PIC X(02)`, the rest is dropped (moved from `COB-MIL` [app/cbl/CBACT04C.cbl:621, 148, 164]) ● |
| `DB2-STREEP-1/-2/-3`, `DB2-DOT-1/-2/-3` | `X` | separators; the code `MOVE '-' TO DB2-STREEP-1/2/3` [app/cbl/CBACT04C.cbl:623, 153, 155, 157] and `MOVE '.' TO DB2-DOT-1/2/3` [app/cbl/CBACT04C.cbl:624, 159, 161, 163] — three dashes separate the date+hour fields, three dots separate the minute/second/millisecond fields ● |
| `DB2-REST` | `X(04)` | filled with literal `'0000'` [app/cbl/CBACT04C.cbl:165, 622]; 4-byte zero tail of the emitted format ● |
| `IO-STATUS` (group) | `IO-STAT1 PIC X`, `IO-STAT2 PIC X` | 2-char file-status scratch; written by error paths as `MOVE <file>-STATUS TO IO-STATUS` before display (e.g. [app/cbl/CBACT04C.cbl:366, 387, 408, 432, 606]); read by `9910-DISPLAY-IO-STATUS` [app/cbl/CBACT04C.cbl:122-124, 635-648] |
| `TWO-BYTES-BINARY` | `PIC 9(4) BINARY` | scratch **2-byte** binary numeric (a `PIC 9(4) BINARY` value occupies 2 bytes) used to numerically convert `IO-STAT2` in the special-format branch of `9910-DISPLAY-IO-STATUS` [app/cbl/CBACT04C.cbl:125, 639-641]: `MOVE 0 TO TWO-BYTES-BINARY` then `MOVE IO-STAT2 TO TWO-BYTES-RIGHT` [app/cbl/CBACT04C.cbl:640] ● |
| `TWO-BYTES-ALPHA` (group, `REDEFINES TWO-BYTES-BINARY`) | `TWO-BYTES-LEFT PIC X`, `TWO-BYTES-RIGHT PIC X` | byte-level view of the same **2 bytes** as `TWO-BYTES-BINARY` (exactly 2 bytes: `TWO-BYTES-LEFT PIC X` + `TWO-BYTES-RIGHT PIC X`) [app/cbl/CBACT04C.cbl:126-128]; only the low-order byte slot `TWO-BYTES-RIGHT` is written (from `IO-STAT2`) so the resulting 2-byte value keeps the status value in its low 8 bits and the high byte `TWO-BYTES-LEFT` zero [app/cbl/CBACT04C.cbl:126-128, 640] ● |
| `IO-STATUS-04` (group) | `IO-STATUS-0401 PIC 9 VALUE 0`, `IO-STATUS-0403 PIC 999 VALUE 0` | formatted 4-digit display value of the file status, zero-padded: `IO-STATUS-0401` is a high (hundreds) digit, `IO-STATUS-0403` the low three; `DISPLAY 'FILE STATUS IS: NNNN' IO-STATUS-04` prints it as 4 digits [app/cbl/CBACT04C.cbl:129-131, 642, 646] |
| `PARM-DATE` | `X(10)` (linkage) | run date stamp [app/cbl/CBACT04C.cbl:178; app/jcl/INTCALC.jcl:22] |
| `PARM-LENGTH` | `S9(04) COMP` (linkage) | declared in `EXTERNAL-PARMS` [app/cbl/CBACT04C.cbl:177] but **never referenced** anywhere in the source — dead linkage item ● (see analysis.md anomaly list) |

Status variables (2 chars each, `<NAME>-STAT1`/`-STAT2` `PIC X`):
`TCATBALF-STATUS` [app/cbl/CBACT04C.cbl:98-100], `XREFFILE-STATUS`
[app/cbl/CBACT04C.cbl:103-105], `DISCGRP-STATUS` [app/cbl/CBACT04C.cbl:108-110],
`ACCTFILE-STATUS` [app/cbl/CBACT04C.cbl:113-115], `TRANFILE-STATUS`
[app/cbl/CBACT04C.cbl:118-120].
