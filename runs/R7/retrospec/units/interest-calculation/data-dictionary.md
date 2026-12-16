# data-dictionary.md — interest-calculation

Every record/structure this unit's packet files OWN or WRITE, with verbatim
field names, native-notation types, lengths, keys, and valid values. All
anchors point to the six packet files.

## Copybook structures (packet-owned)

### TRAN-CAT-BAL-RECORD (CVTRA01Y.cpy) — RECLN 50

Per-category account balance record. Input to CBACT04C (read from
TCATBAL-FILE). ● [app/cpy/CVTRA01Y.cpy:2-10]

```
01  TRAN-CAT-BAL-RECORD.
    05  TRAN-CAT-KEY.
       10 TRANCAT-ACCT-ID         PIC 9(11).       — account id (key part 1)
       10 TRANCAT-TYPE-CD          PIC X(02).       — transaction type code (key part 2)
       10 TRANCAT-CD               PIC 9(04).       — transaction category code (key part 3)
    05  TRAN-CAT-BAL               PIC S9(09)V99.  — signed balance (implicit 2 decimal places)
    05  FILLER                      PIC X(22).       — padding
```
● [app/cpy/CVTRA01Y.cpy:4-10]

**Key:** `TRAN-CAT-KEY` = (`TRANCAT-ACCT-ID`, `TRANCAT-TYPE-CD`, `TRANCAT-CD`)
— 17-byte composite key (11 + 2 + 4). ● [app/cpy/CVTRA01Y.cpy:5-8]

**Record length:** 50 bytes (11 + 2 + 4 + 9 + 2 + 22 = 50, accounting for
implicit decimal in PIC S9(09)V99 which is stored as 11 bytes). ◐
[app/cpy/CVTRA01Y.cpy:2]

### DIS-GROUP-RECORD (CVTRA02Y.cpy) — RECLN 50

Disclosure-group rate table record. Input to CBACT04C (read from DISCGRP-FILE).
● [app/cpy/CVTRA02Y.cpy:2-10]

```
01  DIS-GROUP-RECORD.
    05  DIS-GROUP-KEY.
       10 DIS-ACCT-GROUP-ID       PIC X(10).       — account group id (key part 1)
       10 DIS-TRAN-TYPE-CD          PIC X(02).       — transaction type code (key part 2)
       10 DIS-TRAN-CAT-CD           PIC 9(04).       — transaction category code (key part 3)
    05  DIS-INT-RATE                PIC S9(04)V99.  — interest rate (implicit 2 decimal places, signed)
    05  FILLER                      PIC X(28).       — padding
```
● [app/cpy/CVTRA02Y.cpy:4-10]

**Key:** `DIS-GROUP-KEY` = (`DIS-ACCT-GROUP-ID`, `DIS-TRAN-TYPE-CD`,
`DIS-TRAN-CAT-CD`) — 16-byte composite key (10 + 2 + 4). IDCAMS `KEYS(16 0)`.
● [app/cpy/CVTRA02Y.cpy:5-8, app/jcl/DISCGRP.jcl:40]

**Record length:** 50 bytes. ● [app/cpy/CVTRA02Y.cpy:2,
app/jcl/DISCGRP.jcl:41]

**Valid values (from seed data):**
- `DIS-ACCT-GROUP-ID`: `'A000000000'`, `'DEFAULT   '`, `'ZEROAPR   '`
  (left-justified, space-padded to 10 chars). ●
  [app/data/ASCII/discgrp.txt:1-51]
- `DIS-TRAN-TYPE-CD`: `'01'` through `'07'`. ●
  [app/data/ASCII/discgrp.txt:1-51]
- `DIS-TRAN-CAT-CD`: `0001`, `0002`, `0003`, `0004`. ●
  [app/data/ASCII/discgrp.txt:1-51]
- `DIS-INT-RATE`: `00000{` (0.00%), `00150{` (1.50%), `00250{` (2.50%) —
  all positive (overpunch `{`). ● [app/data/ASCII/discgrp.txt:1-51]
- `'DEFAULT'` is the runtime fallback value used when a group-specific lookup
  returns status `'23'`. ● [app/cbl/CBACT04C.cbl:437]

## Program-local FD records (CBACT04C.cbl)

### FD-TRAN-CAT-BAL-RECORD — TCATBAL file FD

```
01  FD-TRAN-CAT-BAL-RECORD.
    05 FD-TRAN-CAT-KEY.
       10 FD-TRANCAT-ACCT-ID      PIC 9(11).
       10 FD-TRANCAT-TYPE-CD      PIC X(02).
       10 FD-TRANCAT-CD           PIC 9(04).
    05 FD-FD-TRAN-CAT-DATA         PIC X(33).
```
● [app/cbl/CBACT04C.cbl:62-67]

**Key:** `FD-TRAN-CAT-KEY` = (`FD-TRANCAT-ACCT-ID`, `FD-TRANCAT-TYPE-CD`,
`FD-TRANCAT-CD`). ● [app/cbl/CBACT04C.cbl:63-66]

### FD-XREFFILE-REC — XREF file FD

```
01  FD-XREFFILE-REC.
    05 FD-XREF-CARD-NUM            PIC X(16).      — primary key: card number
    05 FD-XREF-CUST-NUM            PIC 9(09).      — customer number
    05 FD-XREF-ACCT-ID             PIC 9(11).      — alternate key: account id
    05 FD-XREF-FILLER               PIC X(14).
```
● [app/cbl/CBACT04C.cbl:70-74]

**Primary key:** `FD-XREF-CARD-NUM`. ● [app/cbl/CBACT04C.cbl:71]
**Alternate key:** `FD-XREF-ACCT-ID` — used in `1110-GET-XREF-DATA` for
reverse lookup (account → card). ● [app/cbl/CBACT04C.cbl:73, 38, 395]

### FD-DISCGRP-REC — DISCGRP file FD

```
01  FD-DISCGRP-REC.
    05 FD-DISCGRP-KEY.
       10 FD-DIS-ACCT-GROUP-ID    PIC X(10).
       10 FD-DIS-TRAN-TYPE-CD     PIC X(02).
       10 FD-DIS-TRAN-CAT-CD      PIC 9(04).
    05 FD-DISCGRP-DATA             PIC X(34).
```
● [app/cbl/CBACT04C.cbl:77-82]

**Key:** `FD-DISCGRP-KEY` = (`FD-DIS-ACCT-GROUP-ID`, `FD-DIS-TRAN-TYPE-CD`,
`FD-DIS-TRAN-CAT-CD`) — same 16-byte composite as `DIS-GROUP-KEY`. ●
[app/cbl/CBACT04C.cbl:78-81, app/cpy/CVTRA02Y.cpy:5-8]

### FD-ACCTFILE-REC — ACCOUNT file FD

```
01  FD-ACCTFILE-REC.
    05 FD-ACCT-ID                  PIC 9(11).      — account id (key)
    05 FD-ACCT-DATA                PIC X(289).      — rest of account record
```
● [app/cbl/CBACT04C.cbl:85-87]

**Key:** `FD-ACCT-ID`. ● [app/cbl/CBACT04C.cbl:86]

### FD-TRANFILE-REC — TRANSACT file FD

```
01  FD-TRANFILE-REC.
    05 FD-TRANS-ID                 PIC X(16).      — transaction id (key)
    05 FD-ACCT-DATA                PIC X(334).      — rest of transaction record
```
● [app/cbl/CBACT04C.cbl:90-92]

**File organization:** SEQUENTIAL (no key for access; written in order). ●
[app/cbl/CBACT04C.cbl:53-55]

## Working-storage variables (CBACT04C.cbl — owned by this program)

### File status variables

```
01  TCATBALF-STATUS.
    05 TCATBALF-STAT1   PIC X.
    05 TCATBALF-STAT2   PIC X.
01  XREFFILE-STATUS.
    05 XREFFILE-STAT1   PIC X.
    05 XREFFILE-STAT2   PIC X.
01  DISCGRP-STATUS.
    05 DISCGRP-STAT1    PIC X.
    05 DISCGRP-STAT2    PIC X.
01  ACCTFILE-STATUS.
    05 ACCTFILE-STAT1   PIC X.
    05 ACCTFILE-STAT2   PIC X.
01  TRANFILE-STATUS.
    05 TRANFILE-STAT1   PIC X.
    05 TRANFILE-STAT2   PIC X.
```
● [app/cbl/CBACT04C.cbl:98-120]

### I/O status display

```
01  IO-STATUS.
    05 IO-STAT1          PIC X.
    05 IO-STAT2          PIC X.
01  TWO-BYTES-BINARY     PIC 9(4) BINARY.
01  TWO-BYTES-ALPHA      REDEFINES TWO-BYTES-BINARY.
    05 TWO-BYTES-LEFT    PIC X.
    05 TWO-BYTES-RIGHT   PIC X.
01  IO-STATUS-04.
    05 IO-STATUS-0401    PIC 9   VALUE 0.
    05 IO-STATUS-0403    PIC 999 VALUE 0.
```
● [app/cbl/CBACT04C.cbl:122-131]

### Result/status flags

```
01  APPL-RESULT           PIC S9(9) COMP.
    88  APPL-AOK          VALUE 0.
    88  APPL-EOF          VALUE 16.
01  END-OF-FILE            PIC X(01)    VALUE 'N'.
01  ABCODE                 PIC S9(9) BINARY.
01  TIMING                 PIC S9(9) BINARY.
```
● [app/cbl/CBACT04C.cbl:133-139]

**88-levels:**
- `APPL-AOK` (value 0) — operation succeeded. ● [app/cbl/CBACT04C.cbl:134]
- `APPL-EOF` (value 16) — end of file reached. ● [app/cbl/CBACT04C.cbl:135]

### Timestamp staging

```
01  COBOL-TS.
    05 COB-YYYY          PIC X(04).
    05 COB-MM            PIC X(02).
    05 COB-DD            PIC X(02).
    05 COB-HH            PIC X(02).
    05 COB-MIN           PIC X(02).
    05 COB-SS            PIC X(02).
    05 COB-MIL           PIC X(02).
    05 COB-REST          PIC X(05).
01  DB2-FORMAT-TS          PIC X(26).
01  FILLER REDEFINES DB2-FORMAT-TS.
    06 DB2-YYYY           PIC X(004).          E
    06 DB2-STREEP-1       PIC X.               -
    06 DB2-MM             PIC X(002).           M
    06 DB2-STREEP-2       PIC X.               -
    06 DB2-DD             PIC X(002).           D
    06 DB2-STREEP-3       PIC X.               -
    06 DB2-HH             PIC X(002).           U
    06 DB2-DOT-1          PIC X.
    06 DB2-MIN            PIC X(002).
    06 DB2-DOT-2          PIC X.
    06 DB2-SS             PIC X(002).
    06 DB2-DOT-3          PIC X.
    06 DB2-MIL            PIC 9(002).
    06 DB2-REST           PIC X(04).
```
● [app/cbl/CBACT04C.cbl:141-165]

Note: `DB2-STREEP-1/2/3` — the literal name `STREEP` is preserved verbatim
(per confidence.md rule 2); it appears to be a typo for "STREP" (separator).
● [app/cbl/CBACT04C.cbl:153, 155, 157]

### Computation variables

```
01  WS-MISC-VARS.
    05 WS-LAST-ACCT-NUM   PIC X(11) VALUE SPACES.    — previous account id for break detection
    05 WS-MONTHLY-INT     PIC S9(09)V99.              — per-category monthly interest
    05 WS-TOTAL-INT       PIC S9(09)V99.              — accumulated interest per account
    05 WS-FIRST-TIME      PIC X(01) VALUE 'Y'.        — first-account flag
01  WS-COUNTERS.
    05 WS-RECORD-COUNT    PIC 9(09) VALUE 0.          — record counter
    05 WS-TRANID-SUFFIX   PIC 9(06) VALUE 0.          — transaction id suffix
```
● [app/cbl/CBACT04C.cbl:166-173]

### Linkage section — EXTERNAL-PARMS

```
01  EXTERNAL-PARMS.
    05  PARM-LENGTH       PIC S9(04) COMP.
    05  PARM-DATE         PIC X(10).
```
● [app/cbl/CBACT04C.cbl:176-178]

**JCL value:** `PARM='2022071800'` — 10-character date string. ●
[app/jcl/INTCALC.jcl:22]

## Non-packet copybook structures (referenced but defined elsewhere)

The following structures are used by CBACT04C but defined in copybooks not in
this packet. Fields touched by this program are listed; full layouts are ○.

### ACCOUNT-RECORD (CVACT01Y.cpy — not in packet)

Fields touched by CBACT04C:
- `ACCT-ID` — read (via `FD-ACCT-ID` key) and used in `TRAN-DESC`. ●
  [app/cbl/CBACT04C.cbl:202, 486]
- `ACCT-GROUP-ID` — read and used to build the DISCGRP key. ●
  [app/cbl/CBACT04C.cbl:210]
- `ACCT-CURR-BAL` — updated: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`. ●
  [app/cbl/CBACT04C.cbl:352]
- `ACCT-CURR-CYC-CREDIT` — zeroed. ● [app/cbl/CBACT04C.cbl:353]
- `ACCT-CURR-CYC-DEBIT` — zeroed. ● [app/cbl/CBACT04C.cbl:354]
- Full layout ○ (copybook not in packet).

### CARD-XREF-RECORD (CVACT03Y.cpy — not in packet)

Fields touched by CBACT04C:
- `XREF-CARD-NUM` — read via alternate key `FD-XREF-ACCT-ID`, used in
  `TRAN-CARD-NUM`. ● [app/cbl/CBACT04C.cbl:394-395, 495]
- Full layout ○ (copybook not in packet).

### TRAN-RECORD (CVTRA05Y.cpy — not in packet)

Fields set by CBACT04C in `1300-B-WRITE-TX`:
- `TRAN-ID` — PARM-DATE || WS-TRANID-SUFFIX. ● [app/cbl/CBACT04C.cbl:476-480]
- `TRAN-TYPE-CD` — `'01'`. ● [app/cbl/CBACT04C.cbl:482]
- `TRAN-CAT-CD` — `'05'`. ● [app/cbl/CBACT04C.cbl:483]
- `TRAN-SOURCE` — `'System'`. ● [app/cbl/CBACT04C.cbl:484]
- `TRAN-DESC` — `'Int. for a/c ' || ACCT-ID`. ● [app/cbl/CBACT04C.cbl:485-489]
- `TRAN-AMT` — `WS-MONTHLY-INT`. ● [app/cbl/CBACT04C.cbl:490]
- `TRAN-MERCHANT-ID` — 0. ● [app/cbl/CBACT04C.cbl:491]
- `TRAN-MERCHANT-NAME` — SPACES. ● [app/cbl/CBACT04C.cbl:492]
- `TRAN-MERCHANT-CITY` — SPACES. ● [app/cbl/CBACT04C.cbl:493]
- `TRAN-MERCHANT-ZIP` — SPACES. ● [app/cbl/CBACT04C.cbl:494]
- `TRAN-CARD-NUM` — `XREF-CARD-NUM`. ● [app/cbl/CBACT04C.cbl:495]
- `TRAN-ORIG-TS` — `DB2-FORMAT-TS`. ● [app/cbl/CBACT04C.cbl:497]
- `TRAN-PROC-TS` — `DB2-FORMAT-TS`. ● [app/cbl/CBACT04C.cbl:498]
- Full layout ○ (copybook not in packet).

## File status codes used

| Status | Meaning | Handling |
|---|---|---|
| `'00'` | Success | Continue |
| `'10'` | End of file | Set `END-OF-FILE = 'Y'` (TCATBAL sequential read only) |
| `'23'` | Key not found | DISCGRP only: fallback to `'DEFAULT'` group; any other file: abend |

● [app/cbl/CBACT04C.cbl:327-334, 422-439, 373-391]

## Disclosure-group flat-file data (discgrp.txt)

### Record layout (flat, 50 bytes per row)

| Offset | Length | Field | Source PIC | Encoding |
|---|---|---|---|---|
| 1 | 10 | `DIS-ACCT-GROUP-ID` | X(10) | Left-justified, space-padded |
| 11 | 2 | `DIS-TRAN-TYPE-CD` | X(02) | Character |
| 13 | 4 | `DIS-TRAN-CAT-CD` | 9(04) | Numeric |
| 17 | 6 | `DIS-INT-RATE` | S9(04)V99 | Signed decimal, overpunch sign in last byte |
| 23 | 28 | `FILLER` | X(28) | All zeros in seed data |

● [app/cpy/CVTRA02Y.cpy:4-10, app/data/ASCII/discgrp.txt:1]

### Overpunch sign encoding

Last byte of `DIS-INT-RATE` field:
- `{` = +0 (positive, digit 0) — all rows in seed data use this. ●
  [app/data/ASCII/discgrp.txt:1-51]

### Rate values present in seed data

| Rate bytes | Numeric value | Meaning |
|---|---|---|
| `00000{` | 000.00 | 0.00% (ZEROAPR group, all type/cat combos) |
| `00150{` | 001.50 | 1.50% |
| `00250{` | 002.50 | 2.50% |

● [app/data/ASCII/discgrp.txt:1-51]
