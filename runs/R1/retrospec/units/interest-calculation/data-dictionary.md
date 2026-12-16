# Unit `interest-calculation` — Data dictionary

Every entry is verbatim from the source (names, PIC clauses, typos preserved).
`●` CONFIRMED · `◐` INFERRED · `○` GAP.
Byte offsets are computed from the declared PIC clauses (USAGE DISPLAY
throughout unless stated) and are `●` where the total matches the record length
declared in the copybook header or in the JCL.

---

## 1. `TRAN-CAT-BAL-RECORD` — transaction category balance (input, the driver)

`●` Copybook `CVTRA01Y`, header states `RECLN = 50`
[app/cpy/CVTRA01Y.cpy:1-3]. Layout [app/cpy/CVTRA01Y.cpy:4-10]:

| Field | PIC | Len | Offset | Meaning / notes |
|---|---|---|---|---|
| `TRAN-CAT-BAL-RECORD` | group | 50 | 1-50 | `●` [app/cpy/CVTRA01Y.cpy:4] |
| `TRAN-CAT-KEY` | group | 17 | 1-17 | `●` primary key group [app/cpy/CVTRA01Y.cpy:5] |
| `TRANCAT-ACCT-ID` | `PIC 9(11)` | 11 | 1-11 | `●` account identifier; drives the control break [app/cpy/CVTRA01Y.cpy:6], [app/cbl/CBACT04C.cbl:194] |
| `TRANCAT-TYPE-CD` | `PIC X(02)` | 2 | 12-13 | `●` transaction type code; part of the rate key [app/cpy/CVTRA01Y.cpy:7], [app/cbl/CBACT04C.cbl:212] |
| `TRANCAT-CD` | `PIC 9(04)` | 4 | 14-17 | `●` transaction category code; part of the rate key [app/cpy/CVTRA01Y.cpy:8], [app/cbl/CBACT04C.cbl:211] |
| `TRAN-CAT-BAL` | `PIC S9(09)V99` | 11 | 18-28 | `●` **the balance interest is computed on**; signed, 2 decimals [app/cpy/CVTRA01Y.cpy:9], [app/cbl/CBACT04C.cbl:465] |
| `FILLER` | `PIC X(22)` | 22 | 29-50 | `●` unused [app/cpy/CVTRA01Y.cpy:10] |

- `●` **Stored**, not computed by this unit: `CBACT04C` only reads this file
  (`OPEN INPUT TCATBAL-FILE`) [app/cbl/CBACT04C.cbl:236].
- `●` Valid values for `TRANCAT-TYPE-CD` / `TRANCAT-CD` are not enumerated
  anywhere in this unit (no level-88s); the only evidence of the value domain is
  the disclosure-group reference data (section 3).
- `○` Who populates `TCATBALF`, and with what aggregation rule, is outside this
  packet.

### 1.b FD view in the program: `FD-TRAN-CAT-BAL-RECORD`

`●` [app/cbl/CBACT04C.cbl:62-67] — a key-plus-blob redefinition of the same
50 bytes:

| Field | PIC | Len | Offset |
|---|---|---|---|
| `FD-TRAN-CAT-KEY` | group | 17 | 1-17 |
| `FD-TRANCAT-ACCT-ID` | `PIC 9(11)` | 11 | 1-11 |
| `FD-TRANCAT-TYPE-CD` | `PIC X(02)` | 2 | 12-13 |
| `FD-TRANCAT-CD` | `PIC 9(04)` | 4 | 14-17 |
| `FD-FD-TRAN-CAT-DATA` | `PIC X(33)` | 33 | 18-50 |

- `●` **Key**: `RECORD KEY IS FD-TRAN-CAT-KEY`, `ORGANIZATION IS INDEXED`,
  `ACCESS MODE IS SEQUENTIAL` [app/cbl/CBACT04C.cbl:28-32].
- `▲ anomaly-candidate: the data-name is 'FD-FD-TRAN-CAT-DATA' — a doubled
  prefix typo. Preserved verbatim.` [app/cbl/CBACT04C.cbl:67]

## 2. `DIS-GROUP-RECORD` — disclosure group / rate table (input, reference data)

`●` Copybook `CVTRA02Y`, header states `RECLN = 50`
[app/cpy/CVTRA02Y.cpy:1-3]. Layout [app/cpy/CVTRA02Y.cpy:4-10]:

| Field | PIC | Len | Offset | Meaning / notes |
|---|---|---|---|---|
| `DIS-GROUP-RECORD` | group | 50 | 1-50 | `●` [app/cpy/CVTRA02Y.cpy:4] |
| `DIS-GROUP-KEY` | group | 16 | 1-16 | `●` matches `KEYS(16 0)` in the define JCL [app/cpy/CVTRA02Y.cpy:5], [app/jcl/DISCGRP.jcl:40] |
| `DIS-ACCT-GROUP-ID` | `PIC X(10)` | 10 | 1-10 | `●` account group / pricing group id [app/cpy/CVTRA02Y.cpy:6] |
| `DIS-TRAN-TYPE-CD` | `PIC X(02)` | 2 | 11-12 | `●` transaction type code [app/cpy/CVTRA02Y.cpy:7] |
| `DIS-TRAN-CAT-CD` | `PIC 9(04)` | 4 | 13-16 | `●` transaction category code [app/cpy/CVTRA02Y.cpy:8] |
| `DIS-INT-RATE` | `PIC S9(04)V99` | 6 | 17-22 | `●` signed, 2 decimals; divided by the bare literal `1200` at use [app/cpy/CVTRA02Y.cpy:9], [app/cbl/CBACT04C.cbl:464-465]. `◐` **annual percentage rate** — inferred from `1200` = 100 × 12 and from the receiving field `WS-MONTHLY-INT` [app/cbl/CBACT04C.cbl:168]; the declaration carries no comment and no "annual"/"percent" name component, so the source does not prove it [app/cpy/CVTRA02Y.cpy:9] |
| `FILLER` | `PIC X(28)` | 28 | 23-50 | `●` unused [app/cpy/CVTRA02Y.cpy:10] |

**Observed values** (from the seeded flat file, decoded against the above
offsets — trailing `{` is the zoned positive-zero overpunch):

`●` The three groups define the **same 17 (type, category) pairs, in the same
order**. The full matrix, one row per seeded record — a set of distinct rate
values per group would hide the divergence on the last line:

| `DIS-TRAN-TYPE-CD` / `DIS-TRAN-CAT-CD` | `A000000000` | `DEFAULT   ` | `ZEROAPR   ` |
|---|---|---|---|
| `01` / `0001` | 15.00 `●` [app/data/ASCII/discgrp.txt:1] | 15.00 `●` [app/data/ASCII/discgrp.txt:18] | 0.00 `●` [app/data/ASCII/discgrp.txt:35] |
| `01` / `0002` | 25.00 `●` [app/data/ASCII/discgrp.txt:2] | 25.00 `●` [app/data/ASCII/discgrp.txt:19] | 0.00 `●` [app/data/ASCII/discgrp.txt:36] |
| `01` / `0003` | 25.00 `●` [app/data/ASCII/discgrp.txt:3] | 25.00 `●` [app/data/ASCII/discgrp.txt:20] | 0.00 `●` [app/data/ASCII/discgrp.txt:37] |
| `01` / `0004` | 25.00 `●` [app/data/ASCII/discgrp.txt:4] | 25.00 `●` [app/data/ASCII/discgrp.txt:21] | 0.00 `●` [app/data/ASCII/discgrp.txt:38] |
| `02` / `0001` | 0.00 `●` [app/data/ASCII/discgrp.txt:5] | 0.00 `●` [app/data/ASCII/discgrp.txt:22] | 0.00 `●` [app/data/ASCII/discgrp.txt:39] |
| `02` / `0002` | 0.00 `●` [app/data/ASCII/discgrp.txt:6] | 0.00 `●` [app/data/ASCII/discgrp.txt:23] | 0.00 `●` [app/data/ASCII/discgrp.txt:40] |
| `02` / `0003` | 0.00 `●` [app/data/ASCII/discgrp.txt:7] | 0.00 `●` [app/data/ASCII/discgrp.txt:24] | 0.00 `●` [app/data/ASCII/discgrp.txt:41] |
| `03` / `0001` | 0.00 `●` [app/data/ASCII/discgrp.txt:8] | 0.00 `●` [app/data/ASCII/discgrp.txt:25] | 0.00 `●` [app/data/ASCII/discgrp.txt:42] |
| `03` / `0002` | 0.00 `●` [app/data/ASCII/discgrp.txt:9] | 0.00 `●` [app/data/ASCII/discgrp.txt:26] | 0.00 `●` [app/data/ASCII/discgrp.txt:43] |
| `03` / `0003` | 0.00 `●` [app/data/ASCII/discgrp.txt:10] | 0.00 `●` [app/data/ASCII/discgrp.txt:27] | 0.00 `●` [app/data/ASCII/discgrp.txt:44] |
| `04` / `0001` | 15.00 `●` [app/data/ASCII/discgrp.txt:11] | 15.00 `●` [app/data/ASCII/discgrp.txt:28] | 0.00 `●` [app/data/ASCII/discgrp.txt:45] |
| `04` / `0002` | 15.00 `●` [app/data/ASCII/discgrp.txt:12] | 15.00 `●` [app/data/ASCII/discgrp.txt:29] | 0.00 `●` [app/data/ASCII/discgrp.txt:46] |
| `04` / `0003` | 15.00 `●` [app/data/ASCII/discgrp.txt:13] | 15.00 `●` [app/data/ASCII/discgrp.txt:30] | 0.00 `●` [app/data/ASCII/discgrp.txt:47] |
| `05` / `0001` | 15.00 `●` [app/data/ASCII/discgrp.txt:14] | 15.00 `●` [app/data/ASCII/discgrp.txt:31] | 0.00 `●` [app/data/ASCII/discgrp.txt:48] |
| `06` / `0001` | 15.00 `●` [app/data/ASCII/discgrp.txt:15] | 15.00 `●` [app/data/ASCII/discgrp.txt:32] | 0.00 `●` [app/data/ASCII/discgrp.txt:49] |
| `06` / `0002` | 15.00 `●` [app/data/ASCII/discgrp.txt:16] | 15.00 `●` [app/data/ASCII/discgrp.txt:33] | 0.00 `●` [app/data/ASCII/discgrp.txt:50] |
| **`07` / `0001`** | **15.00** `●` [app/data/ASCII/discgrp.txt:17] | **0.00** `●` [app/data/ASCII/discgrp.txt:34] | 0.00 `●` [app/data/ASCII/discgrp.txt:51] |

Stored forms: `00150{` = 15.00, `00250{` = 25.00, `00000{` = 0.00 — the trailing
`{` is the zoned positive-zero overpunch `●` [app/data/ASCII/discgrp.txt:1-51].

- `●` **The `07`/`0001` row is the only divergence between `A000000000` and
  `DEFAULT`** — 16 of 17 pairs are identical
  [app/data/ASCII/discgrp.txt:1-17], [app/data/ASCII/discgrp.txt:18-34].
  Because the fallback keeps the type and category and replaces only the group
  id [app/cbl/CBACT04C.cbl:436-439], an account whose group is absent from the
  table accrues **0 %** on type `07` where the seeded named group charges
  **15 %**. See `analysis.md` section 8 and the `[Q]` on `DEFAULT` in
  `questions.md`.
- `●` No group defines type `07` beyond category `0001`, and **no group defines
  type `01` / category `0005`** — the pair this unit stamps on its own output
  [app/data/ASCII/discgrp.txt:1-51], [app/cbl/CBACT04C.cbl:482-483].

- `●` **Valid values / semantics**: rate `0` means "no interest and no
  transaction record", because the caller guards with
  `IF DIS-INT-RATE NOT = 0` [app/cbl/CBACT04C.cbl:214].
- `●` `DEFAULT` (space-padded to `DEFAULT   `) is a **reserved group id**: it is
  hard-coded in the program as the fallback key
  [app/cbl/CBACT04C.cbl:437] and exists in the data
  [app/data/ASCII/discgrp.txt:18].
- `●` **Stored**, never written by this unit: `OPEN INPUT DISCGRP-FILE`
  [app/cbl/CBACT04C.cbl:272]. It is (re)loaded wholesale by
  `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` [app/jcl/DISCGRP.jcl:61].
- `●` There is **no effective-date, expiry-date or version field**
  [app/cpy/CVTRA02Y.cpy:4-10].
- `○` The meaning of each `DIS-TRAN-TYPE-CD` / `DIS-TRAN-CAT-CD` value (what is
  `01`/`0001` as a business concept) is not stated anywhere in this unit.

### 2.b FD view: `FD-DISCGRP-REC`

`●` [app/cbl/CBACT04C.cbl:77-82]: `FD-DISCGRP-KEY` (`FD-DIS-ACCT-GROUP-ID`
`PIC X(10)`, `FD-DIS-TRAN-TYPE-CD` `PIC X(02)`, `FD-DIS-TRAN-CAT-CD`
`PIC 9(04)`) + `FD-DISCGRP-DATA` `PIC X(34)` = 50 bytes.
**Key**: `RECORD KEY IS FD-DISCGRP-KEY`, INDEXED, `ACCESS MODE IS RANDOM`
[app/cbl/CBACT04C.cbl:47-51]. This is the field trio the program MOVEs into
before each lookup [app/cbl/CBACT04C.cbl:210-212].

## 3. `ACCOUNT-RECORD` — account master (input **and output**: REWRITten)

`●` Copybook `CVACT01Y`, header states `RECLN 300`
[app/cpy/CVACT01Y.cpy:1-3]. Read as a targeted span to resolve the `COPY` at
[app/cbl/CBACT04C.cbl:112]. Only the fields this unit touches are marked;
the whole layout is listed because the record is rewritten in full.

| Field | PIC | Len | Offset | Touched by this unit |
|---|---|---|---|---|
| `ACCT-ID` | `PIC 9(11)` | 11 | 1-11 | `●` read; supplies the REWRITE key and `TRAN-DESC` [app/cpy/CVACT01Y.cpy:5], [app/cbl/CBACT04C.cbl:486] |
| `ACCT-ACTIVE-STATUS` | `PIC X(01)` | 1 | 12 | `●` **never examined** — interest accrues on inactive accounts too [app/cpy/CVACT01Y.cpy:6] |
| `ACCT-CURR-BAL` | `PIC S9(10)V99` | 12 | 13-24 | `●` **WRITTEN**: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cpy/CVACT01Y.cpy:7], [app/cbl/CBACT04C.cbl:352] |
| `ACCT-CREDIT-LIMIT` | `PIC S9(10)V99` | 12 | 25-36 | `●` never examined (interest can push the balance past the limit) [app/cpy/CVACT01Y.cpy:8] |
| `ACCT-CASH-CREDIT-LIMIT` | `PIC S9(10)V99` | 12 | 37-48 | `●` not used [app/cpy/CVACT01Y.cpy:9] |
| `ACCT-OPEN-DATE` | `PIC X(10)` | 10 | 49-58 | `●` not used — no proration from the open date [app/cpy/CVACT01Y.cpy:10] |
| `ACCT-EXPIRAION-DATE` | `PIC X(10)` | 10 | 59-68 | `●` not used; name typo preserved verbatim [app/cpy/CVACT01Y.cpy:11] |
| `ACCT-REISSUE-DATE` | `PIC X(10)` | 10 | 69-78 | `●` not used [app/cpy/CVACT01Y.cpy:12] |
| `ACCT-CURR-CYC-CREDIT` | `PIC S9(10)V99` | 12 | 79-90 | `●` **WRITTEN**: forced to 0 [app/cpy/CVACT01Y.cpy:13], [app/cbl/CBACT04C.cbl:353] |
| `ACCT-CURR-CYC-DEBIT` | `PIC S9(10)V99` | 12 | 91-102 | `●` **WRITTEN**: forced to 0 [app/cpy/CVACT01Y.cpy:14], [app/cbl/CBACT04C.cbl:354] |
| `ACCT-ADDR-ZIP` | `PIC X(10)` | 10 | 103-112 | `●` not used [app/cpy/CVACT01Y.cpy:15] |
| `ACCT-GROUP-ID` | `PIC X(10)` | 10 | 113-122 | `●` read; **the pricing-group pointer** into `DIS-GROUP-RECORD` [app/cpy/CVACT01Y.cpy:16], [app/cbl/CBACT04C.cbl:210] |
| `FILLER` | `PIC X(178)` | 178 | 123-300 | `●` [app/cpy/CVACT01Y.cpy:17] |

- `●` FD view `FD-ACCTFILE-REC` = `FD-ACCT-ID PIC 9(11)` + `FD-ACCT-DATA
  PIC X(289)` = 300 bytes; **key** `RECORD KEY IS FD-ACCT-ID`, INDEXED, RANDOM,
  opened `I-O` [app/cbl/CBACT04C.cbl:85-87], [app/cbl/CBACT04C.cbl:41-45],
  [app/cbl/CBACT04C.cbl:291].
- `▲ anomaly-candidate: the data-name FD-ACCT-DATA is declared twice, once under
  FD-ACCTFILE-REC as PIC X(289) and once under FD-TRANFILE-REC as PIC X(334).
  It is never referenced, so the ambiguity is latent rather than active.`
  [app/cbl/CBACT04C.cbl:87], [app/cbl/CBACT04C.cbl:92]
- `●` `ACCT-CURR-BAL` is `S9(10)V99` while the accumulator `WS-TOTAL-INT` is
  `S9(09)V99` — the accumulator is one digit narrower than its target
  [app/cpy/CVACT01Y.cpy:7], [app/cbl/CBACT04C.cbl:169].

## 4. `CARD-XREF-RECORD` — card / account cross reference (input)

`●` Copybook `CVACT03Y`, header states `RECLN 50`
[app/cpy/CVACT03Y.cpy:1-3]; targeted span for the `COPY` at
[app/cbl/CBACT04C.cbl:102].

| Field | PIC | Len | Offset | Notes |
|---|---|---|---|---|
| `XREF-CARD-NUM` | `PIC X(16)` | 16 | 1-16 | `●` copied into `TRAN-CARD-NUM` [app/cpy/CVACT03Y.cpy:5], [app/cbl/CBACT04C.cbl:495] |
| `XREF-CUST-ID` | `PIC 9(09)` | 9 | 17-25 | `●` not used by this unit [app/cpy/CVACT03Y.cpy:6] |
| `XREF-ACCT-ID` | `PIC 9(11)` | 11 | 26-36 | `●` the alternate-key lookup value [app/cpy/CVACT03Y.cpy:7] |
| `FILLER` | `PIC X(14)` | 14 | 37-50 | `●` [app/cpy/CVACT03Y.cpy:8] |

- `●` FD view `FD-XREFFILE-REC`: `FD-XREF-CARD-NUM PIC X(16)`,
  `FD-XREF-CUST-NUM PIC 9(09)`, `FD-XREF-ACCT-ID PIC 9(11)`,
  `FD-XREF-FILLER PIC X(14)` [app/cbl/CBACT04C.cbl:70-74]. Note the FD calls the
  customer field `FD-XREF-CUST-NUM` while the copybook calls it
  `XREF-CUST-ID` — both preserved verbatim.
- `●` **Keys**: `RECORD KEY IS FD-XREF-CARD-NUM`,
  `ALTERNATE RECORD KEY IS FD-XREF-ACCT-ID` (no `WITH DUPLICATES`)
  [app/cbl/CBACT04C.cbl:37-38]. The unit reads by the **alternate** key
  [app/cbl/CBACT04C.cbl:394-395].

## 5. `TRAN-RECORD` — the interest transaction (OUTPUT, owned by this unit)

`●` Copybook `CVTRA05Y`, header states `RECLN = 350`
[app/cpy/CVTRA05Y.cpy:1-3]; targeted span for the `COPY` at
[app/cbl/CBACT04C.cbl:117]. This unit **writes** it
[app/cbl/CBACT04C.cbl:500].

| Field | PIC | Len | Offset | Value written by this unit |
|---|---|---|---|---|
| `TRAN-ID` | `PIC X(16)` | 16 | 1-16 | `●` `PARM-DATE`(10) + `WS-TRANID-SUFFIX`(6) [app/cpy/CVTRA05Y.cpy:5], [app/cbl/CBACT04C.cbl:476-480] |
| `TRAN-TYPE-CD` | `PIC X(02)` | 2 | 17-18 | `●` constant `'01'` [app/cpy/CVTRA05Y.cpy:6], [app/cbl/CBACT04C.cbl:482] |
| `TRAN-CAT-CD` | `PIC 9(04)` | 4 | 19-22 | `●` constant `'05'` [app/cpy/CVTRA05Y.cpy:7], [app/cbl/CBACT04C.cbl:483] |
| `TRAN-SOURCE` | `PIC X(10)` | 10 | 23-32 | `●` constant `'System'` [app/cpy/CVTRA05Y.cpy:8], [app/cbl/CBACT04C.cbl:484] |
| `TRAN-DESC` | `PIC X(100)` | 100 | 33-132 | `●` **only bytes 1-24 written**: `'Int. for a/c '` (13) + `ACCT-ID` (11); `STRING` leaves the rest unchanged, so positions **25-100 are never initialised** [app/cpy/CVTRA05Y.cpy:9], [app/cbl/CBACT04C.cbl:485-489], [app/cbl/CBACT04C.cbl:473-500] |
| `TRAN-AMT` | `PIC S9(09)V99` | 11 | 133-143 | `●` `WS-MONTHLY-INT`, the per-category interest [app/cpy/CVTRA05Y.cpy:10], [app/cbl/CBACT04C.cbl:490] |
| `TRAN-MERCHANT-ID` | `PIC 9(09)` | 9 | 144-152 | `●` `0` [app/cpy/CVTRA05Y.cpy:11], [app/cbl/CBACT04C.cbl:491] |
| `TRAN-MERCHANT-NAME` | `PIC X(50)` | 50 | 153-202 | `●` `SPACES` [app/cpy/CVTRA05Y.cpy:12], [app/cbl/CBACT04C.cbl:492] |
| `TRAN-MERCHANT-CITY` | `PIC X(50)` | 50 | 203-252 | `●` `SPACES` [app/cpy/CVTRA05Y.cpy:13], [app/cbl/CBACT04C.cbl:493] |
| `TRAN-MERCHANT-ZIP` | `PIC X(10)` | 10 | 253-262 | `●` `SPACES` [app/cpy/CVTRA05Y.cpy:14], [app/cbl/CBACT04C.cbl:494] |
| `TRAN-CARD-NUM` | `PIC X(16)` | 16 | 263-278 | `●` `XREF-CARD-NUM` [app/cpy/CVTRA05Y.cpy:15], [app/cbl/CBACT04C.cbl:495] |
| `TRAN-ORIG-TS` | `PIC X(26)` | 26 | 279-304 | `●` `DB2-FORMAT-TS` [app/cpy/CVTRA05Y.cpy:16], [app/cbl/CBACT04C.cbl:497] |
| `TRAN-PROC-TS` | `PIC X(26)` | 26 | 305-330 | `●` same `DB2-FORMAT-TS` [app/cpy/CVTRA05Y.cpy:17], [app/cbl/CBACT04C.cbl:498] |
| `FILLER` | `PIC X(20)` | 20 | 331-350 | `●` never initialised by this unit [app/cpy/CVTRA05Y.cpy:18] |

- `●` FD view `FD-TRANFILE-REC`: `FD-TRANS-ID PIC X(16)` + `FD-ACCT-DATA
  PIC X(334)` = 350; file is `ORGANIZATION IS SEQUENTIAL`, no key
  [app/cbl/CBACT04C.cbl:90-92], [app/cbl/CBACT04C.cbl:53-56].
- `●` Matches the JCL `DCB=(RECFM=F,LRECL=350,BLKSIZE=0)`
  [app/jcl/INTCALC.jcl:39].
- `●` **`TRAN-RECORD` is never initialised as a whole.** It is a
  WORKING-STORAGE copybook whose fields carry **no `VALUE` clause**
  [app/cbl/CBACT04C.cbl:117], [app/cpy/CVTRA05Y.cpy:4-18]; the program contains
  no `INITIALIZE` statement, and the only `MOVE SPACES` are the three merchant
  fields [app/cbl/CBACT04C.cbl:492-494]. Two spans of every written record are
  therefore uninitialised storage: `TRAN-DESC` bytes **25-100** (offsets 57-132)
  and the trailing `FILLER X(20)` (offsets 331-350)
  [app/cbl/CBACT04C.cbl:485-489], [app/cpy/CVTRA05Y.cpy:9],
  [app/cpy/CVTRA05Y.cpy:18], [app/cbl/CBACT04C.cbl:473-500].
- `◐` `TRAN-CAT-CD` is `PIC 9(04)` receiving the alphanumeric literal `'05'`
  [app/cbl/CBACT04C.cbl:483]; under the usual alphanumeric-to-numeric-display
  move rules the stored value is `0005`, but this depends on compiler behaviour
  for that move and is not provable from the source alone.

## 6. Working storage of this unit

`●` [app/cbl/CBACT04C.cbl:166-173]:

| Field | PIC | Computed / stored | Meaning |
|---|---|---|---|
| `WS-LAST-ACCT-NUM` | `PIC X(11) VALUE SPACES` | computed | `●` previous account id, for the control break [app/cbl/CBACT04C.cbl:167] |
| `WS-MONTHLY-INT` | `PIC S9(09)V99` | **computed** | `●` interest for ONE (account, type, category) [app/cbl/CBACT04C.cbl:168], [app/cbl/CBACT04C.cbl:464-465] |
| `WS-TOTAL-INT` | `PIC S9(09)V99` | **computed** | `●` interest accumulated for the CURRENT account [app/cbl/CBACT04C.cbl:169], [app/cbl/CBACT04C.cbl:467] |
| `WS-FIRST-TIME` | `PIC X(01) VALUE 'Y'` | computed | `●` suppresses the flush before the first account [app/cbl/CBACT04C.cbl:170] |
| `WS-RECORD-COUNT` | `PIC 9(09) VALUE 0` | computed | `●` input records read; never reported [app/cbl/CBACT04C.cbl:172], [app/cbl/CBACT04C.cbl:192] |
| `WS-TRANID-SUFFIX` | `PIC 9(06) VALUE 0` | computed | `●` per-run transaction sequence [app/cbl/CBACT04C.cbl:173], [app/cbl/CBACT04C.cbl:474] |

- `●` `WS-MONTHLY-INT` and `WS-TOTAL-INT` have **no `VALUE` clause**
  [app/cbl/CBACT04C.cbl:168-169]. `WS-TOTAL-INT` is nonetheless safe because
  `MOVE 0 TO WS-TOTAL-INT` runs unconditionally at every account break,
  including the first [app/cbl/CBACT04C.cbl:200].
- `●` `WS-MONTHLY-INT` is safe for a **different** reason, which the argument
  above does not cover: it is never zeroed, but it is unconditionally
  *assigned* by the `COMPUTE` at [app/cbl/CBACT04C.cbl:464-465] before either
  of its two consumers runs — `ADD WS-MONTHLY-INT TO WS-TOTAL-INT`
  [app/cbl/CBACT04C.cbl:467] and `MOVE WS-MONTHLY-INT TO TRAN-AMT`
  [app/cbl/CBACT04C.cbl:490] — both of which are reached only from
  `1300-COMPUTE-INTEREST`, which begins with that `COMPUTE`
  [app/cbl/CBACT04C.cbl:462-468]. Its uninitialised value is consequently never
  read.

### Control / status fields

| Field | PIC | Notes |
|---|---|---|
| `TCATBALF-STATUS` | `05 TCATBALF-STAT1 PIC X` + `05 TCATBALF-STAT2 PIC X` | `●` [app/cbl/CBACT04C.cbl:98-100] |
| `XREFFILE-STATUS` | same shape | `●` [app/cbl/CBACT04C.cbl:103-105] |
| `DISCGRP-STATUS` | same shape | `●` values `'00'` and `'23'` are tolerated [app/cbl/CBACT04C.cbl:108-110], [app/cbl/CBACT04C.cbl:422] |
| `ACCTFILE-STATUS` | same shape | `●` [app/cbl/CBACT04C.cbl:113-115] |
| `TRANFILE-STATUS` | same shape | `●` [app/cbl/CBACT04C.cbl:118-120] |
| `IO-STATUS` | `IO-STAT1 PIC X` + `IO-STAT2 PIC X` | `●` display buffer [app/cbl/CBACT04C.cbl:122-124] |
| `TWO-BYTES-BINARY` | `PIC 9(4) BINARY` (redefined by `TWO-BYTES-ALPHA`: `TWO-BYTES-LEFT PIC X`, `TWO-BYTES-RIGHT PIC X`) | `●` decodes binary file-status bytes [app/cbl/CBACT04C.cbl:125-128] |
| `IO-STATUS-04` | `IO-STATUS-0401 PIC 9 VALUE 0` + `IO-STATUS-0403 PIC 999 VALUE 0` | `●` 4-digit formatted status [app/cbl/CBACT04C.cbl:129-131] |
| `APPL-RESULT` | `PIC S9(9) COMP`, `88 APPL-AOK VALUE 0`, `88 APPL-EOF VALUE 16` | `●` the only level-88s in the program [app/cbl/CBACT04C.cbl:133-135] |
| `END-OF-FILE` | `PIC X(01) VALUE 'N'` | `●` loop sentinel [app/cbl/CBACT04C.cbl:137] |
| `ABCODE` | `PIC S9(9) BINARY` | `●` set to 999 for `CEE3ABD` [app/cbl/CBACT04C.cbl:138], [app/cbl/CBACT04C.cbl:631] |
| `TIMING` | `PIC S9(9) BINARY` | `●` set to 0 for `CEE3ABD` [app/cbl/CBACT04C.cbl:139], [app/cbl/CBACT04C.cbl:630] |

### Timestamp structures

- `●` `COBOL-TS` (21 bytes): `COB-YYYY X(04)`, `COB-MM X(02)`, `COB-DD X(02)`,
  `COB-HH X(02)`, `COB-MIN X(02)`, `COB-SS X(02)`, `COB-MIL X(02)`,
  `COB-REST X(05)` — receives `FUNCTION CURRENT-DATE`
  [app/cbl/CBACT04C.cbl:141-149], [app/cbl/CBACT04C.cbl:614].
- `●` `DB2-FORMAT-TS PIC X(26)` with a redefining group
  `DB2-YYYY X(004)`, `DB2-STREEP-1 X`, `DB2-MM X(002)`, `DB2-STREEP-2 X`,
  `DB2-DD X(002)`, `DB2-STREEP-3 X`, `DB2-HH X(002)`, `DB2-DOT-1 X`,
  `DB2-MIN X(002)`, `DB2-DOT-2 X`, `DB2-SS X(002)`, `DB2-DOT-3 X`,
  `DB2-MIL 9(002)`, `DB2-REST X(04)` = 26 bytes, format
  `EEEE-MM-DD-UU.MM.SS.HH0000` [app/cbl/CBACT04C.cbl:140],
  [app/cbl/CBACT04C.cbl:150-165].

### Linkage (program parameters)

- `●` `EXTERNAL-PARMS`: `PARM-LENGTH PIC S9(04) COMP` (2 bytes, **never
  read**), `PARM-DATE PIC X(10)` [app/cbl/CBACT04C.cbl:175-178]. Supplied by
  `PARM='2022071800'` [app/jcl/INTCALC.jcl:22]. `PARM-DATE` is used **only** to
  prefix `TRAN-ID` [app/cbl/CBACT04C.cbl:476-479]; `○` its intended business
  meaning (accrual cycle date? run date?) is not stated.

## 7. Datasets

| ddname | DSN | Disposition | Anchor |
|---|---|---|---|
| `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | `DISP=SHR` | `●` [app/jcl/INTCALC.jcl:27-28] |
| `XREFFILE` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | `DISP=SHR` | `●` [app/jcl/INTCALC.jcl:29-30] |
| `XREFFIL1` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` | `DISP=SHR` | `●` allocated but not `SELECT`ed [app/jcl/INTCALC.jcl:31-32] |
| `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | `DISP=SHR` (opened I-O) | `●` [app/jcl/INTCALC.jcl:33-34] |
| `DISCGRP` | `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | `DISP=SHR` | `●` [app/jcl/INTCALC.jcl:35-36] |
| `TRANSACT` | `AWS.M2.CARDDEMO.SYSTRAN(+1)` | `DISP=(NEW,CATLG,DELETE)`, `RECFM=F`, `LRECL=350` | `●` GDG [app/jcl/INTCALC.jcl:37-41] |
| `STEPLIB` | `AWS.M2.CARDDEMO.LOADLIB` | `DISP=SHR` | `●` [app/jcl/INTCALC.jcl:23-24] |
| `DISCGRP` (load job) | `AWS.M2.CARDDEMO.DISCGRP.PS` (flat input) | `DISP=SHR` | `●` [app/jcl/DISCGRP.jcl:56-57] |
| `DISCVSAM` (load job) | `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | `DISP=OLD` | `●` [app/jcl/DISCGRP.jcl:58-59] |

`●` VSAM definition of the rate file: `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`,
`KEYS(16 0)`, `RECORDSIZE(50 50)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`
[app/jcl/DISCGRP.jcl:36-45].
