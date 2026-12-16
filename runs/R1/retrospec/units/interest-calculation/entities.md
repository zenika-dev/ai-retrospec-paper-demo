# Unit `interest-calculation` — Entities (verbatim source names)

For merge into `retrospec/ledger/canonical.md` by the orchestrator.
`retrospec/ledger/canonical.md` did not exist at excavation time (this unit is
the first excavated), so every name below is the VERBATIM name found in the
source — nothing normalised, nothing invented.
`●` CONFIRMED · `◐` INFERRED · `○` GAP.

---

## Records / structures

- `●` **`TRAN-CAT-BAL-RECORD`** — transaction category balance: the balance
  carried by one account for one (transaction type, transaction category) pair;
  the driver record of the interest run. [app/cpy/CVTRA01Y.cpy:4-10]
- `●` **`TRAN-CAT-KEY`** — its composite key: account id + transaction type code
  + transaction category code. [app/cpy/CVTRA01Y.cpy:5-8]
- `●` **`DIS-GROUP-RECORD`** — disclosure group: the interest-rate table row for
  one (account group, transaction type, transaction category).
  [app/cpy/CVTRA02Y.cpy:4-10]
- `●` **`DIS-GROUP-KEY`** — its composite key.
  [app/cpy/CVTRA02Y.cpy:5-8]
- `●` **`ACCOUNT-RECORD`** — the account master entity; read and REWRITten by
  this unit. [app/cpy/CVACT01Y.cpy:4-17], [app/cbl/CBACT04C.cbl:356]
- `●` **`CARD-XREF-RECORD`** — card / account / customer cross reference; used
  here to resolve an account id to its card number.
  [app/cpy/CVACT03Y.cpy:4-8], [app/cbl/CBACT04C.cbl:495]
- `●` **`TRAN-RECORD`** — the transaction entity; this unit creates instances of
  it representing accrued interest. [app/cpy/CVTRA05Y.cpy:4-18],
  [app/cbl/CBACT04C.cbl:500]

## Key business identifiers

- `●` **`ACCT-GROUP-ID`** (`PIC X(10)`, on the account) — the account's pricing
  / disclosure group; the link from an account to its rates.
  [app/cpy/CVACT01Y.cpy:16], [app/cbl/CBACT04C.cbl:210]
- `●` **`DIS-ACCT-GROUP-ID`** (`PIC X(10)`, on the rate row) — the same concept
  on the rate side of the relationship. [app/cpy/CVTRA02Y.cpy:6]
- `●` **`TRANCAT-TYPE-CD`** / **`DIS-TRAN-TYPE-CD`** / **`TRAN-TYPE-CD`**
  (`PIC X(02)`) — transaction type code; the same concept under three names
  across the balance record, the rate record and the transaction record.
  [app/cpy/CVTRA01Y.cpy:7], [app/cpy/CVTRA02Y.cpy:7], [app/cpy/CVTRA05Y.cpy:6]
- `●` **`TRANCAT-CD`** / **`DIS-TRAN-CAT-CD`** / **`TRAN-CAT-CD`**
  (`9(04)`) — transaction category code, likewise under three names.
  [app/cpy/CVTRA01Y.cpy:8], [app/cpy/CVTRA02Y.cpy:8], [app/cpy/CVTRA05Y.cpy:7]
- `●` **`TRANCAT-ACCT-ID`** / **`ACCT-ID`** / **`XREF-ACCT-ID`** /
  **`FD-ACCT-ID`** (`9(11)`) — the account identifier across the four records.
  [app/cpy/CVTRA01Y.cpy:6], [app/cpy/CVACT01Y.cpy:5], [app/cpy/CVACT03Y.cpy:7],
  [app/cbl/CBACT04C.cbl:86]
- `●` **`XREF-CARD-NUM`** / **`TRAN-CARD-NUM`** (`PIC X(16)`) — the card number.
  [app/cpy/CVACT03Y.cpy:5], [app/cpy/CVTRA05Y.cpy:15]
- `●` **`DIS-INT-RATE`** (`PIC S9(04)V99`) — the interest rate held for a
  (group, type, category) and divided by the literal `1200` at use.
  [app/cpy/CVTRA02Y.cpy:9], [app/cbl/CBACT04C.cbl:464-465]
  `◐` That it is an **annual** rate **in percent** is inferred from that
  divisor read as 100 × 12 and from the receiving field name
  `WS-MONTHLY-INT` [app/cbl/CBACT04C.cbl:168]; the declaration itself carries
  no unit, comment or name component saying so [app/cpy/CVTRA02Y.cpy:9].
- `●` **`TRAN-ID`** (`PIC X(16)`) — the transaction identifier this unit mints
  as `PARM-DATE` + a 6-digit run sequence. [app/cpy/CVTRA05Y.cpy:5],
  [app/cbl/CBACT04C.cbl:476-480]

## Reserved / literal values observed

- `●` **`DEFAULT`** — reserved `ACCT-GROUP-ID` value, hard-coded as the rate
  fallback in the program and present in the data as `DEFAULT   `.
  [app/cbl/CBACT04C.cbl:437], [app/data/ASCII/discgrp.txt:18]
- `●` **`ZEROAPR`** — an account group present in the seeded rate data whose
  every rate is 0.00 (promotional / no-interest group).
  [app/data/ASCII/discgrp.txt:35-51]
- `●` **`A000000000`** — the only non-reserved account group id present in the
  seeded rate data. [app/data/ASCII/discgrp.txt:1-17]
- `●` **`'System'`** — the `TRAN-SOURCE` value marking a machine-generated
  transaction. [app/cbl/CBACT04C.cbl:484]
- `●` **transaction type `'01'` + category `'05'`** — the (type, category) pair
  that identifies an interest transaction. [app/cbl/CBACT04C.cbl:482-483]

## Programs / jobs

- `●` **`CBACT04C`** — the batch interest calculator program.
  [app/cbl/CBACT04C.cbl:23]
- `●` **`INTCALC`** — the JCL job that runs it ('INTEREST CALCULATOR').
  [app/jcl/INTCALC.jcl:1], [app/jcl/INTCALC.jcl:22]
- `●` **`DISCGRP`** — the JCL job that defines and loads the disclosure-group
  VSAM file ('DEFINE DISCLOSURE GROUP FILE'). [app/jcl/DISCGRP.jcl:1]

## Copybooks

- `●` **`CVTRA01Y`** — transaction category balance layout.
  [app/cpy/CVTRA01Y.cpy:1-10], used at [app/cbl/CBACT04C.cbl:97]
- `●` **`CVTRA02Y`** — disclosure group layout. [app/cpy/CVTRA02Y.cpy:1-10],
  used at [app/cbl/CBACT04C.cbl:107]
- `●` **`CVACT01Y`** — account layout. [app/cpy/CVACT01Y.cpy:1-17], used at
  [app/cbl/CBACT04C.cbl:112]
- `●` **`CVACT03Y`** — card xref layout. [app/cpy/CVACT03Y.cpy:1-8], used at
  [app/cbl/CBACT04C.cbl:102]
- `●` **`CVTRA05Y`** — transaction layout. [app/cpy/CVTRA05Y.cpy:1-18], used at
  [app/cbl/CBACT04C.cbl:117]

## Datasets (physical entities)

- `●` `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` [app/jcl/INTCALC.jcl:28]
- `●` `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` (+ `.AIX.PATH`)
  [app/jcl/INTCALC.jcl:30], [app/jcl/INTCALC.jcl:32]
- `●` `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` [app/jcl/INTCALC.jcl:34]
- `●` `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (loaded from
  `AWS.M2.CARDDEMO.DISCGRP.PS`) [app/jcl/INTCALC.jcl:36],
  [app/jcl/DISCGRP.jcl:57]
- `●` `AWS.M2.CARDDEMO.SYSTRAN` (GDG, `(+1)` written here)
  [app/jcl/INTCALC.jcl:41]
- `●` `AWS.M2.CARDDEMO.LOADLIB` [app/jcl/INTCALC.jcl:24]

## Naming collisions worth flagging at merge

- `●` `FD-XREF-CUST-NUM` (program FD) vs `XREF-CUST-ID` (copybook) name the same
  9-digit customer field. [app/cbl/CBACT04C.cbl:72], [app/cpy/CVACT03Y.cpy:6]
- `●` `FD-ACCT-DATA` is declared in two different FDs with two different
  lengths. [app/cbl/CBACT04C.cbl:87], [app/cbl/CBACT04C.cbl:92]
- `●` Source typos to preserve: `FD-FD-TRAN-CAT-DATA`
  [app/cbl/CBACT04C.cbl:67] and `ACCT-EXPIRAION-DATE`
  [app/cpy/CVACT01Y.cpy:11].
