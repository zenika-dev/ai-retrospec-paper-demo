# Entities — transaction-posting

## DALYTRAN-RECORD (Daily Transaction)

- **Unit:** transaction-posting
- **Role:** Daily transaction input record — the raw transaction data read from the daily transaction flat file. This is the input to the posting batch.
- **Defining anchor:** [app/cpy/CVTRA06Y.cpy:4]
- **Fields:**
  - `DALYTRAN-ID` (X(16)) — transaction ID. [app/cpy/CVTRA06Y.cpy:5]
  - `DALYTRAN-TYPE-CD` (X(02)) — transaction type code. [app/cpy/CVTRA06Y.cpy:6]
  - `DALYTRAN-CAT-CD` (9(04)) — transaction category code. [app/cpy/CVTRA06Y.cpy:7]
  - `DALYTRAN-SOURCE` (X(10)) — transaction source. [app/cpy/CVTRA06Y.cpy:8]
  - `DALYTRAN-DESC` (X(100)) — transaction description. [app/cpy/CVTRA06Y.cpy:9]
  - `DALYTRAN-AMT` (S9(09)V99) — signed transaction amount. [app/cpy/CVTRA06Y.cpy:10]
  - `DALYTRAN-MERCHANT-ID` (9(09)) — merchant ID. [app/cpy/CVTRA06Y.cpy:11]
  - `DALYTRAN-MERCHANT-NAME` (X(50)) — merchant name. [app/cpy/CVTRA06Y.cpy:12]
  - `DALYTRAN-MERCHANT-CITY` (X(50)) — merchant city. [app/cpy/CVTRA06Y.cpy:13]
  - `DALYTRAN-MERCHANT-ZIP` (X(10)) — merchant ZIP code. [app/cpy/CVTRA06Y.cpy:14]
  - `DALYTRAN-CARD-NUM` (X(16)) — card number. [app/cpy/CVTRA06Y.cpy:15]
  - `DALYTRAN-ORIG-TS` (X(26)) — original timestamp. [app/cpy/CVTRA06Y.cpy:16]
  - `DALYTRAN-PROC-TS` (X(26)) — processing timestamp. [app/cpy/CVTRA06Y.cpy:17]
  - `FILLER` (X(20)) — padding to 350 bytes. [app/cpy/CVTRA06Y.cpy:18]
- **File:** DALYTRAN-FILE (DD: DALYTRAN), sequential, INPUT. [app/cbl/CBTRN02C.cbl:29-32, 238]
- **DSN:** `AWS.M2.CARDDEMO.DALYTRAN.PS`. [app/jcl/POSTTRAN.jcl:30-31]

## TRAN-RECORD (Transaction Master Record)

- **Unit:** transaction-posting
- **Role:** Posted transaction record written to the transaction master VSAM file. The output of the posting batch for each valid transaction.
- **Defining anchor:** [app/cpy/CVTRA05Y.cpy:4]
- **Fields:**
  - `TRAN-ID` (X(16)) — transaction ID (primary key). [app/cpy/CVTRA05Y.cpy:5]
  - `TRAN-TYPE-CD` (X(02)) — transaction type code. [app/cpy/CVTRA05Y.cpy:6]
  - `TRAN-CAT-CD` (9(04)) — transaction category code. [app/cpy/CVTRA05Y.cpy:7]
  - `TRAN-SOURCE` (X(10)) — transaction source. [app/cpy/CVTRA05Y.cpy:8]
  - `TRAN-DESC` (X(100)) — transaction description. [app/cpy/CVTRA05Y.cpy:9]
  - `TRAN-AMT` (S9(09)V99) — signed transaction amount. [app/cpy/CVTRA05Y.cpy:10]
  - `TRAN-MERCHANT-ID` (9(09)) — merchant ID. [app/cpy/CVTRA05Y.cpy:11]
  - `TRAN-MERCHANT-NAME` (X(50)) — merchant name. [app/cpy/CVTRA05Y.cpy:12]
  - `TRAN-MERCHANT-CITY` (X(50)) — merchant city. [app/cpy/CVTRA05Y.cpy:13]
  - `TRAN-MERCHANT-ZIP` (X(10)) — merchant ZIP code. [app/cpy/CVTRA05Y.cpy:14]
  - `TRAN-CARD-NUM` (X(16)) — card number. [app/cpy/CVTRA05Y.cpy:15]
  - `TRAN-ORIG-TS` (X(26)) — original timestamp. [app/cpy/CVTRA05Y.cpy:16]
  - `TRAN-PROC-TS` (X(26)) — processing timestamp (set by CBTRN02C). [app/cpy/CVTRA05Y.cpy:17]
  - `FILLER` (X(20)) — padding to 350 bytes. [app/cpy/CVTRA05Y.cpy:18]
- **File:** TRANSACT-FILE (DD: TRANFILE), VSAM KSDS, random access by `FD-TRANS-ID`, OUTPUT. [app/cbl/CBTRN02C.cbl:34-38, 256]
- **DSN:** `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`. [app/jcl/POSTTRAN.jcl:28-29]
- **VSAM definition:** KSDS, KEYS(16,0), RECORDSIZE(350,350). [app/jcl/TRANFILE.jcl:49-58]
- **Alternate index:** `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX`, KEYS(26,304), NONUNIQUEKEY, on `TRAN-PROC-TS` (offset 304). [app/jcl/TRANFILE.jcl:82-91]

## CARD-XREF-RECORD (Card Cross-Reference)

- **Unit:** transaction-posting
- **Role:** Card cross-reference record — maps a card number to a customer ID and account ID. Used during validation to resolve the account for a transaction's card number.
- **Defining anchor:** [app/cpy/CVACT03Y.cpy:4]
- **Fields:**
  - `XREF-CARD-NUM` (X(16)) — card number (primary key). [app/cpy/CVACT03Y.cpy:5]
  - `XREF-CUST-ID` (9(09)) — customer number. [app/cpy/CVACT03Y.cpy:6]
  - `XREF-ACCT-ID` (9(11)) — account ID (used for account lookup). [app/cpy/CVACT03Y.cpy:7]
  - `FILLER` (X(14)) — padding to 50 bytes. [app/cpy/CVACT03Y.cpy:8]
- **File:** XREF-FILE (DD: XREFFILE), VSAM KSDS, random access by `FD-XREF-CARD-NUM`, INPUT. [app/cbl/CBTRN02C.cbl:40-44, 275]
- **DSN:** `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`. [app/jcl/POSTTRAN.jcl:32-33]

## ACCOUNT-RECORD (Account Master — partial view, this unit)

- **Unit:** transaction-posting
- **Role:** Account master record — read during validation (credit limit, expiration date) and updated during posting (current balance, cycle credit/debit totals).
- **Defining anchor:** [app/cpy/CVACT01Y.cpy:4]
- **Fields used in this unit:**
  - `ACCT-ID` (9(11)) — account ID (primary key). [app/cpy/CVACT01Y.cpy:5]
  - `ACCT-CURR-BAL` (S9(10)V99) — current balance, updated with `ADD DALYTRAN-AMT` on post. [app/cpy/CVACT01Y.cpy:7, app/cbl/CBTRN02C.cbl:547]
  - `ACCT-CREDIT-LIMIT` (S9(10)V99) — credit limit, checked against projected cycle balance. [app/cpy/CVACT01Y.cpy:8, app/cbl/CBTRN02C.cbl:407]
  - `ACCT-EXPIRAION-DATE` (X(10)) — expiration date, checked against `DALYTRAN-ORIG-TS(1:10)`. [app/cpy/CVACT01Y.cpy:11, app/cbl/CBTRN02C.cbl:414]
  - `ACCT-CURR-CYC-CREDIT` (S9(10)V99) — current cycle credit total, updated with positive `DALYTRAN-AMT`. [app/cpy/CVACT01Y.cpy:13, app/cbl/CBTRN02C.cbl:549]
  - `ACCT-CURR-CYC-DEBIT` (S9(10)V99) — current cycle debit total, updated with negative `DALYTRAN-AMT`. [app/cpy/CVACT01Y.cpy:14, app/cbl/CBTRN02C.cbl:551]
- **File:** ACCOUNT-FILE (DD: ACCTFILE), VSAM KSDS, random access by `FD-ACCT-ID`, I-O mode. [app/cbl/CBTRN02C.cbl:51-55, 311]
- **DSN:** `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`. [app/jcl/POSTTRAN.jcl:39-40]

## TRAN-CAT-BAL-RECORD (Transaction Category Balance)

- **Unit:** transaction-posting
- **Role:** Per-account, per-transaction-type, per-transaction-category balance record — created or updated during posting to track the running balance for each category. Used by the interest calculation batch.
- **Defining anchor:** [app/cpy/CVTRA01Y.cpy:4]
- **Fields:**
  - `TRANCAT-ACCT-ID` (9(11)) — account ID (key part 1). [app/cpy/CVTRA01Y.cpy:6]
  - `TRANCAT-TYPE-CD` (X(02)) — transaction type code (key part 2). [app/cpy/CVTRA01Y.cpy:7]
  - `TRANCAT-CD` (9(04)) — transaction category code (key part 3). [app/cpy/CVTRA01Y.cpy:8]
  - `TRAN-CAT-BAL` (S9(09)V99) — category balance, updated with `ADD DALYTRAN-AMT`. [app/cpy/CVTRA01Y.cpy:9, app/cbl/CBTRN02C.cbl:508, 527]
  - `FILLER` (X(22)) — padding to 50 bytes. [app/cpy/CVTRA01Y.cpy:10]
- **Composite key:** `TRAN-CAT-KEY` = `TRANCAT-ACCT-ID` + `TRANCAT-TYPE-CD` + `TRANCAT-CD` (17 bytes). [app/cpy/CVTRA01Y.cpy:5-8]
- **File:** TCATBAL-FILE (DD: TCATBALF), VSAM KSDS, random access by `FD-TRAN-CAT-KEY`, I-O mode. [app/cbl/CBTRN02C.cbl:57-61, 329]
- **DSN:** `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`. [app/jcl/POSTTRAN.jcl:41-42]

## REJECT-RECORD (Daily Rejects)

- **Unit:** transaction-posting
- **Role:** Reject record — written for each transaction that fails validation. Contains the original transaction data plus a validation trailer with the failure reason code and description.
- **Defining anchor:** [app/cbl/CBTRN02C.cbl:176-178]
- **Fields:**
  - `REJECT-TRAN-DATA` (X(350)) — original DALYTRAN-RECORD data. [app/cbl/CBTRN02C.cbl:177]
  - `VALIDATION-TRAILER` (X(80)) — failure reason code + description. [app/cbl/CBTRN02C.cbl:178]
    - `WS-VALIDATION-FAIL-REASON` (9(04)) — numeric reason code (100, 101, 102, 103, 109). [app/cbl/CBTRN02C.cbl:181]
    - `WS-VALIDATION-FAIL-REASON-DESC` (X(76)) — human-readable description. [app/cbl/CBTRN02C.cbl:182]
- **File:** DALYREJS-FILE (DD: DALYREJS), sequential, OUTPUT. [app/cbl/CBTRN02C.cbl:46-49, 293]
- **Record length:** 430 bytes (350 + 80). [app/cbl/CBTRN02C.cbl:83-84, app/jcl/POSTTRAN.jcl:36]
- **DSN:** `AWS.M2.CARDDEMO.DALYREJS(+1)` — generation data group (LIMIT 5). [app/jcl/POSTTRAN.jcl:38, app/jcl/DALYREJS.jcl:24-27]

## Relationships

- **DALYTRAN-RECORD → CARD-XREF-RECORD**: lookup by `DALYTRAN-CARD-NUM` = `XREF-CARD-NUM`. ● [app/cbl/CBTRN02C.cbl:382-383]
- **CARD-XREF-RECORD → ACCOUNT-RECORD**: lookup by `XREF-ACCT-ID` = `ACCT-ID`. ● [app/cbl/CBTRN02C.cbl:394-395]
- **DALYTRAN-RECORD → TRAN-RECORD**: field-by-field copy during posting (12 fields + generated `TRAN-PROC-TS`). ● [app/cbl/CBTRN02C.cbl:425-438]
- **DALYTRAN-RECORD → TRAN-CAT-BAL-RECORD**: amount added to category balance during posting. ● [app/cbl/CBTRN02C.cbl:508, 527]
- **DALYTRAN-RECORD → ACCOUNT-RECORD**: amount added to account balance and cycle totals during posting. ● [app/cbl/CBTRN02C.cbl:547-551]
- **DALYTRAN-RECORD → REJECT-RECORD**: rejected transaction data copied to reject record. ● [app/cbl/CBTRN02C.cbl:447]
