# Cross-Cutting Business Rules

Lens 2 — business knowledge. Every fact carries a `file:line` anchor and a
confidence glyph (`●` confirmed, `◐` inferred, `○` gap).

Rules are extracted from the three in-scope units: `authentication-and-session`,
`interest-calculation`, `transaction-posting`.

---

## BR-001 — Credential check is plain-text equality against a VSAM record

On sign-on, the user-entered password (`WS-USER-PWD`, upper-cased) is compared
by direct equality to the persisted clear-text password (`SEC-USR-PWD`) read
from the USRSEC VSAM file. There is no hashing, salting, or obfuscation.

- **Units affected:** authentication-and-session
- **Anchors:** `SEC-USR-PWD = WS-USER-PWD` ● [app/cbl/COSGN00C.cbl:223]; password field definition ● [app/cpy/CSUSR01Y.cpy:21]; sample clear-text passwords ● [app/jcl/DUSRSECJ.jcl:35-44]
- **Confidence:** ●

## BR-002 — User ID and password are upper-cased before validation

Both `USERIDI` and `PASSWDI` from the BMS map are transformed with
`FUNCTION UPPER-CASE` before being used for the credential lookup and
comparison.

- **Units affected:** authentication-and-session
- **Anchors:** ● [app/cbl/COSGN00C.cbl:132-136]
- **Confidence:** ●

## BR-003 — Blank User ID or Password is rejected before any file access

If `USERIDI` is spaces or low-values, an error is displayed and the screen is
re-sent. If `PASSWDI` is spaces or low-values, the same. No VSAM read occurs
until both are non-blank.

- **Units affected:** authentication-and-session
- **Anchors:** ● [app/cbl/COSGN00C.cbl:118-129]
- **Confidence:** ●

## BR-004 — User type determines the target menu program

On successful authentication, `SEC-USR-TYPE` is copied to `CDEMO-USER-TYPE`.
If the 88-level `CDEMO-USRTYP-ADMIN` (value `A`) is true, control transfers to
`COADM01C` (admin menu). Otherwise, control transfers to `COMEN01C` (user
menu). The commarea is passed in both cases.

- **Units affected:** authentication-and-session
- **Anchors:** ● [app/cbl/COSGN00C.cbl:227-240]; 88-level definitions ● [app/cpy/COCOM01Y.cpy:27-28]
- **Confidence:** ●

## BR-005 — No account lockout or failed-attempt counter

A wrong password displays an error message and re-sends the screen. There is
no counter, no lockout, and no delay. The user may retry indefinitely.

- **Units affected:** authentication-and-session
- **Anchors:** ● [app/cbl/COSGN00C.cbl:241-245]; absence of lockout logic confirmed by full read of COSGN00C.cbl
- **Confidence:** ●

## BR-006 — Password field is dark (non-display) on the terminal

The BMS map sets the PASSWD field attribute to `DRK` (dark/non-display),
preventing shoulder-surfing of the typed password on the terminal screen. The
password is still transmitted and compared in clear text.

- **Units affected:** authentication-and-session
- **Anchors:** ● [app/bms/COSGN00.bms:175]
- **Confidence:** ●

## BR-007 — Pseudo-conversational sign-on with commarea persistence

After every interaction (initial screen, enter, invalid key), the program
issues `EXEC CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)`,
re-invoking itself when the user presses a key. Only PF3 exits the loop with a
bare `CICS RETURN`.

- **Units affected:** authentication-and-session
- **Anchors:** ● [app/cbl/COSGN00C.cbl:98-102, 171-172]
- **Confidence:** ●

## BR-008 — Monthly interest = (balance × annual rate) / 1200

The interest formula is `WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200`.
The divisor 1200 converts an annual percentage rate (stored as S9(04)V99, e.g.
0150 = 1.50%) to a monthly decimal rate. The result is per
transaction-category balance record.

- **Units affected:** interest-calculation
- **Anchors:** ● [app/cbl/CBACT04C.cbl:464-465]; rate PIC clause ● [app/cpy/CVTRA02Y.cpy:9]; balance PIC clause ● [app/cpy/CVTRA01Y.cpy:9]
- **Confidence:** ●

## BR-009 — Interest is computed per transaction-category balance, accumulated per account, posted at account break

For each `TRAN-CAT-BAL-RECORD`, the monthly interest is computed and added to
`WS-TOTAL-INT` (running total for the current account). When the account ID
changes (account break), or at EOF for the final account, the accumulated
`WS-TOTAL-INT` is added to `ACCT-CURR-BAL` via REWRITE of the account record.

- **Units affected:** interest-calculation
- **Anchors:** compute ● [app/cbl/CBACT04C.cbl:464-467]; break detection ● [app/cbl/CBACT04C.cbl:194-196]; account update ● [app/cbl/CBACT04C.cbl:350-356]; EOF update ● [app/cbl/CBACT04C.cbl:219-221]
- **Confidence:** ●

## BR-010 — Interest rate lookup falls back to DEFAULT group on miss

If the DISCGRP read returns file status `23` (record not found) for a specific
account-group key, the program replaces the group ID with the literal
`'DEFAULT'` and re-reads. If the DEFAULT read also fails (status not `00`), the
program ABENDs.

- **Units affected:** interest-calculation
- **Anchors:** ● [app/cbl/CBACT04C.cbl:436-438, 443-460]
- **Confidence:** ●

## BR-011 — Interest is skipped when the rate is zero

If `DIS-INT-RATE` is zero after the lookup (including the DEFAULT fallback),
the computation and transaction-record write are skipped entirely. This
applies to the `ZEROAPR` group and any zero-rate DEFAULT entries.

- **Units affected:** interest-calculation
- **Anchors:** ● [app/cbl/CBACT04C.cbl:214-217]
- **Confidence:** ●

## BR-012 — Interest batch generates a transaction record for each interest charge

For each non-zero interest computation, a `TRAN-RECORD` is written to the
output transaction file with: `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`,
`TRAN-SOURCE = 'System'`, `TRAN-DESC = 'Int. for a/c ' || ACCT-ID`,
`TRAN-AMT = WS-MONTHLY-INT`, `TRAN-CARD-NUM = XREF-CARD-NUM`, and both
timestamps set to the current DB2-format timestamp.

- **Units affected:** interest-calculation
- **Anchors:** ● [app/cbl/CBACT04C.cbl:473-500]
- **Confidence:** ●

## BR-013 — Interest transaction IDs are PARM-DATE + 6-digit suffix

The `TRAN-ID` for interest transactions is built by STRINGing `PARM-DATE`
(10 chars from JCL PARM) and `WS-TRANID-SUFFIX` (PIC 9(6), incremented per
record). The resulting ID is 16 characters.

- **Units affected:** interest-calculation
- **Anchors:** ● [app/cbl/CBACT04C.cbl:474-480]; PARM source ● [app/jcl/INTCALC.jcl:22]
- **Confidence:** ●

## BR-014 — Account cycle credit and debit are zeroed at interest posting

When accumulated interest is posted to `ACCT-CURR-BAL` at account break, both
`ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` are set to zero in the same
REWRITE. This resets the cycle totals after the interest run.

- **Units affected:** interest-calculation
- **Anchors:** ● [app/cbl/CBACT04C.cbl:352-356]
- **Confidence:** ●

## BR-015 — Fee computation is not implemented (stub)

The `1400-COMPUTE-FEES` paragraph contains only a comment `* To be
implemented` and an `EXIT`. It is called for every interest-bearing record but
performs no operation. No fees are charged in this version.

- **Units affected:** interest-calculation
- **Anchors:** ● [app/cbl/CBACT04C.cbl:518-520]
- **Confidence:** ●

## BR-016 — Transaction posting validates card number against XREF

The daily transaction's `DALYTRAN-CARD-NUM` is used as the key to read the
`XREF-FILE`. If the record is not found (INVALID KEY), the transaction is
rejected with reason code `100` ("INVALID CARD NUMBER FOUND").

- **Units affected:** transaction-posting
- **Anchors:** ● [app/cbl/CBTRN02C.cbl:382-391]
- **Confidence:** ●

## BR-017 — Transaction posting validates account existence

The `XREF-ACCT-ID` from the XREF lookup is used to read the account master. If
the account record is not found (INVALID KEY), the transaction is rejected
with reason code `101` ("ACCOUNT RECORD NOT FOUND").

- **Units affected:** transaction-posting
- **Anchors:** ● [app/cbl/CBTRN02C.cbl:394-399]
- **Confidence:** ●

## BR-018 — Credit limit check uses projected current-cycle net balance

The credit limit check computes
`WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`.
If `ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`, the transaction passes. Otherwise it is
rejected with reason code `102` ("OVERLIMIT TRANSACTION"). The check does NOT
compare `ACCT-CURR-BAL` against the credit limit — only the projected
current-cycle net.

- **Units affected:** transaction-posting
- **Anchors:** ● [app/cbl/CBTRN02C.cbl:403-412]
- **Confidence:** ●

## BR-019 — Expiration date check compares first 10 chars of transaction timestamp

The account expiration check compares `ACCT-EXPIRAION-DATE` (10 bytes) against
`DALYTRAN-ORIG-TS(1:10)` (first 10 bytes of the 26-byte timestamp). If the
expiration date is less than the transaction date, the transaction is rejected
with reason code `103` ("TRANSACTION RECEIVED AFTER ACCT EXPIRATION"). The
comparison is character-based, requiring a sortable date format (YYYY-MM-DD).

- **Units affected:** transaction-posting
- **Anchors:** ● [app/cbl/CBTRN02C.cbl:414-420]
- **Confidence:** ●

## BR-020 — Validated transactions are posted to three targets

A transaction that passes all validation checks is posted to:
1. **TRAN-CAT-BAL-RECORD** — the category balance is created (if new) or
   updated (if existing) by `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`.
2. **ACCOUNT-RECORD** — `ACCT-CURR-BAL` is updated with `ADD DALYTRAN-AMT`;
   if `DALYTRAN-AMT >= 0`, it is also added to `ACCT-CURR-CYC-CREDIT`,
   otherwise to `ACCT-CURR-CYC-DEBIT`.
3. **TRAN-RECORD** — a posted transaction record is written to the transaction
   master with a generated `TRAN-PROC-TS`.

- **Units affected:** transaction-posting
- **Anchors:** TCATBAL create/update ● [app/cbl/CBTRN02C.cbl:503-542]; account update ● [app/cbl/CBTRN02C.cbl:547-554]; transaction write ● [app/cbl/CBTRN02C.cbl:562-564]
- **Confidence:** ●

## BR-021 — Rejected transactions are written to the daily rejects file

A transaction that fails validation is written to `DALYREJS-FILE` as a
430-byte record: 350 bytes of original `DALYTRAN-RECORD` data + 80 bytes of
validation trailer (4-digit reason code + 76-char description).

- **Units affected:** transaction-posting
- **Anchors:** ● [app/cbl/CBTRN02C.cbl:446-465]
- **Confidence:** ●

## BR-022 — Non-zero reject count sets RETURN-CODE = 4

After processing all daily transactions, if `WS-REJECT-COUNT > 0`, the program
sets `RETURN-CODE = 4` before GOBACK. This signals a warning condition to the
job scheduler.

- **Units affected:** transaction-posting
- **Anchors:** ● [app/cbl/CBTRN02C.cbl:229-231]
- **Confidence:** ●

## BR-023 — TCATBAL record is created if it does not exist during posting

When posting a transaction, if the TCATBAL read returns INVALID KEY (record
not found for the composite key), a new `TRAN-CAT-BAL-RECORD` is created:
INITIALIZE, set key fields, `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, then WRITE.
File status `23` is treated as success, allowing the create path.

- **Units affected:** transaction-posting
- **Anchors:** ● [app/cbl/CBTRN02C.cbl:474-479, 481, 503-510]
- **Confidence:** ●

## BR-024 — Posting has no rollback on account REWRITE failure

If the account REWRITE fails (INVALID KEY, reason code `109`), the TCATBAL
record has already been updated (step 2700 runs before 2800) and the
transaction record write (2900) still executes. There is no rollback or
compensating action — this is a partial post.

- **Units affected:** transaction-posting
- **Anchors:** posting order ● [app/cbl/CBTRN02C.cbl:440-442]; REWRITE failure ● [app/cbl/CBTRN02C.cbl:554-559]
- **Confidence:** ●

## BR-025 — Processing timestamp is generated at posting time

The `TRAN-PROC-TS` field is set to a DB2-format timestamp generated from
`FUNCTION CURRENT-DATE` via `Z-GET-DB2-FORMAT-TIMESTAMP`. This timestamp is
set only during posting, not during interest calculation (where both
`TRAN-ORIG-TS` and `TRAN-PROC-TS` are set to the same current timestamp).

- **Units affected:** transaction-posting, interest-calculation
- **Anchors:** posting ● [app/cbl/CBTRN02C.cbl:437-438]; interest ● [app/cbl/CBACT04C.cbl:496-498]
- **Confidence:** ●

## BR-026 — File open/read/write/close failures ABEND the program

All batch programs (CBACT04C, CBTRN02C, CBTRN01C) follow the same pattern: on
any file I/O error (status not `00`, not `10` for EOF, not `23` for not-found),
the program calls `9999-ABEND-PROGRAM` which invokes `CEE3ABD` with code 999.
There is no retry or graceful degradation.

- **Units affected:** interest-calculation, transaction-posting
- **Anchors:** CBACT04C abend ● [app/cbl/CBACT04C.cbl:628-632]; CBTRN02C abend ● [app/cbl/CBTRN02C.cbl:707-711]; CBTRN01C abend ● [app/cbl/CBTRN01C.cbl:469-473]
- **Confidence:** ●

## BR-027 — CBTRN01C is a read-only validation/display program

CBTRN01C reads the daily transaction file, looks up XREF and account records,
and displays results. It performs no posting, no writing, and no account
balance updates. It opens CUSTOMER-FILE, CARD-FILE, and TRANSACT-FILE but
never reads or writes them.

- **Units affected:** transaction-posting
- **Anchors:** ● [app/cbl/CBTRN01C.cbl:155-197]
- **Confidence:** ●

## BR-028 — Interest calculation batch is triggered by JCL with a date parameter

The interest batch is invoked via `INTCALC.jcl` which executes `CBACT04C` with
`PARM='2022071800'`. The PARM provides the date prefix (10 chars) used to
generate interest transaction IDs.

- **Units affected:** interest-calculation
- **Anchors:** ● [app/jcl/INTCALC.jcl:22]; PARM usage ● [app/cbl/CBACT04C.cbl:476-480]
- **Confidence:** ●

## BR-029 — Transaction posting batch is triggered by JCL POSTTRAN

The posting batch is invoked via `POSTTRAN.jcl` which executes `CBTRN02C` with
six file allocations (DALYTRAN, TRANFILE, XREFFILE, DALYREJS, ACCTFILE,
TCATBALF).

- **Units affected:** transaction-posting
- **Anchors:** ● [app/jcl/POSTTRAN.jcl:23-42]
- **Confidence:** ●

## BR-031 — Interest batch account REWRITE failure ABENDs (no reason code, no partial post)

In the interest batch, `1050-UPDATE-ACCOUNT` ABENDs on REWRITE failure
(`ACCTFILE-STATUS ≠ '00'`) by calling `9999-ABEND-PROGRAM`. Unlike the posting
batch's reason-109 partial-post (BR-024), the interest batch does not set a
reason code, does not write a reject record, and does not continue processing.
The ABEND is immediate and unconditional.

- **Units affected:** interest-calculation
- **Anchors:** REWRITE + ABEND ● [app/cbl/CBACT04C.cbl:356-368]
- **Confidence:** ●

## BR-032 — Interest batch skips account update for the first account (WS-FIRST-TIME edge case)

The interest batch guards `1050-UPDATE-ACCOUNT` with `IF WS-FIRST-TIME NOT =
'Y'` on the first account break. `WS-FIRST-TIME` is initialized to `'Y'` and
set to `'N'` only when the first account break is detected. This means the
first account's interest is accumulated but not posted until the *second*
account break triggers the update for the first account. If TCATBALF is empty
(zero records), the loop body never executes; at EOF the ELSE branch
unconditionally calls `1050-UPDATE-ACCOUNT` ● [app/cbl/CBACT04C.cbl:219-220].
Because no account record was ever read (`1100-GET-ACCT-DATA` at
[app/cbl/CBACT04C.cbl:203] only runs inside the non-EOF branch), the `REWRITE
FD-ACCTFILE-REC` at [app/cbl/CBACT04C.cbl:356] has no current record position
and fails, causing an ABEND via `9999-ABEND-PROGRAM`
● [app/cbl/CBACT04C.cbl:360-368]. The account file is opened I-O
● [app/cbl/CBACT04C.cbl:185], but no READ precedes the REWRITE in the empty-file
case.

- **Units affected:** interest-calculation
- **Anchors:** first-time guard ● [app/cbl/CBACT04C.cbl:195-198]; EOF unconditional update ● [app/cbl/CBACT04C.cbl:219-220]; REWRITE with no prior READ ● [app/cbl/CBACT04C.cbl:356]; ABEND on REWRITE failure ● [app/cbl/CBACT04C.cbl:360-368]
- **Confidence:** ●

## BR-033 — Transaction posting batch counts and displays processed/rejected totals

CBTRN02C increments `WS-TRANSACTION-COUNT` per record read and, after
processing all records, displays both `WS-TRANSACTION-COUNT` and
`WS-REJECT-COUNT`. The transaction count is a testable output of the batch run,
providing a processing summary alongside the reject-based return code (BR-022).

- **Units affected:** transaction-posting
- **Anchors:** increment ● [app/cbl/CBTRN02C.cbl:206]; display ● [app/cbl/CBTRN02C.cbl:227-228]
- **Confidence:** ●

## BR-034 — Interest batch XREF lookup by alternate key ABENDs on miss

`1110-GET-XREF-DATA` reads the XREF file by account-ID alternate key
(`FD-XREF-ACCT-ID`). If the record is not found (INVALID KEY), the program
sets `APPL-RESULT = 12` and calls `9999-ABEND-PROGRAM`. There is no fallback,
no DEFAULT retry (unlike the interest-rate lookup in BR-010), and no
continuation past a missing XREF record.

- **Units affected:** interest-calculation
- **Anchors:** XREF read + ABEND ● [app/cbl/CBACT04C.cbl:394-412]
- **Confidence:** ●

## BR-035 — TCATBAL WRITE failure on create path ABENDs (account record left un-updated)

`2700-A-CREATE-TCATBAL-REC` checks `TCATBALF-STATUS` after WRITE and ABENDs on
failure (`TCATBALF-STATUS ≠ '00'`). Because `2700-A` runs before
`2800-UPDATE-ACCOUNT-REC`, a failed TCATBAL create leaves the account record
un-updated — the transaction amount is never added to `ACCT-CURR-BAL`. The
ABEND prevents the partial post from progressing to the account update.

- **Units affected:** transaction-posting
- **Anchors:** WRITE + ABEND ● [app/cbl/CBTRN02C.cbl:510-524]; posting order ● [app/cbl/CBTRN02C.cbl:440-442]
- **Confidence:** ●

## BR-036 — Reason code 109 is a post-validation posting failure (not a validation failure)

Reason code 109 is set inside `2800-UPDATE-ACCOUNT-REC` on account REWRITE
INVALID KEY. This is a *post-validation* failure: the transaction has already
passed all validation checks (card, account, credit limit, expiration) in
`1500-VALIDATE-TRAN` and was deemed valid. The failure occurs during the
posting phase, not the validation phase. Unlike validation failures (100–103)
which are written to the rejects file, reason 109 leaves a partial post
(BR-024) because the TCATBAL record has already been updated.

- **Units affected:** transaction-posting
- **Anchors:** reason 109 set ● [app/cbl/CBTRN02C.cbl:554-559]; validation pass condition ● [app/cbl/CBTRN02C.cbl:211]; posting order ● [app/cbl/CBTRN02C.cbl:440-442]
- **Confidence:** ●
