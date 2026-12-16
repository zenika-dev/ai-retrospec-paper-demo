# Unit `transaction-posting` — data dictionary

Every record, field, file and literal value the packet's files own, write or
read. Types are verbatim COBOL `PIC` clauses and verbatim IDCAMS parameters.
Byte positions are 1-based and are `◐` (computed from the declared pictures,
USAGE DISPLAY assumed since no `COMP`/`PACKED-DECIMAL` is declared on any of
these items) unless an IDCAMS `KEYS(...)` clause confirms them.

`●` CONFIRMED · `◐` INFERRED · `○` GAP

---

## 1. Records the unit WRITES

### 1.1 `TRAN-RECORD` — the transaction master record (written by `CBTRN02C`)

`●` Defined in `CVTRA05Y`, documented `RECLN = 350`
[app/cpy/CVTRA05Y.cpy:1-18]; included in `CBTRN02C` at
[app/cbl/CBTRN02C.cbl:107] and in `CBTRN01C` at [app/cbl/CBTRN01C.cbl:124].
Also contributed by the unit `interest-calculation` — same copybook, same
layout.

| Field | PIC | Len | Pos `◐` | Written from | Meaning |
|---|---|---|---|---|---|
| `TRAN-ID` | `X(16)` | 16 | 1-16 | `DALYTRAN-ID` [app/cbl/CBTRN02C.cbl:425] | `●` KSDS primary key, `KEYS(16 0)` [app/jcl/TRANFILE.jcl:53] |
| `TRAN-TYPE-CD` | `X(02)` | 2 | 17-18 | `DALYTRAN-TYPE-CD` [app/cbl/CBTRN02C.cbl:426] | `●` transaction type code; also part of the TCATBAL key |
| `TRAN-CAT-CD` | `9(04)` | 4 | 19-22 | `DALYTRAN-CAT-CD` [app/cbl/CBTRN02C.cbl:427] | `●` transaction category code |
| `TRAN-SOURCE` | `X(10)` | 10 | 23-32 | `DALYTRAN-SOURCE` [app/cbl/CBTRN02C.cbl:428] | `●` origin of the transaction, carried through unchanged |
| `TRAN-DESC` | `X(100)` | 100 | 33-132 | `DALYTRAN-DESC` [app/cbl/CBTRN02C.cbl:429] | `●` free text; **fully** populated by this writer (contrast `CBACT04C`) |
| `TRAN-AMT` | `S9(09)V99` | 11 | 133-143 | `DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:430] | `●` signed amount; positive increases `ACCT-CURR-BAL` [app/cbl/CBTRN02C.cbl:547] |
| `TRAN-MERCHANT-ID` | `9(09)` | 9 | 144-152 | `DALYTRAN-MERCHANT-ID` [app/cbl/CBTRN02C.cbl:431] | `●` merchant identifier |
| `TRAN-MERCHANT-NAME` | `X(50)` | 50 | 153-202 | [app/cbl/CBTRN02C.cbl:432] | `●` |
| `TRAN-MERCHANT-CITY` | `X(50)` | 50 | 203-252 | [app/cbl/CBTRN02C.cbl:433] | `●` |
| `TRAN-MERCHANT-ZIP` | `X(10)` | 10 | 253-262 | [app/cbl/CBTRN02C.cbl:434] | `●` |
| `TRAN-CARD-NUM` | `X(16)` | 16 | 263-278 | `DALYTRAN-CARD-NUM` [app/cbl/CBTRN02C.cbl:435] | `●` card number; the lookup key into the xref |
| `TRAN-ORIG-TS` | `X(26)` | 26 | 279-304 | `DALYTRAN-ORIG-TS` [app/cbl/CBTRN02C.cbl:436] | `●` origination timestamp; its first 10 bytes are the expiry comparand [app/cbl/CBTRN02C.cbl:414] |
| `TRAN-PROC-TS` | `X(26)` | 26 | 305-330 | `DB2-FORMAT-TS` [app/cbl/CBTRN02C.cbl:438] | `●` **computed**, not carried: clock at posting time [app/cbl/CBTRN02C.cbl:692-705]. `●` Alternate-index key, `KEYS(26 304)` (0-based offset 304 = position 305) [app/jcl/TRANIDX.jcl:27] |
| `FILLER` | `X(20)` | 20 | 331-350 | never set | `○` undefined content — no MOVE targets it [app/cbl/CBTRN02C.cbl:425-438] |

`●` `DALYTRAN-PROC-TS` [app/cpy/CVTRA06Y.cpy:17] is read from the input file but
never used: `TRAN-PROC-TS` is overwritten with the current clock
[app/cbl/CBTRN02C.cbl:437-438].

### 1.2 `REJECT-RECORD` — the daily rejects record (written by `CBTRN02C`)

`●` WORKING-STORAGE definition [app/cbl/CBTRN02C.cbl:176-178], written through
the FD `FD-REJS-RECORD` [app/cbl/CBTRN02C.cbl:81-84],
[app/cbl/CBTRN02C.cbl:451].

| Field | PIC | Len | Pos `◐` | Meaning |
|---|---|---|---|---|
| `REJECT-TRAN-DATA` | `X(350)` | 350 | 1-350 | `●` the complete unmodified `DALYTRAN-RECORD` [app/cbl/CBTRN02C.cbl:447] |
| `VALIDATION-TRAILER` | `X(80)` | 80 | 351-430 | `●` the verdict, copied from `WS-VALIDATION-TRAILER` [app/cbl/CBTRN02C.cbl:448] |

`●` Total 430 bytes — matches the JCL `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)`
[app/jcl/POSTTRAN.jcl:36].

`●` `WS-VALIDATION-TRAILER` [app/cbl/CBTRN02C.cbl:180-182]:

| Field | PIC | Len | Meaning |
|---|---|---|---|
| `WS-VALIDATION-FAIL-REASON` | `9(04)` | 4 | `●` reason code; 0 = pass. Valid values: `0000`, `0100`, `0101`, `0102`, `0103` (and `0109`, which never reaches the file) [app/cbl/CBTRN02C.cbl:208], [app/cbl/CBTRN02C.cbl:385], [app/cbl/CBTRN02C.cbl:397], [app/cbl/CBTRN02C.cbl:410], [app/cbl/CBTRN02C.cbl:417], [app/cbl/CBTRN02C.cbl:556] |
| `WS-VALIDATION-FAIL-REASON-DESC` | `X(76)` | 76 | `●` literal description, reset to SPACES per record [app/cbl/CBTRN02C.cbl:209] |

`●` The `FD-REJS-RECORD` FD splits the same 430 bytes as
`FD-REJECT-RECORD PIC X(350)` + `FD-VALIDATION-TRAILER PIC X(80)`
[app/cbl/CBTRN02C.cbl:82-84]; the FD names differ from the WORKING-STORAGE
names by an `FD-` prefix only.

### 1.3 `TRAN-CAT-BAL-RECORD` — transaction category balance (written AND rewritten)

`●` Defined in `CVTRA01Y`, documented `RECLN = 50`
[app/cpy/CVTRA01Y.cpy:1-10]; included at [app/cbl/CBTRN02C.cbl:126].
Already in the canonical ledger from `interest-calculation`.

| Field | PIC | Len | Pos `◐` | Meaning |
|---|---|---|---|---|
| `TRAN-CAT-KEY` | group | 17 | 1-17 | `●` composite primary key [app/cpy/CVTRA01Y.cpy:5] |
| ` TRANCAT-ACCT-ID` | `9(11)` | 11 | 1-11 | `●` account id, sourced from `XREF-ACCT-ID` [app/cbl/CBTRN02C.cbl:469], [app/cbl/CBTRN02C.cbl:505] |
| ` TRANCAT-TYPE-CD` | `X(02)` | 2 | 12-13 | `●` from `DALYTRAN-TYPE-CD` [app/cbl/CBTRN02C.cbl:470], [app/cbl/CBTRN02C.cbl:506] |
| ` TRANCAT-CD` | `9(04)` | 4 | 14-17 | `●` from `DALYTRAN-CAT-CD` [app/cbl/CBTRN02C.cbl:471], [app/cbl/CBTRN02C.cbl:507] |
| `TRAN-CAT-BAL` | `S9(09)V99` | 11 | 18-28 | `●` **stored, accumulated**: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, no ROUNDED, no ON SIZE ERROR [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527] |
| `FILLER` | `X(22)` | 22 | 29-50 | `◐` not cleared by `INITIALIZE` on the create path [app/cbl/CBTRN02C.cbl:504] |

`●` The FD view of the same record splits the non-key part differently:
`FD-FD-TRAN-CAT-DATA PIC X(33)` (note the doubled `FD-` prefix, a source typo)
[app/cbl/CBTRN02C.cbl:97].

### 1.4 `ACCOUNT-RECORD` — the account master (REWRITten by `CBTRN02C`)

`●` Defined in `CVACT01Y`, documented `RECLN 300` [app/cpy/CVACT01Y.cpy:1-17];
included at [app/cbl/CBTRN02C.cbl:121] and [app/cbl/CBTRN01C.cbl:119].
Already in the canonical ledger from `interest-calculation`.

| Field | PIC | Len | Pos `◐` | Used by this unit |
|---|---|---|---|---|
| `ACCT-ID` | `9(11)` | 11 | 1-11 | `●` KSDS key via `FD-ACCT-ID` [app/cbl/CBTRN02C.cbl:54], [app/cbl/CBTRN02C.cbl:394]. `●` **Also WRITTEN, in `CBTRN01C` only**: `MOVE XREF-ACCT-ID TO ACCT-ID` [app/cbl/CBTRN01C.cbl:175] stages the lookup key inside the result buffer, which the `READ ... INTO ACCOUNT-RECORD` then overwrites [app/cbl/CBTRN01C.cbl:243]. See §4.1 |
| `ACCT-ACTIVE-STATUS` | `X(01)` | 1 | 12 | `●` **never referenced** [app/cbl/CBTRN02C.cbl:193-727] |
| `ACCT-CURR-BAL` | `S9(10)V99` | 12 | 13-24 | `●` mutated: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL` [app/cbl/CBTRN02C.cbl:547] |
| `ACCT-CREDIT-LIMIT` | `S9(10)V99` | 12 | 25-36 | `●` read-only threshold, `>=` comparison [app/cbl/CBTRN02C.cbl:407] |
| `ACCT-CASH-CREDIT-LIMIT` | `S9(10)V99` | 12 | 37-48 | `●` **never referenced** |
| `ACCT-OPEN-DATE` | `X(10)` | 10 | 49-58 | `●` **never referenced** |
| `ACCT-EXPIRAION-DATE` | `X(10)` | 10 | 59-68 | `●` read-only; compared alphanumerically against `DALYTRAN-ORIG-TS (1:10)` [app/cbl/CBTRN02C.cbl:414]. Source typo preserved [app/cpy/CVACT01Y.cpy:11] |
| `ACCT-REISSUE-DATE` | `X(10)` | 10 | 69-78 | `●` **never referenced** |
| `ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | 12 | 79-90 | `●` mutated when `DALYTRAN-AMT >= 0` [app/cbl/CBTRN02C.cbl:549]; operand of the limit test [app/cbl/CBTRN02C.cbl:403] |
| `ACCT-CURR-CYC-DEBIT` | `S9(10)V99` | 12 | 91-102 | `●` mutated when `DALYTRAN-AMT < 0`, therefore accumulates negatives [app/cbl/CBTRN02C.cbl:551]; **subtracted** in the limit test [app/cbl/CBTRN02C.cbl:404] |
| `ACCT-ADDR-ZIP` | `X(10)` | 10 | 103-112 | `●` **never referenced** |
| `ACCT-GROUP-ID` | `X(10)` | 10 | 113-122 | `●` **never referenced** here (it is the interest unit's pricing key) |
| `FILLER` | `X(178)` | 178 | 123-300 | `●` carried through the REWRITE unchanged [app/cbl/CBTRN02C.cbl:554] |

---

## 2. Records the unit READS

### 2.1 `DALYTRAN-RECORD` — the daily transaction input (owned by this unit)

`●` Defined in `CVTRA06Y`, documented `RECLN = 350`
[app/cpy/CVTRA06Y.cpy:1-18]; included at [app/cbl/CBTRN02C.cbl:102] and
[app/cbl/CBTRN01C.cbl:99]. `●` Field-for-field identical to `TRAN-RECORD`
(same order, same pictures, same FILLER), differing only in the `DALYTRAN-`
prefix: compare [app/cpy/CVTRA06Y.cpy:4-18] with [app/cpy/CVTRA05Y.cpy:4-18].

| Field | PIC | Len | Pos `◐` | Role in this unit |
|---|---|---|---|---|
| `DALYTRAN-ID` | `X(16)` | 16 | 1-16 | `●` becomes `TRAN-ID`, the master key [app/cbl/CBTRN02C.cbl:425] |
| `DALYTRAN-TYPE-CD` | `X(02)` | 2 | 17-18 | `●` TCATBAL key part [app/cbl/CBTRN02C.cbl:470] |
| `DALYTRAN-CAT-CD` | `9(04)` | 4 | 19-22 | `●` TCATBAL key part [app/cbl/CBTRN02C.cbl:471] |
| `DALYTRAN-SOURCE` | `X(10)` | 10 | 23-32 | `●` copied [app/cbl/CBTRN02C.cbl:428] |
| `DALYTRAN-DESC` | `X(100)` | 100 | 33-132 | `●` copied in full [app/cbl/CBTRN02C.cbl:429] |
| `DALYTRAN-AMT` | `S9(09)V99` | 11 | 133-143 | `●` the money: limit test [app/cbl/CBTRN02C.cbl:405], category balance [app/cbl/CBTRN02C.cbl:508], account balance [app/cbl/CBTRN02C.cbl:547-551] |
| `DALYTRAN-MERCHANT-ID` | `9(09)` | 9 | 144-152 | `●` copied |
| `DALYTRAN-MERCHANT-NAME` | `X(50)` | 50 | 153-202 | `●` copied |
| `DALYTRAN-MERCHANT-CITY` | `X(50)` | 50 | 203-252 | `●` copied |
| `DALYTRAN-MERCHANT-ZIP` | `X(10)` | 10 | 253-262 | `●` copied |
| `DALYTRAN-CARD-NUM` | `X(16)` | 16 | 263-278 | `●` the xref lookup key [app/cbl/CBTRN02C.cbl:382], [app/cbl/CBTRN01C.cbl:171] |
| `DALYTRAN-ORIG-TS` | `X(26)` | 26 | 279-304 | `●` bytes 1-10 are the expiry comparand [app/cbl/CBTRN02C.cbl:414] |
| `DALYTRAN-PROC-TS` | `X(26)` | 26 | 305-330 | `●` read, never used |
| `FILLER` | `X(20)` | 20 | 331-350 | `●` |

### 2.2 `CARD-XREF-RECORD` — card / account / customer cross reference

`●` `CVACT03Y`, `RECLN 50` [app/cpy/CVACT03Y.cpy:1-8]; included at
[app/cbl/CBTRN02C.cbl:112], [app/cbl/CBTRN01C.cbl:109]. Already in the
canonical ledger.

| Field | PIC | Len | Pos `◐` | Role |
|---|---|---|---|---|
| `XREF-CARD-NUM` | `X(16)` | 16 | 1-16 | `●` KSDS key [app/cbl/CBTRN02C.cbl:43]. `●` **Also WRITTEN, in `CBTRN01C` only**: `MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM` [app/cbl/CBTRN01C.cbl:171] stages the lookup key inside the result buffer, which the `READ ... INTO CARD-XREF-RECORD` then overwrites [app/cbl/CBTRN01C.cbl:229]. See §4.1 |
| `XREF-CUST-ID` | `9(09)` | 9 | 17-25 | `●` displayed by `CBTRN01C` [app/cbl/CBTRN01C.cbl:238], unused by `CBTRN02C` |
| `XREF-ACCT-ID` | `9(11)` | 11 | 26-36 | `●` the account resolved from the card; drives the account read [app/cbl/CBTRN02C.cbl:394] and the TCATBAL key [app/cbl/CBTRN02C.cbl:469] |
| `FILLER` | `X(14)` | 14 | 37-50 | `●` |

### 2.3 Copybooks included but whose records are never read

- `●` `CVCUS01Y` — customer layout, included in `CBTRN01C`
  [app/cbl/CBTRN01C.cbl:104]; the customer file is opened and closed but never
  READ [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:381]. Not in this
  packet's file list, so its fields are not dictionaried here.
- `●` `CVACT02Y` — card layout, included in `CBTRN01C`
  [app/cbl/CBTRN01C.cbl:114]; the card file is likewise never READ
  [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:417].

---

## 3. FD record areas (program-local views)

`●` `CBTRN02C` [app/cbl/CBTRN02C.cbl:66-97]:

| FD 01-level | Layout | Total |
|---|---|---|
| `FD-TRAN-RECORD` | `FD-TRAN-ID X(16)` + `FD-CUST-DATA X(334)` | 350 |
| `FD-TRANFILE-REC` | `FD-TRANS-ID X(16)` + `FD-ACCT-DATA X(334)` | 350 |
| `FD-XREFFILE-REC` | `FD-XREF-CARD-NUM X(16)` + `FD-XREF-DATA X(34)` | 50 |
| `FD-REJS-RECORD` | `FD-REJECT-RECORD X(350)` + `FD-VALIDATION-TRAILER X(80)` | 430 |
| `FD-ACCTFILE-REC` | `FD-ACCT-ID 9(11)` + `FD-ACCT-DATA X(289)` | 300 |
| `FD-TRAN-CAT-BAL-RECORD` | `FD-TRAN-CAT-KEY` (`FD-TRANCAT-ACCT-ID 9(11)`, `FD-TRANCAT-TYPE-CD X(02)`, `FD-TRANCAT-CD 9(04)`) + `FD-FD-TRAN-CAT-DATA X(33)` | 50 |

`●` `CBTRN01C` [app/cbl/CBTRN01C.cbl:66-94] declares the same
`FD-TRAN-RECORD`, `FD-TRANFILE-REC`, `FD-XREFFILE-REC` and `FD-ACCTFILE-REC`,
plus `FD-CUSTFILE-REC` (`FD-CUST-ID 9(09)` + `FD-CUST-DATA X(491)` = 500) and
`FD-CARDFILE-REC` (`FD-CARD-NUM X(16)` + `FD-CARD-DATA X(134)` = 150).

`●` Name collisions inside these FDs: `FD-CUST-DATA` is `X(334)` in the daily
transaction FD and `X(491)` in the customer FD [app/cbl/CBTRN01C.cbl:69],
[app/cbl/CBTRN01C.cbl:74]; `FD-ACCT-DATA` is `X(289)` in the account FD and
`X(334)` in the transaction FD [app/cbl/CBTRN01C.cbl:89],
[app/cbl/CBTRN01C.cbl:94], [app/cbl/CBTRN02C.cbl:74],
[app/cbl/CBTRN02C.cbl:89].

---

## 4. Program working storage (computed, non-persisted)

`●` `CBTRN02C`:

| Field | PIC | Computed or stored | Meaning |
|---|---|---|---|
| `WS-TRANSACTION-COUNT` | `9(09) VALUE 0` | computed | `●` records read from DALYTRAN [app/cbl/CBTRN02C.cbl:185], [app/cbl/CBTRN02C.cbl:206] |
| `WS-REJECT-COUNT` | `9(09) VALUE 0` | computed | `●` rejects; `> 0` forces RC=4 [app/cbl/CBTRN02C.cbl:186], [app/cbl/CBTRN02C.cbl:229-231] |
| `WS-TEMP-BAL` | `S9(09)V99` | computed | `●` projected exposure; **one digit shorter** than its `S9(10)V99` operands [app/cbl/CBTRN02C.cbl:187], [app/cbl/CBTRN02C.cbl:403-405] |
| `WS-CREATE-TRANCAT-REC` | `X(01) VALUE 'N'` | computed | `●` `'Y'` = create a new TCATBAL row, `'N'` = rewrite [app/cbl/CBTRN02C.cbl:190], [app/cbl/CBTRN02C.cbl:473-478] |
| `END-OF-FILE` | `X(01) VALUE 'N'` | computed | `●` `'Y'` on DALYTRAN status `'10'` [app/cbl/CBTRN02C.cbl:146], [app/cbl/CBTRN02C.cbl:361] |
| `APPL-RESULT` | `S9(9) COMP` | computed | `●` 0 = ok (`88 APPL-AOK`), 16 = EOF (`88 APPL-EOF`), 8 = seed, 12 = error [app/cbl/CBTRN02C.cbl:142-144] |
| `COBOL-TS` | group of `X(04)`,`X(02)`×5,`X(02)`,`X(05)` | computed | `●` raw `FUNCTION CURRENT-DATE` split [app/cbl/CBTRN02C.cbl:150-158] |
| `DB2-FORMAT-TS` | `X(26)` | computed | `●` `YYYY-MM-DD-HH.MM.SS.mm0000` [app/cbl/CBTRN02C.cbl:159-174], [app/cbl/CBTRN02C.cbl:692-705] |
| `IO-STATUS` / `IO-STATUS-04` | `X(02)` / `9`+`999` | computed | `●` file-status rendering for diagnostics [app/cbl/CBTRN02C.cbl:131-140], [app/cbl/CBTRN02C.cbl:714-727] |
| `ABCODE` / `TIMING` | `S9(9) BINARY` | computed | `●` `CEE3ABD` arguments: 999 / 0 [app/cbl/CBTRN02C.cbl:147-148], [app/cbl/CBTRN02C.cbl:707-711] |

`●` `CBTRN01C` adds `WS-MISC-VARIABLES` with `WS-XREF-READ-STATUS PIC 9(04)`
and `WS-ACCT-READ-STATUS PIC 9(04)`, both set to 0 or 4 only
[app/cbl/CBTRN01C.cbl:149-151], [app/cbl/CBTRN01C.cbl:233],
[app/cbl/CBTRN01C.cbl:247], and `END-OF-DAILY-TRANS-FILE PIC X(01) VALUE 'N'`
[app/cbl/CBTRN01C.cbl:146].

### 4.1 `CBTRN01C` has no scratch key fields — it stages keys in the record buffers

`●` `CBTRN01C` declares no working-storage field to hold a lookup key
[app/cbl/CBTRN01C.cbl:145-152]. Instead it writes each key into the **first
field of the copybook record the matching READ is about to overwrite**:

| Target field | Owning record (copybook) | Written at | Overwritten by | Net effect |
|---|---|---|---|---|
| `XREF-CARD-NUM` | `CARD-XREF-RECORD`, `CVACT03Y` [app/cpy/CVACT03Y.cpy:4-5] | `MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM` [app/cbl/CBTRN01C.cbl:171] | `READ XREF-FILE RECORD INTO CARD-XREF-RECORD` [app/cbl/CBTRN01C.cbl:229] | `●` value survives only as far as `MOVE XREF-CARD-NUM TO FD-XREF-CARD-NUM` [app/cbl/CBTRN01C.cbl:228] |
| `ACCT-ID` | `ACCOUNT-RECORD`, `CVACT01Y` [app/cpy/CVACT01Y.cpy:4-5] | `MOVE XREF-ACCT-ID TO ACCT-ID` [app/cbl/CBTRN01C.cbl:175] | `READ ACCOUNT-FILE RECORD INTO ACCOUNT-RECORD` [app/cbl/CBTRN01C.cbl:243] | `●` value survives only as far as `MOVE ACCT-ID TO FD-ACCT-ID` [app/cbl/CBTRN01C.cbl:242] |

- `●` These are the **only** two fields of any shared copybook record that
  `CBTRN01C` mutates; the program issues no `WRITE`, `REWRITE` or `DELETE`
  [app/cbl/CBTRN01C.cbl:154-489], so nothing reaches a dataset.
- `●` Neither move happens in `CBTRN02C`, which keys its reads directly:
  `MOVE DALYTRAN-CARD-NUM TO FD-XREF-CARD-NUM` [app/cbl/CBTRN02C.cbl:382] and
  `MOVE XREF-ACCT-ID TO FD-ACCT-ID` [app/cbl/CBTRN02C.cbl:394].
- `◐` Consequence for readers of `CARD-XREF-RECORD` and `ACCOUNT-RECORD` in
  `CBTRN01C`: after a *failed* (`INVALID KEY`) read, the key field holds the
  value the program staged while the rest of the record holds the previous
  iteration's data [app/cbl/CBTRN01C.cbl:231-233],
  [app/cbl/CBTRN01C.cbl:245-247] — a half-stale buffer. Nothing in the program
  reads it in that state, but see analysis §1.2 step 5 for the empty-file case
  where the staged value is itself uninitialised.

---

## 5. Files and their keys

| Logical name | DD | Dataset | Org / key | Access by this unit |
|---|---|---|---|---|
| `DALYTRAN-FILE` | `DALYTRAN` | `AWS.M2.CARDDEMO.DALYTRAN.PS` [app/jcl/POSTTRAN.jcl:30-31] | `●` SEQUENTIAL, no key [app/cbl/CBTRN02C.cbl:29-32] | `●` READ only |
| `TRANSACT-FILE` | `TRANFILE` | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:28-29] | `●` INDEXED, `KEYS(16 0)` = `TRAN-ID` [app/jcl/TRANFILE.jcl:53] | `●` `OPEN OUTPUT` + `WRITE` in `CBTRN02C` [app/cbl/CBTRN02C.cbl:256], [app/cbl/CBTRN02C.cbl:564]; `OPEN INPUT`, never read, in `CBTRN01C` [app/cbl/CBTRN01C.cbl:345] |
| `XREF-FILE` | `XREFFILE` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:32-33] | `●` INDEXED, key `FD-XREF-CARD-NUM` [app/cbl/CBTRN02C.cbl:43] | `●` random READ |
| `DALYREJS-FILE` | `DALYREJS` | `AWS.M2.CARDDEMO.DALYREJS(+1)` [app/jcl/POSTTRAN.jcl:34-38] | `●` SEQUENTIAL, `RECFM=F LRECL=430` | `●` `OPEN OUTPUT` + `WRITE` |
| `ACCOUNT-FILE` | `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:39-40] | `●` INDEXED, key `FD-ACCT-ID` [app/cbl/CBTRN02C.cbl:54] | `●` `OPEN I-O`, READ + REWRITE |
| `TCATBAL-FILE` | `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:41-42] | `●` INDEXED, key `FD-TRAN-CAT-KEY` (17 bytes) [app/cbl/CBTRN02C.cbl:60], [app/cbl/CBTRN02C.cbl:93-96] | `●` `OPEN I-O`, READ + WRITE + REWRITE |
| `CUSTOMER-FILE` | `CUSTFILE` | `○` no DD in any packet JCL | `●` INDEXED, key `FD-CUST-ID` [app/cbl/CBTRN01C.cbl:37] | `●` opened/closed only, `CBTRN01C` |
| `CARD-FILE` | `CARDFILE` | `○` no DD in any packet JCL | `●` INDEXED, key `FD-CARD-NUM` [app/cbl/CBTRN01C.cbl:49] | `●` opened/closed only, `CBTRN01C` |

### 5.1 VSAM cluster definitions owned by this unit

- `●` `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`: `CYLINDERS(1 5)`,
  `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(350 350)`,
  `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`, with `.DATA` and `.INDEX`
  components [app/jcl/TRANFILE.jcl:49-62].
- `●` `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX`: `RELATE` to the KSDS,
  `KEYS(26 304)` (= `TRAN-PROC-TS`), `NONUNIQUEKEY`, `UPGRADE`,
  `RECORDSIZE(350,350)`, `VOLUMES(AWSHJ1)`, `CYLINDERS(5,1)`
  [app/jcl/TRANIDX.jcl:25-34], [app/jcl/TRANFILE.jcl:82-91].
- `●` `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH`: `PATHENTRY` on the AIX
  [app/jcl/TRANIDX.jcl:42-44], [app/jcl/TRANFILE.jcl:99-101].
- `●` `AWS.M2.CARDDEMO.DALYREJS`: GDG base, `LIMIT(5)`, `SCRATCH`
  [app/jcl/DALYREJS.jcl:24-28].
- `●` `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)`: sort output,
  `DISP=(NEW,CATLG,DELETE)`, `UNIT=SYSDA`, `DCB=(*.SORTIN)`,
  `SPACE=(CYL,(1,1),RLSE)` [app/jcl/COMBTRAN.jcl:33-37].

### 5.2 Datasets referenced but defined elsewhere

- `●` `AWS.M2.CARDDEMO.DALYTRAN.PS` — the daily input [app/jcl/POSTTRAN.jcl:31].
- `●` `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — the seed file REPROed into the
  transaction master [app/jcl/TRANFILE.jcl:70].
- `●` `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` — sort input
  [app/jcl/COMBTRAN.jcl:24]; `○` its creator is outside this packet.
- `●` `AWS.M2.CARDDEMO.SYSTRAN(0)` — sort input, the interest run's output GDG
  [app/jcl/COMBTRAN.jcl:26].
- `●` `AWS.M2.CARDDEMO.LOADLIB` — STEPLIB [app/jcl/POSTTRAN.jcl:25].
- `●` CICS file names `TRANSACT` and `CXACAIX` in region `CICSAWSA`
  [app/jcl/TRANFILE.jcl:26-27].

---

## 6. File-status values the unit tests

| Value | Tested where | Meaning as used |
|---|---|---|
| `'00'` | everywhere, e.g. [app/cbl/CBTRN02C.cbl:239], [app/cbl/CBTRN02C.cbl:512] | `●` success |
| `'10'` | [app/cbl/CBTRN02C.cbl:351], [app/cbl/CBTRN01C.cbl:207] | `●` end of the sequential daily file |
| `'23'` | [app/cbl/CBTRN02C.cbl:481] | `●` TCATBAL record not found — tolerated, triggers the create path |
| `'9x'` | [app/cbl/CBTRN02C.cbl:716], [app/cbl/CBTRN01C.cbl:478] | `●` recognised only for *display* formatting, never for control flow |
| any other | `MOVE 12 TO APPL-RESULT` then abend | `●` [app/cbl/CBTRN02C.cbl:354], [app/cbl/CBTRN02C.cbl:484] |

`●` Abend code: `CEE3ABD` with `ABCODE = 999`, `TIMING = 0`
[app/cbl/CBTRN02C.cbl:707-711], [app/cbl/CBTRN01C.cbl:469-473].
`●` Normal completion codes: 0, or 4 when at least one transaction was rejected
[app/cbl/CBTRN02C.cbl:229-231].
