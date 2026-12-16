# Business Rules — cross-cutting (Lens 2)

Extracted from the excavated analyses of the three in-scope units:
`interest-calculation`, `transaction-posting`, `authentication-and-session`.
Every rule is behavioral and testable. Every anchor is `file:line` into the
source. Confidence glyphs: `●` confirmed, `◐` inferred, `○` gap.

---

## Interest calculation rules (unit: interest-calculation)

### BR-001 — Monthly interest formula ●

**Statement:** Monthly interest for a per-category balance is computed as
`(TRAN-CAT-BAL * DIS-INT-RATE) / 1200`, where `TRAN-CAT-BAL` is the
per-category account balance and `DIS-INT-RATE` is the disclosure-group
annual percentage rate. The divisor 1200 converts APR to a monthly rate
(rate% / 12 = rate / 1200).

**Anchors:** [app/cbl/CBACT04C.cbl:464-465]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-002 — Interest rate lookup by composite key ●

**Statement:** The interest rate is looked up from the DISCGRP VSAM file
using the composite key (`ACCT-GROUP-ID`, `TRANCAT-TYPE-CD`, `TRANCAT-CD`)
built from the account master's group id and the TCATBAL record's type and
category codes. The lookup is a random READ.

**Anchors:** [app/cbl/CBACT04C.cbl:210-213, 415-420]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-003 — DEFAULT group fallback on rate lookup miss ●

**Statement:** When the disclosure-group rate lookup returns file status
`'23'` (key not found), the program retries the lookup using group id
`'DEFAULT'` in place of `ACCT-GROUP-ID`, keeping the same type and category
codes. If the DEFAULT lookup also fails, the program abends.

**Anchors:** [app/cbl/CBACT04C.cbl:436-439, 443-460]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-004 — Zero interest rate skips accrual ●

**Statement:** When `DIS-INT-RATE = 0`, no interest is computed, no
settlement transaction is written, and no amount is accumulated for that
category. The program skips both the `1300-COMPUTE-INTEREST` and
`1400-COMPUTE-FEES` paragraphs.

**Anchors:** [app/cbl/CBACT04C.cbl:214-217]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-005 — Interest is accumulated per account and posted on account boundary ●

**Statement:** Per-category monthly interest (`WS-MONTHLY-INT`) is added to
a running total (`WS-TOTAL-INT`) for the current account. When the
account id changes in the TCATBAL stream, the accumulated total is posted
to the previous account's `ACCT-CURR-BAL` via REWRITE.

**Anchors:** [app/cbl/CBACT04C.cbl:194-196, 467, 350-356]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-006 — Account cycle credit and debit are zeroed on interest posting ●

**Statement:** When interest is posted to an account (`1050-UPDATE-ACCOUNT`),
`ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` are unconditionally set to
zero, destroying any existing cycle totals. `ACCT-CURR-BAL` is increased by
the accumulated interest total.

**Anchors:** [app/cbl/CBACT04C.cbl:352-356]

**Units affected:** interest-calculation, transaction-posting

**Confidence:** ●

---

### BR-007 — Settlement transaction format ●

**Statement:** Each interest accrual produces one settlement transaction
record with: `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`,
`TRAN-SOURCE = 'System'`, `TRAN-DESC = 'Int. for a/c ' || ACCT-ID`,
`TRAN-AMT = WS-MONTHLY-INT`, `TRAN-MERCHANT-ID = 0`, merchant
name/city/zip = SPACES, `TRAN-CARD-NUM = XREF-CARD-NUM` (looked up via xref
alternate key), `TRAN-ORIG-TS` and `TRAN-PROC-TS` = current timestamp.

**Anchors:** [app/cbl/CBACT04C.cbl:474-498]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-008 — Transaction ID is built from PARM-DATE plus a suffix ●

**Statement:** The settlement transaction id is constructed by concatenating
`PARM-DATE` (a 10-character `YYYYMMDD00` string from the JCL PARM) with
`WS-TRANID-SUFFIX` (a 6-digit counter incremented per transaction).

**Anchors:** [app/cbl/CBACT04C.cbl:474-480, app/jcl/INTCALC.jcl:22]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-009 — Fee computation is not implemented (no-op stub) ●

**Statement:** The `1400-COMPUTE-FEES` paragraph is a stub containing only
`* To be implemented` and `EXIT`. No fee is ever computed or charged
despite the JCL comment saying "compute interest and fees".

**Anchors:** [app/cbl/CBACT04C.cbl:518-520, app/jcl/INTCALC.jcl:20]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-010 — Last account's interest is lost (no final flush at EOF) ●

**Statement:** The `PERFORM UNTIL END-OF-FILE = 'Y'` loop is test-before.
When EOF is detected, the loop exits without entering the body, so the
`PERFORM 1050-UPDATE-ACCOUNT` in the `ELSE` branch (lines 219-220) is dead
code. After the loop, only CLOSE statements execute. The last account in
the TCATBAL file never receives its accumulated `WS-TOTAL-INT` — the
interest is silently lost.

**Anchors:** [app/cbl/CBACT04C.cbl:188, 219-220, 222-228, 194-196]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-011 — Non-zero file status (not EOF, not key-not-found) abends ●

**Statement:** Any file status other than `'00'` (success), `'10'` (EOF on
sequential TCATBAL read), or `'23'` (key not found on DISCGRP, triggering
DEFAULT fallback) causes the program to display the IO status and abend
via `CALL CEE3ABD` with `ABCODE=999`.

**Anchors:** [app/cbl/CBACT04C.cbl:234-249, 628-632]

**Units affected:** interest-calculation, transaction-posting

**Confidence:** ●

---

## Transaction posting rules (unit: transaction-posting)

### BR-012 — Card number must exist in cross-reference ●

**Statement:** Each daily transaction's `DALYTRAN-CARD-NUM` is looked up in
the `XREF-FILE` by primary key. If the card number is not found (INVALID
KEY), the transaction is rejected with reason code 100
(`'INVALID CARD NUMBER FOUND'`) and written to the rejects file.

**Anchors:** [app/cbl/CBTRN02C.cbl:380-392]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-013 — Account record must exist for the card's account ●

**Statement:** If the card cross-reference is found, `XREF-ACCT-ID` is used
to read the account master. If the account record is not found (INVALID
KEY), the transaction is rejected with reason code 101
(`'ACCOUNT RECORD NOT FOUND'`).

**Anchors:** [app/cbl/CBTRN02C.cbl:393-399]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-014 — Overlimit check: projected balance must not exceed credit limit ●

**Statement:** After the account is found, a projected balance is computed
as `ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`. If
`ACCT-CREDIT-LIMIT < WS-TEMP-BAL`, the transaction is rejected with reason
code 102 (`'OVERLIMIT TRANSACTION'`).

**Anchors:** [app/cbl/CBTRN02C.cbl:403-413]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-015 — Expiration check: transaction date must not exceed account expiration ●

**Statement:** The first 10 characters of `DALYTRAN-ORIG-TS` (the
`YYYY-MM-DD` date portion) are compared as a string against
`ACCT-EXPIRAION-DATE` (note: typo `EXPIRAION` preserved verbatim). If
`ACCT-EXPIRAION-DATE < DALYTRAN-ORIG-TS(1:10)`, the transaction is rejected
with reason code 103 (`'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'`).

**Anchors:** [app/cbl/CBTRN02C.cbl:414-420, app/cpy/CVACT01Y.cpy:11]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-016 — Validation failures overwrite: last failure reason survives ●

**Statement:** The overlimit check (102) and expiration check (103) are
sequential, not nested. If both fail, the expiration check overwrites
reason 102 with 103 — only the last failure reason survives in
`WS-VALIDATION-FAIL-REASON`.

**Anchors:** [app/cbl/CBTRN02C.cbl:407-420]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-017 — Valid transaction posts to per-category balance ledger ●

**Statement:** For a valid transaction, the `TRAN-CAT-BAL-RECORD` is read
by composite key (`XREF-ACCT-ID`, `DALYTRAN-TYPE-CD`, `DALYTRAN-CAT-CD`).
If the record does not exist (INVALID KEY / status `'23'`), a new record
is created with `TRAN-CAT-BAL = DALYTRAN-AMT` via WRITE. If it exists,
`DALYTRAN-AMT` is added to `TRAN-CAT-BAL` via REWRITE.

**Anchors:** [app/cbl/CBTRN02C.cbl:467-528]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-018 — Valid transaction updates account balance and cycle totals ●

**Statement:** For a valid transaction, `DALYTRAN-AMT` is added to
`ACCT-CURR-BAL`. If `DALYTRAN-AMT >= 0`, it is also added to
`ACCT-CURR-CYC-CREDIT`. If `DALYTRAN-AMT < 0`, it is added to
`ACCT-CURR-CYC-DEBIT`. The account record is then REWRITTEN.

**Anchors:** [app/cbl/CBTRN02C.cbl:547-554]

**Units affected:** transaction-posting, interest-calculation

**Confidence:** ●

---

### BR-019 — Valid transaction is written to the transaction master ●

**Statement:** For a valid transaction, the `DALYTRAN-RECORD` fields are
mapped field-by-field into `TRAN-RECORD`, `TRAN-PROC-TS` is set to the
current DB2-format timestamp, and the record is written to
`TRANSACT-FILE` (the transaction master KSDS).

**Anchors:** [app/cbl/CBTRN02C.cbl:425-438, 562-564]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-020 — Rejected transactions are written to the rejects file with a reason trailer ●

**Statement:** Invalid transactions are written to `DALYREJS-FILE` as a
430-byte record: the original 350-byte `DALYTRAN-RECORD` followed by an
80-byte validation trailer containing the 4-digit reason code and a
76-character reason description.

**Anchors:** [app/cbl/CBTRN02C.cbl:446-465, 180-182]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-021 — Job return code is 4 if any rejects occurred ●

**Statement:** After processing all records, if `WS-REJECT-COUNT > 0`,
`RETURN-CODE` is set to 4 (non-zero). Otherwise `RETURN-CODE` remains 0.

**Anchors:** [app/cbl/CBTRN02C.cbl:227-231]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-022 — REWRITE failure during posting sets reason 109 but does not reject ●

**Statement:** If the account REWRITE in `2800-UPDATE-ACCOUNT-REC` hits
INVALID KEY, `WS-VALIDATION-FAIL-REASON` is set to 109, but the reject
path (`2500-WRITE-REJECT-REC`) is not invoked. The transaction may be
partially posted (TCATBAL already updated) but no reject record is
written for reason 109.

**Anchors:** [app/cbl/CBTRN02C.cbl:554-559]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-023 — CBTRN01C is a read-only validation pass (no writes) ●

**Statement:** `CBTRN01C` opens all six files INPUT, reads the daily
transaction feed, looks up xref and account, and DISPLAYs results. It
performs no WRITE or REWRITE to any file.

**Anchors:** [app/cbl/CBTRN01C.cbl:155-193]

**Units affected:** transaction-posting

**Confidence:** ●

---

## Authentication and session rules (unit: authentication-and-session)

### BR-024 — User-id and password are upper-cased before credential check ●

**Statement:** Both the user-id and password input from the sign-on screen
are transformed via `FUNCTION UPPER-CASE` before being compared to stored
credentials. Passwords are effectively case-insensitive.

**Anchors:** [app/cbl/COSGN00C.cbl:132-136]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-025 — Credential validation: user-id looked up in USRSEC, password compared in clear text ●

**Statement:** The upper-cased 8-byte user-id is used as the full key to
read the `USRSEC` VSAM KSDS. If the record is found (CICS RESP=0), the
stored `SEC-USR-PWD` is compared to the input password using a plain
COBOL `=` on `X(08)` fields. No hashing, salting, or encryption is applied.

**Anchors:** [app/cbl/COSGN00C.cbl:211-223, app/cpy/CSUSR01Y.cpy:21]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-026 — Empty user-id or password is rejected before file lookup ●

**Statement:** If `USERIDI` is spaces or low-values, the program sets an
error message `'Please enter User ID ...'` and re-displays the screen
without attempting a file read. If `PASSWDI` is spaces or low-values (and
user-id is present), the message is `'Please enter Password ...'`.

**Anchors:** [app/cbl/COSGN00C.cbl:118-127]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-027 — User not found (RESP=13) re-displays screen with error ●

**Statement:** If the CICS READ of USRSEC returns RESP=13 (record not
found), the program sets the message `'User not found. Try again ...'`,
positions the cursor on the USERID field, and re-displays the sign-on
screen. No abend occurs.

**Anchors:** [app/cbl/COSGN00C.cbl:247-251]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-028 — No account lockout or retry limit ●

**Statement:** Failed authentication (wrong password, unknown user-id,
or other CICS error) re-displays the sign-on screen with an error message.
There is no counter, no lockout, and no retry limit. Unlimited
authentication attempts are permitted.

**Anchors:** [app/cbl/COSGN00C.cbl:241-257]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-029 — On successful authentication, commarea is populated with identity and role ●

**Statement:** When the password matches, the `CARDDEMO-COMMAREA` is
populated with: `CDEMO-FROM-TRANID = 'CC00'`,
`CDEMO-FROM-PROGRAM = 'COSGN00C'`, `CDEMO-USER-ID = WS-USER-ID` (upper-cased
input), `CDEMO-USER-TYPE = SEC-USR-TYPE` (from the VSAM record),
`CDEMO-PGM-CONTEXT = 0` (enter).

**Anchors:** [app/cbl/COSGN00C.cbl:224-228]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-030 — Role-based routing: admin XCTLs to COADM01C, all others to COMEN01C ●

**Statement:** After populating the commarea, the program checks
`CDEMO-USRTYP-ADMIN` (88-level: `CDEMO-USER-TYPE = 'A'`). If true, it
XCTLs to `COADM01C` (admin menu). If false (any other value, not just
`'U'`), it XCTLs to `COMEN01C` (user menu). There is no validation that
`SEC-USR-TYPE` is one of the defined values.

**Anchors:** [app/cbl/COSGN00C.cbl:230-239, app/cpy/COCOM01Y.cpy:27-28]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-031 — Pseudo-conversational return preserves commarea across screen cycles ●

**Statement:** After sending the sign-on screen (or re-displaying on
error), the program issues `EXEC CICS RETURN TRANSID('CC00')
COMMAREA(CARDDEMO-COMMAREA)` which saves the commarea in CICS temporary
storage and re-invokes transaction `CC00` when the user presses an AID
key. On the XCTL path (successful auth), the `RETURN` at line 98 is never
reached.

**Anchors:** [app/cbl/COSGN00C.cbl:98-102]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-032 — PF3 exits the conversation with a thank-you message ●

**Statement:** When the user presses PF3, the program sends
`CCDA-MSG-THANK-YOU` as plain text via `CICS SEND TEXT` and then issues
`CICS RETURN` with no TRANSID, terminating the conversation. No commarea
is returned.

**Anchors:** [app/cbl/COSGN00C.cbl:88-90, 162-172]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-033 — Invalid AID key re-displays screen with error message ●

**Statement:** Any AID key other than ENTER or PF3 sets the error flag,
displays `CCDA-MSG-INVALID-KEY`, re-displays the sign-on screen, and
returns pseudo-conversationally.

**Anchors:** [app/cbl/COSGN00C.cbl:91-94]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-034 — CDEMO-USER-ID is set before credential validation ●

**Statement:** The commarea field `CDEMO-USER-ID` is populated at line 134
(unconditionally, before the credential check). If authentication fails,
the commarea carries the unauthenticated user-id back through the
pseudo-conversational RETURN, but no downstream program receives it
because no XCTL occurs on the failure path.

**Anchors:** [app/cbl/COSGN00C.cbl:134, 224-240, 98-102]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-035 — Seed users: 5 admins share PASSWORDA, 5 users share PASSWORDU ●

**Statement:** The USRSEC seed data contains 10 user records: `ADMIN001`
through `ADMIN005` (type `'A'`, password `'PASSWORDA'`) and `USER0001`
through `USER0005` (type `'U'`, password `'PASSWORDU'`). All passwords are
stored in clear text.

**Anchors:** [app/jcl/DUSRSECJ.jcl:35-44]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-036 — CICS RECEIVE response codes are not checked ●

**Statement:** The `CICS RECEIVE MAP` at line 110-115 captures
`WS-RESP-CD` and `WS-REAS-CD` but never evaluates them. If the RECEIVE
fails (e.g., map failure), the program proceeds to validate potentially
stale or garbage input from the `COSGN0AI` area.

**Anchors:** [app/cbl/COSGN00C.cbl:110-130]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-037 — Account master read by account-id key to obtain group-id ●

**Statement:** The `1100-GET-ACCT-DATA` paragraph reads the account master
file using `FD-ACCT-ID` as the primary key to obtain `ACCT-GROUP-ID`, which
is then used to build the composite key for the DISCGRP rate lookup. If the
read fails (file status not `'00'`), the program displays the IO status and
abends.

**Anchors:** [app/cbl/CBACT04C.cbl:194-206, 373-391]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-038 — Card xref read by account-id alternate key to obtain card number ●

**Statement:** The `1110-GET-XREF-DATA` paragraph reads the xref file using
the alternate key `FD-XREF-ACCT-ID` (the account id from the account master)
to obtain `XREF-CARD-NUM`, which is placed into the settlement transaction's
`TRAN-CARD-NUM` field. The JCL defines the xref as an alternate index path
over the account-id.

**Anchors:** [app/cbl/CBACT04C.cbl:194-206, 394-412, app/jcl/INTCALC.jcl:31-32]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-039 — COMBTRAN sort-merge job combines backup and system feeds by TRAN-ID ●

**Statement:** The COMBTRAN batch job merges two transaction feeds — the
backup transaction file and the system transaction file — via an ICETOOL
SORT on `TRAN-ID` (16-byte CH key, ascending) into a combined GDG generation.
The merged output is then REPRO'd into the transaction master KSDS. This
produces a single sorted transaction stream for downstream processing.

**Anchors:** [app/jcl/COMBTRAN.jcl:22-49]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-040 — Transaction master is a VSAM KSDS with 16-byte primary key and a NONUNIQUEKEY alternate index ●

**Statement:** The transaction master (`TRANFILE`) is defined as a VSAM
KSDS with `RECORDSIZE(350 350)` and primary key `KEYS(16 0)` on `TRAN-ID`.
An alternate index is defined with `NONUNIQUEKEY UPGRADE` on `TRAN-PROC-TS`
at `KEYS(26 304)`, allowing duplicate processing timestamps for path
queries.

**Anchors:** [app/jcl/TRANFILE.jcl:49-101]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-041 — File open failure in CBACT04C causes program abend after displaying status ●

**Statement:** Each file open in `CBACT04C` checks the returned file status
for `'00'` (success). If any open returns a non-zero status, the program
calls `9910-DISPLAY-IO-STATUS` to display the file name and status code, then
calls `9999-ABEND-PROGRAM` which issues `CALL CEE3ABD` with `ABCODE=999`. No
file is processed if its open fails.

**Anchors:** [app/cbl/CBACT04C.cbl:182-186, 234-323]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-042 — DISCGRP open failure displays a wrong file name in the error message ●

**Statement:** When the `0200-DISCGRP-OPEN` paragraph detects a non-zero
file status on opening the DISCGRP file, it displays the message
`'ERROR OPENING DALY REJECTS FILE'` — a file name that does not correspond
to DISCGRP (the disclosure-group file). The misleading text is a copy-paste
error from the daily rejects open block. The program still abends
correctly, but the operator sees an incorrect file identification.

**Anchors:** [app/cbl/CBACT04C.cbl:281]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-043 — First invocation of COSGN00C (EIBCALEN=0) initializes and sends a blank sign-on screen ●

**Statement:** When `EIBCALEN = 0` (first entry, no commarea from a previous
pseudo-conversational RETURN), the program clears the output
`COSGN0AO` with `LOW-VALUES`, positions the cursor on the `USERIDL` field,
and sends the initial sign-on screen via `CICS SEND MAP`. No credential
validation occurs on this path.

**Anchors:** [app/cbl/COSGN00C.cbl:80-83]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-044 — Commarea TO-TRANID and TO-PROGRAM fields are left uninitialized by COSGN00C ●

**Statement:** On the successful-authentication XCTL path, the commarea
fields `CDEMO-TO-TRANID` and `CDEMO-TO-PROGRAM` (defined in `COCOM01Y.cpy`)
are never assigned a value by `COSGN00C`. Downstream programs
(`COADM01C` or `COMEN01C`) receive a commarea in which these fields contain
whatever residual bytes were present — they are not initialized to spaces,
zeros, or low-values before the XCTL.

**Anchors:** [app/cbl/COSGN00C.cbl:230-239, app/cpy/COCOM01Y.cpy:23-24]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-045 — CBTRN02C displays final transaction and reject counts to SYSOUT at job completion ●

**Statement:** After the main processing loop ends and `RETURN-CODE` is set,
`CBTRN02C` issues DISPLAY statements writing `WS-TRANSACTION-COUNT` and
`WS-REJECT-COUNT` to SYSOUT. These counts are informational output for the
operator and are not used for any control-flow decision.

**Anchors:** [app/cbl/CBTRN02C.cbl:206-209, 227-231]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-046 — CBACT04C dumps full balance record to SYSOUT on every loop iteration ●

**Statement:** On each iteration of the TCATBAL processing loop,
`CBACT04C` executes `DISPLAY TRAN-CAT-BAL-RECORD`, writing the entire
category balance record — including the account id and per-category
balance — to the job log (SYSOUT). This occurs for every record read,
producing one display line per TCATBAL record in production.

**Anchors:** [app/cbl/CBACT04C.cbl:193]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-047 — WS-RECORD-COUNT is a dead variable (incremented but never consumed) ●

**Statement:** `WS-RECORD-COUNT` is initialized to 0 at declaration and
incremented by 1 on every TCATBAL record read, but its value is never
read, displayed, tested, or passed to any downstream routine. The
counter has no effect on program behavior — it is dead code.

**Anchors:** [app/cbl/CBACT04C.cbl:172, 192]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-048 — Settlement transaction timestamps use DB2 format YYYY-MM-DD-HH.MM.SS.uuuuuu ●

**Statement:** The `Z-GET-DB2-FORMAT-TIMESTAMP` paragraph assembles a
26-character DB2-format timestamp from `FUNCTION CURRENT-DATE`: the
layout is `YYYY-MM-DD-HH.MM.SS.uuuuuu` where the final four digits
(`DB2-REST`) are hardcoded to `'0000'`. This timestamp is used for both
`TRAN-ORIG-TS` and `TRAN-PROC-TS` in settlement transactions.

**Anchors:** [app/cbl/CBACT04C.cbl:141-165, 613-626]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-049 — TCATBAL file is read sequentially with file status '10' as EOF ●

**Statement:** The category balance file (`TCATBAL-FILE`) is read
sequentially via `READ ... INTO` in `1000-TCATBALF-GET-NEXT`. File
status `'00'` is treated as success, `'10'` is treated as EOF (sets
`END-OF-FILE = 'Y'`), and any other status is treated as an error that
triggers an abend.

**Anchors:** [app/cbl/CBACT04C.cbl:325-348]

**Units affected:** interest-calculation

**Confidence:** ●

---

### BR-050 — CBTRN01C opens CUSTOMER-FILE and CARD-FILE but never reads them ●

**Statement:** `CBTRN01C` opens `CUSTOMER-FILE` (`0100-CUSTFILE-OPEN`)
and `CARD-FILE` (`0300-CARDFILE-OPEN`) as INPUT, but neither file is
ever read. No `READ` statement references either file in the program.
The opens are dead operations that allocate resources without purpose.

**Anchors:** [app/cbl/CBTRN01C.cbl:273, 309]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-051 — CBTRN01C opens TRANSACT-FILE but never reads or writes it ●

**Statement:** `CBTRN01C` opens the transaction master file
(`TRANSACT-FILE`) as INPUT in `0500-TRANFILE-OPEN`, but the file is
never read or written anywhere in the program. The open allocates the
file without any subsequent access.

**Anchors:** [app/cbl/CBTRN01C.cbl:345]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-052 — CBTRN01C close error message identifies the wrong file ●

**Statement:** The `9000-DALYTRAN-CLOSE` paragraph closes the
`DALYTRAN-FILE` and checks `DALYTRAN-STATUS`, but on close failure it
displays `'ERROR CLOSING CUSTOMER FILE'` and moves `CUSTFILE-STATUS`
to `IO-STATUS` — both the message text and the status variable refer
to the wrong file. This is a copy-paste error: the error handling was
copied from the customer-file close block without updating the file
name or status field.

**Anchors:** [app/cbl/CBTRN01C.cbl:361-376]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-053 — File status '23' (key not found) is treated as AOK for TCATBAL reads in CBTRN02C ●

**Statement:** In `CBTRN02C`, after the `READ TCATBAL-FILE` with
`INVALID KEY`, file status `'23'` (key not found) is grouped with
`'00'` in the condition `IF TCATBALF-STATUS = '00' OR '23'`, setting
`APPL-RESULT` to 0 (AOK). This treats a missing category balance
record as a normal non-error outcome, triggering the create path
(`WS-CREATE-TRANCAT-REC = 'Y'` was set in the `INVALID KEY` branch).

**Anchors:** [app/cbl/CBTRN02C.cbl:474-485]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-054 — Wrong password re-displays sign-on screen with error and cursor on password field ●

**Statement:** When the CICS READ of USRSEC succeeds (RESP=0) but the
stored password does not match the input, the program sets
`WS-MESSAGE` to `'Wrong Password. Try again ...'`, positions the cursor
on the `PASSWDL` field (`MOVE -1 TO PASSWDL OF COSGN0AI`), and
re-displays the sign-on screen. No abend or lockout occurs.

**Anchors:** [app/cbl/COSGN00C.cbl:241-246]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-055 — CICS READ errors other than RESP=0 and RESP=13 display generic error with cursor on user-id ●

**Statement:** When the CICS READ of USRSEC returns any RESP code other
than 0 (found) or 13 (not found), the program sets `WS-MESSAGE` to
`'Unable to verify the User ...'`, positions the cursor on the
`USERIDL` field (`MOVE -1 TO USERIDL OF COSGN0AI`), and re-displays the
sign-on screen. The specific CICS error is not surfaced to the user.

**Anchors:** [app/cbl/COSGN00C.cbl:252-257]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-056 — Sign-on screen displays a 2-digit year truncated from the 4-digit current date ●

**Statement:** The sign-on screen date is assembled as
`WS-CURDATE-MM-DD-YY` where the year component `WS-CURDATE-YY` is set
to `WS-CURDATE-YEAR(3:2)` — a substring starting at position 3 of the
4-digit year, taking 2 characters. The screen therefore displays a
2-digit year (e.g., `22` for `2022`), not the full 4-digit year.

**Anchors:** [app/cbl/COSGN00C.cbl:188-190]

**Units affected:** authentication-and-session

**Confidence:** ●

---

### BR-057 — COMBTRAN REPROs into transaction master KSDS without first deleting existing records ●

**Statement:** The COMBTRAN job's `STEP10` executes an IDCAMS `REPRO`
to load the combined transaction file into the transaction master
KSDS (`AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`). No `DELETE` or empty
operation precedes the REPRO. If the KSDS already contains records
with matching `TRAN-ID` keys, the REPRO will either duplicate or
overwrite them depending on the KSDS key uniqueness — risking data
corruption of the transaction master.

**Anchors:** [app/jcl/COMBTRAN.jcl:41-49]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-058 — CBTRN02C abends with ABCODE=999 on any file status other than '00' and '10' ●

**Statement:** `CBTRN02C` evaluates file status codes after file operations
and maps them: `'00'` → `AOK` (success), `'10'` → `EOF` (end of file), and any
other status → error. On an unexpected file status, the program abends via
`CALL CEE3ABD` with `ABCODE=999`. This applies to all file status checks
in the program, including the `9910-DISPLAY-IO-STATUS` / `9999-ABEND-PROGRAM`
error path triggered from open, read, and write operations.

**Anchors:** [app/cbl/CBTRN02C.cbl:347-368, 707-711]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-059 — CBTRN01C abends with ABCODE=999 on any file status other than '00' and '10' ●

**Statement:** `CBTRN01C` evaluates file status codes after file operations
and abends via `CALL CEE3ABD` with `ABCODE=999` on any file status other
than `'00'` (success) and `'10'` (EOF). The abend is invoked from the
`9999-ABEND-PROGRAM` paragraph after displaying the IO status.

**Anchors:** [app/cbl/CBTRN01C.cbl:469-473]

**Units affected:** transaction-posting

**Confidence:** ●

---

### BR-060 — CBTRN02C constructs processing timestamps in DB2 format with microseconds remainder hardcoded to '0000' ●

**Statement:** `CBTRN02C`'s `Z-GET-DB2-FORMAT-TIMESTAMP` paragraph assembles
a DB2-format processing timestamp from `FUNCTION CURRENT-DATE` into the
layout `YYYY-MM-DD-HH.MM.SS.mmmm0000`, where the microseconds remainder
(`DB2-REST`) is hardcoded to `'0000'`. The resulting timestamp is used for
the `TRAN-PROC-TS` field written to the transaction master.

**Anchors:** [app/cbl/CBTRN02C.cbl:692-705, 159-174]

**Units affected:** transaction-posting

**Confidence:** ●
