# Business rules (system)

## Rule index
| BR | Rule (one line) | Units affected | Glyph |
|---|---|---|---|
| BR-001 | Sign-on succeeds only if the user ID exists in the USRSEC credential store | authentication-and-session | ◐ |
| BR-002 | Password check is exact 8-byte equality; mismatch rejects (●) | authentication-and-session | ● |
| BR-003 | User ID and password are uppercased before lookup (case-insensitive auth) | authentication-and-session | ● |
| BR-004 | Blank user ID or blank password blocks the credential lookup | authentication-and-session | ● |
| BR-005 | Role routing: type 'A' → admin menu, everything else → user menu | authentication-and-session | ● |
| BR-006 | Unknown role codes are accepted as USER (fail-open, no rejection branch) | authentication-and-session | ● |
| BR-007 | No lockout, no attempt counter, no failure audit in this unit | authentication-and-session (global auth policy) | ○ |
| BR-008 | User ID and password are each capped at 8 characters | authentication-and-session | ● |
| BR-009 | On success the session commarea is set before hand-off, PGM-CONTEXT = 0 | authentication-and-session | ● |
| BR-010 | The sign-on screen itself has no prior authorization gate | authentication-and-session | ◐ |
| BR-011 | Monthly interest = TRAN-CAT-BAL × DIS-INT-RATE / 1200, truncated, per non-zero-rate line | interest-calculation | ● |
| BR-012 | Rate lookup key = (account group, type, category), exact | interest-calculation | ● |
| BR-013 | Missing group record falls back to the `DEFAULT` group record | interest-calculation | ◐ |
| BR-014 | Missing `DEFAULT` record abends the run | interest-calculation | ● |
| BR-015 | Sign of posted interest follows sign of balance; no debit/credit flag | interest-calculation; transaction-posting | ● |
| BR-016 | One SYSTRAN record per non-zero-rate line, fixed field shape | interest-calculation; transaction-posting | ● |
| BR-017 | Previous account flushed on account change; last account flushed at EOF | interest-calculation | ● |
| BR-018 | Cycle counters (CYC-CREDIT, CYC-DEBIT) zeroed per flushed account | interest-calculation (feeds account-management) | ● |
| BR-019 | Transaction-ID suffix increments unguarded; wraps 999999 → 000000 | interest-calculation; transaction-posting | ● |
| BR-020 | Fee computation is an unimplemented stub (EXIT only) | interest-calculation | ● |
| BR-021 | Any I-O failure aborts the whole run; no rollback | interest-calculation | ● |
| BR-022 | Seed-data anomaly: last byte of every DIS-INT-RATE row is `{` | interest-calculation | ● |
| BR-023 | Card unresolvable ⇒ reject reason 100, no posting | transaction-posting | ● |
| BR-024 | Resolved account missing ⇒ reject reason 101 | transaction-posting | ● |
| BR-025 | Credit-limit test: ACCT-CREDIT-LIMIT < net temp balance ⇒ reject 102 | transaction-posting | ● |
| BR-026 | Expiry test: expiry date < transaction date ⇒ reject 103 | transaction-posting | ● |
| BR-027 | Posting is three ordered writes, non-atomic (partial-posting fallthrough) | transaction-posting | ● |
| BR-028 | DALYTRAN-AMT added to balance; sign routes to CYC-CREDIT / CYC-DEBIT | transaction-posting | ● |
| BR-029 | TCATBAL create-or-increment on key (account, type, category) | transaction-posting | ● |
| BR-030 | Every rejected transaction appended to daily rejects GDG (430-byte record) | transaction-posting | ● |
| BR-031 | RETURN-CODE = 4 iff ≥ 1 reject; I/O failure abends 999 | transaction-posting | ● |
| BR-032 | No uniqueness guard on TRAN-ID master write; duplicate ⇒ abend | transaction-posting | ● |
| BR-033 | CBTRN01C is a read-only verification pass, not a posting program | transaction-posting | ● |
| BR-034 | TRAN-PROC-TS stamped with CURRENT-DATE at post-time | transaction-posting | ● |
| BR-035 | Sign-on PF3 exit: thank-you text sent, then RETURN TRANSID; no KSDS read | authentication-and-session | ● |
| BR-036 | OTHER-AID (invalid key) reshow: error flag set, message on screen, no CICS READ | authentication-and-session | ● |
| BR-037 | CBTRN01C account-read miss: `'ACCOUNT <id> NOT FOUND'` displayed, no persisted effect | transaction-posting | ● |

## BR-001 Sign-on requires the user ID to exist in the USRSEC credential store
- **Statement**: sign-on succeeds iff `CICS READ` of `USRSEC` keyed on the 8-byte uppercased user ID returns `RESP = 0`; `RESP = 13` ⇒ rejected with message `'User not found. Try again ...'`, any other `RESP` ⇒ rejected with `'Unable to verify the User ...'`; in both rejection cases no `XCTL` is issued and the screen is reshown.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:211-219], [app/cbl/COSGN00C.cbl:221], [app/cbl/COSGN00C.cbl:247-256]
- **Units affected**: authentication-and-session (sign-on gate for all downstream)
- **Glyph**: ◐ (rejection branches ● per [app/cbl/COSGN00C.cbl:247-256]; the CICS file-name `'USRSEC  '` → KSDS `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` mapping is CICS-side, ○, [app/cbl/COSGN00C.cbl:39], [app/jcl/DUSRSECJ.jcl:64])

## BR-002 Password check is exact 8-byte equality
- **Statement**: with a matching credential record, the entered (uppercased) password must satisfy `SEC-USR-PWD = WS-USER-PWD` with both operands `PIC X(08)`, no hash, no transform; a mismatch rejects with `'Wrong Password. Try again ...'`, repositions the cursor to the password field, reshows the screen, and issues no `XCTL`.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:223], [app/cbl/COSGN00C.cbl:241-245], [app/cpy/CSUSR01Y.cpy:21]
- **Units affected**: authentication-and-session
- **Glyph**: ●

## BR-003 Both credentials are uppercased before the lookup
- **Statement**: `USERIDI` and `PASSWDI` are normalized with `FUNCTION UPPER-CASE` before the KSDS read and the comparison (case-insensitive credential store); the uppercased user ID is simultaneously copied into `CDEMO-USER-ID`.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:132-136]
- **Units affected**: authentication-and-session; downstream identity is the uppercased ID
- **Glyph**: ● (whether case-insensitivity was a requirement is ○, see unit `questions.md`)

## BR-004 Blank credentials block the credential lookup
- **Statement**: if `USERIDI` is blank/low-values the screen is reshown with `'Please enter User ID ...'`, `WS-ERR-FLG = 'Y'` suppresses `PERFORM READ-USER-SEC-FILE` (via `IF NOT ERR-FLG-ON`) and no KSDS read occurs; the same holds for a blank `PASSWDI` with `'Please enter Password ...'`.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:118-127], [app/cbl/COSGN00C.cbl:138-140], [app/cbl/COSGN00C.cbl:40-42]
- **Units affected**: authentication-and-session
- **Glyph**: ● (the `= LOW-VALUES` idiom is ◐, [app/cbl/COSGN00C.cbl:118-127])

## BR-005 Role routing: 'A' to admin menu, everything else to user menu
- **Statement**: after a successful password match, the commarea is populated, then `IF CDEMO-USRTYP-ADMIN` (88-level on `CDEMO-USER-TYPE` `VALUE 'A'`) ⇒ `CICS XCTL PROGRAM('COADM01C')`; any other byte ⇒ `CICS XCTL PROGRAM('COMEN01C')`.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:230-234], [app/cbl/COSGN00C.cbl:235-239], [app/cpy/COCOM01Y.cpy:26-28]
- **Units affected**: authentication-and-session; determines entry into `COADM01C` vs `COMEN01C`
- **Glyph**: ●

## BR-006 Unknown role codes are accepted as USER (fail-open)
- **Statement**: `SEC-USR-TYPE` of any byte other than `'A'` — including a stray blank, a truncated seed row, or an unknown code — lands in the `ELSE` (user) branch; there is no `WHEN` for an unknown type and no error path is taken.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:230-240], [app/cbl/COSGN00C.cbl:227]
- **Units affected**: authentication-and-session and every role-gated unit downstream
- **Glyph**: ● (whether fail-open was intended is ○, see unit `questions.md`)

## BR-007 No lockout, no attempt counter, no failure audit in this unit
- **Statement**: failed sign-ons (wrong password, user not found, RECEIVE/READ errors) only reshow the screen; `COSGN00C` performs no attempt counting, no lock state transition, no audit write; unlimited retry is possible from the application's side.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:241-256], [app/cbl/COSGN00C.cbl:211-257], [app/cbl/COSGN00C.cbl:218-220]
- **Units affected**: all units (global auth policy)
- **Glyph**: ○ (absence read in this unit's source; CICS-side transaction security/audit exists outside the unit and cannot be excluded)

## BR-008 User ID and password are each capped at 8 characters
- **Statement**: the map fields `USERID` and `PASSWD` are `LENGTH=8` and the store credential fields are `PIC X(08)` — the map field and the stored credential are each 8 bytes; a 9th character cannot be kept to full length (whether the map truncates on entry is a CICS BMS runtime property, ◐ — the anchors prove the widths, not the truncation behavior).
- **Implementing anchors**: [app/bms/COSGN00.bms:156-180], [app/cpy/CSUSR01Y.cpy:18], [app/cpy/CSUSR01Y.cpy:21], [app/cpy/COCOM01Y.cpy:25]
- **Units affected**: authentication-and-session; also caps `CDEMO-USER-ID`
- **Glyph**: ● (intentional rule vs truncation accident is ○, see unit `questions.md`)

## BR-009 On success the session commarea is set before hand-off
- **Statement**: the successful sign-on writes `CDEMO-FROM-TRANID ← 'CC00'`, `CDEMO-FROM-PROGRAM ← 'COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE ← SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT ← ZEROS` (88 `CDEMO-PGM-ENTER`) and only then issues the `XCTL` with that commarea.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:224-228], [app/cbl/COSGN00C.cbl:231-239], [app/cpy/COCOM01Y.cpy:30-31]
- **Units affected**: authentication-and-session; contract for `COADM01C`/`COMEN01C`
- **Glyph**: ●

## BR-010 The sign-on screen has no prior authorization gate
- **Statement**: any terminal parked on transaction `CC00` can enter the sign-on screen and submit credentials; `COSGN00C` contains no per-screen or per-function authorization check before the role branch — the only role decision is the `CDEMO-USRTYP-ADMIN` routing.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:80-95], [app/cbl/COSGN00C.cbl:230-240]
- **Units affected**: all units (entry point of the application)
- **Glyph**: ◐ (no gate is visible in this unit's source; CICS transaction security for `CC00` lives outside the unit, ○)

## BR-011 Monthly interest per balance line
- **Statement**: for each (account, type, category) balance line whose looked-up rate is non-zero, `WS-MONTHLY-INT = TRAN-CAT-BAL * DIS-INT-RATE / 1200`, computed without `ROUNDED` (truncated to 2 decimals), accumulated into the account's `WS-TOTAL-INT`; the account total is posted to `ACCT-CURR-BAL` exactly once per account per run.
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:464-467], [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:200]
- **Units affected**: interest-calculation (writes account master; feeds transaction-posting)
- **Glyph**: ● (formula/truncation as written; ◐ that `DIS-INT-RATE` is an annual percentage so `/1200` = monthly accrual — inferred from formula shape, not stated)

## BR-012 Rate lookup key = (account group, type, category), exact
- **Statement**: the rate for a line is the `DIS-INT-RATE` of the DISCGRP record whose key is exactly `ACCT-GROUP-ID(10) || TRANCAT-TYPE-CD(2) || TRANCAT-CD(4)`, where `ACCT-GROUP-ID` is read from the account-master record of the line's account (not from the balance line).
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:210-213], [app/cbl/CBACT04C.cbl:415-420], [app/cpy/CVTRA02Y.cpy:4-9], [app/data/ASCII/discgrp.txt:1-51]
- **Units affected**: interest-calculation
- **Glyph**: ●

## BR-013 Rate lookup missing-group fallback to `DEFAULT`
- **Statement**: if the exact (group,type,cat) record is missing (VSAM status `'23'`), the program re-reads DISCGRP once with group key `DEFAULT` keeping the same type/cat; a rate of 0 from either read skips both interest computation and transaction write.
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:415-420], [app/cbl/CBACT04C.cbl:422], [app/cbl/CBACT04C.cbl:436-438], [app/cbl/CBACT04C.cbl:214]
- **Units affected**: interest-calculation
- **Glyph**: ◐ (fallback existence and dual-status intent ● per [app/cbl/CBACT04C.cbl:436-438]; the exact status-tolerance semantics of `IF DISCGRP-STATUS = '00' OR '23'` at [app/cbl/CBACT04C.cbl:422] — a syntactically irregular construct — is ○, depends on the compiler)

## BR-014 No second fallback: missing `DEFAULT` record abends
- **Statement**: if the `DEFAULT` record for a (type,cat) combo is also missing, the program abends (`CEE3ABD`, code 999) — the `DEFAULT` re-read is bare (no `INVALID KEY`) and accepts only status `'00'`; the whole run dies, including for the remaining accounts. The fallback can silently change the rate: `A00000000` type 07 cat 0001 = 15.0 vs `DEFAULT` type 07 cat 0001 = 0.0 in the seed.
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:444-445], [app/cbl/CBACT04C.cbl:446-459], [app/cbl/CBACT04C.cbl:628-632], [app/data/ASCII/discgrp.txt:17], [app/data/ASCII/discgrp.txt:34]
- **Units affected**: interest-calculation
- **Glyph**: ●

## BR-015 Sign of posted interest follows sign of balance
- **Statement**: no sign test exists on the accrual path; with `TRAN-CAT-BAL < 0` and `DIS-INT-RATE > 0`, `WS-MONTHLY-INT < 0`, so the posted transaction has negative `TRAN-AMT` with codes `TRAN-TYPE-CD '01'` / `TRAN-CAT-CD '05'` (sign carried solely in the amount, no debit/credit flag set), and the account posting *decrements* `ACCT-CURR-BAL`.
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:464-465], [app/cbl/CBACT04C.cbl:482-483], [app/cbl/CBACT04C.cbl:490], [app/cbl/CBACT04C.cbl:352], [app/cpy/CVTRA01Y.cpy:9]
- **Units affected**: interest-calculation; binding on transaction-posting (downstream consumers of SYSTRAN must expect negative interest amounts)
- **Glyph**: ● (verified absence of any sign guard across [app/cbl/CBACT04C.cbl:188-222], [app/cbl/CBACT04C.cbl:350-356], [app/cbl/CBACT04C.cbl:462-470])

## BR-016 Interest transaction record shape
- **Statement**: for each non-zero-rate line the program writes exactly one SYSTRAN record with: `TRAN-ID = PARM-DATE(10) + WS-TRANID-SUFFIX(6)` (16 chars), `TRAN-TYPE-CD '01'`, `TRAN-CAT-CD '05'`, `TRAN-SOURCE 'System'`, `TRAN-DESC = 'Int. for a/c ' + ACCT-ID`, `TRAN-AMT = WS-MONTHLY-INT` (signed), merchant fields zeroed/spaced, `TRAN-CARD-NUM` from the card-xref record, `TRAN-ORIG-TS` = `TRAN-PROC-TS` = build-time `CURRENT-DATE` in `YYYY-MM-DD-HH.MIN.SS.MM0000` shape.
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:473-515], [app/cbl/CBACT04C.cbl:151-165], [app/cbl/CBACT04C.cbl:613-624], [app/jcl/INTCALC.jcl:22], [app/jcl/INTCALC.jcl:37-41]
- **Units affected**: interest-calculation; binding on transaction-posting
- **Glyph**: ● (the comment at [app/cbl/CBACT04C.cbl:140] disagrees with the emitted bytes — the comment is wrong, the code is as cited)

## BR-017 Account-change flush and EOF flush
- **Statement**: the previous account is flushed (posted + counters zeroed + `REWRITE`) whenever `TRANCAT-ACCT-ID` changes — the input file must present one account's lines contiguously; the last account is flushed once at EOF; the very first account is not flushed before data load (`WS-FIRST-TIME` gate).
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:194-200], [app/cbl/CBACT04C.cbl:170], [app/cbl/CBACT04C.cbl:219-221]
- **Units affected**: interest-calculation
- **Glyph**: ● (code; the sorted/contiguous-by-account ordering of TCATBALF is an external contract, ○ — who populates/sorts it is not in this unit's sources)

## BR-018 Cycle counters always zeroed per flushed account
- **Statement**: every flushed account — including accounts whose lines all carried rate 0 — gets `ACCT-CURR-CYC-CREDIT = 0` and `ACCT-CURR-CYC-DEBIT = 0` written by `REWRITE` in the same record update as the balance posting.
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:353-354], [app/cbl/CBACT04C.cbl:356], [app/cbl/CBACT04C.cbl:350-351]
- **Units affected**: interest-calculation; binding on account-management (field semantics of `ACCT-CURR-CYC-*` defined in `CVACT01Y`, ○)
- **Glyph**: ●

## BR-019 Transaction-ID sequence: unguarded counter
- **Statement**: `WS-TRANID-SUFFIX` (`9(06)`) increments by 1 per written interest transaction, is not reset per account or per run, has no overflow guard, and wraps `999999 → 000000` after 1,000,000 transactions, repeating prior `TRAN-ID`s (collision risk).
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:173], [app/cbl/CBACT04C.cbl:474], [app/cbl/CBACT04C.cbl:476-480], [app/cbl/CBACT04C.cbl:91]
- **Units affected**: interest-calculation; binding on transaction-posting (id uniqueness cannot be assumed after wrap)
- **Glyph**: ●

## BR-020 Fee computation is an unimplemented stub
- **Statement**: the run banner promises interest *and fees*, but `1400-COMPUTE-FEES` executes only `EXIT`; no fee is ever computed or posted for any line.
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:518-520], [app/jcl/INTCALC.jcl:20]
- **Units affected**: interest-calculation
- **Glyph**: ●

## BR-021 Any I-O failure aborts the whole run; no rollback
- **Statement**: every I-O error outside the DISCGRP `'23'` fallback DISPLAYs and abends (`CEE3ABD` code 999); a missing account or card-xref record mid-run terminates the batch with already-`REWRITE`n accounts left on disk, no rollback (verified absence), and possibly a partial SYSTRAN generation.
- **Implementing anchors**: [app/cbl/CBACT04C.cbl:628-632], [app/cbl/CBACT04C.cbl:372-413], [app/jcl/INTCALC.jcl:37-41], [app/cbl/CBACT04C.cbl:356-368]
- **Units affected**: interest-calculation
- **Glyph**: ● (code; the partial-generation consequence is ◐, inferred; no-rollback absence verified across [app/cbl/CBACT04C.cbl:350-370], [app/cbl/CBACT04C.cbl:628-632])

## BR-022 Rate-field seed data anomaly
- **Statement**: byte 22 of **every** `discgrp.txt` row — the last byte of `DIS-INT-RATE` (`S9(04)V99`) — is `{`, not a digit; observed 6-char slices are `00000{` (30 rows), `00150{` (15 rows), `00250{` (6 rows); if REPRO loads the file verbatim the stored rate is non-numeric and the interest gate/compute operate on an undefined value.
- **Implementing anchors**: [app/data/ASCII/discgrp.txt:1-51], [app/cpy/CVTRA02Y.cpy:9], [app/jcl/DISCGRP.jcl:54-61], [app/cbl/CBACT04C.cbl:214], [app/cbl/CBACT04C.cbl:464-465]
- **Units affected**: interest-calculation (feeds BR-011, BR-013; the anomaly hunt)
- **Glyph**: ● (the `{` bytes, read in the seed file); ○ (runtime effect under REPRO — unresolvable from sources)

## BR-023 Card unresolvable ⇒ reject 100, no posting
- **Statement**: for every record read from the daily transaction input, the card is resolved in the card cross-reference using `DALYTRAN-CARD-NUM` as key; if the XREF read returns `INVALID KEY`, the transaction fails with reason `100` / `INVALID CARD NUMBER FOUND`, no TCATBAL / account / master write occurs, and the record goes to the daily reject file.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:380-392], [app/cbl/CBTRN02C.cbl:385-387], [app/cbl/CBTRN02C.cbl:213-215]
- **Units affected**: transaction-posting
- **Glyph**: ●

## BR-024 Resolved account missing ⇒ reject 101
- **Statement**: when the XREF resolves, the account is read by `XREF-ACCT-ID`; if the account read returns `INVALID KEY`, the transaction fails with reason `101` / `ACCOUNT RECORD NOT FOUND` and is rejected without any balance or master write.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:393-422], [app/cbl/CBTRN02C.cbl:397-399]
- **Units affected**: transaction-posting
- **Glyph**: ●

## BR-025 Credit-limit test (net-credit side only)
- **Statement**: if the account exists, `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` is computed; if `ACCT-CREDIT-LIMIT < WS-TEMP-BAL` the transaction fails with reason `102` / `OVERLIMIT TRANSACTION`; otherwise the credit-limit check passes.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:403-413], [app/cbl/CBTRN02C.cbl:187]
- **Units affected**: transaction-posting (reads `ACCTDATA.VSAM.KSDS`, owner out-of-unit)
- **Glyph**: ● (check as coded; the note that the formula bounds only the net-credit side — a negative amount decreases `WS-TEMP-BAL` and cannot fail the check by itself — is ◐, arithmetic consequence + business interpretation)

## BR-026 Expiry test against transaction date
- **Statement**: after the credit-limit test, if `ACCT-EXPIRAION-DATE` (verbatim source misspelling) is string-less-than the first 10 bytes (`YYYY-MM-DD`) of `DALYTRAN-ORIG-TS`, the transaction fails with reason `103` / `TRANSACTION RECEIVED AFTER ACCT EXPIRATION`; otherwise it passes.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:414-420]
- **Units affected**: transaction-posting (reads `ACCTDATA.VSAM.KSDS`, owner out-of-unit)
- **Glyph**: ● (check as coded; the storage format of `ACCT-EXPIRAION-DATE` is not resolvable in this unit's sources, ○)

## BR-027 Posting order, non-atomic, partial-posting fallthrough
- **Statement**: a validated transaction is posted by three writes in strict order — (1) TCATBAL create-or-ADD, (2) account update + `REWRITE`, (3) transaction-master `WRITE`; there is no back-out: if the step-2 `REWRITE` hits `INVALID KEY`, the program sets reason `109` / `ACCOUNT RECORD NOT FOUND` without abending and still executes step 3, so the TCATBAL update stays committed while the master receives the transaction (persisted partial-posting state); a non-`'00'` status on the master `WRITE` (incl. a duplicate key) instead aborts the run via `CEE3ABD` 999 — two different failure contracts for the same posting.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:440-442], [app/cbl/CBTRN02C.cbl:554-560], [app/cbl/CBTRN02C.cbl:562-579], [app/cbl/CBTRN02C.cbl:566-578], [app/cbl/CBTRN02C.cbl:707-711]
- **Units affected**: transaction-posting
- **Glyph**: ●

## BR-028 Balance arithmetic and the sign convention
- **Statement**: posting adds `DALYTRAN-AMT` to `ACCT-CURR-BAL`; additionally, if `DALYTRAN-AMT >= 0` it is added to `ACCT-CURR-CYC-CREDIT`, otherwise to `ACCT-CURR-CYC-DEBIT` — system convention as coded: positive = credit, negative = debit (`DALYTRAN-AMT` / `TRAN-AMT` are `PIC S9(09)V99`).
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:547-552], [app/cpy/CVTRA06Y.cpy:10], [app/cpy/CVTRA05Y.cpy:10]
- **Units affected**: transaction-posting (mutates `ACCTDATA.VSAM.KSDS`, owner out-of-unit)
- **Glyph**: ● (code as-is; whether every upstream TYPE-CD/CAT-CD producer obeys the signed convention is ○)

## BR-029 TCATBAL create-or-increment
- **Statement**: for key (account, type, category) the category balance is updated: if no record exists, a new record is created with `TRAN-CAT-BAL` = the transaction's amount (after `INITIALIZE`) and `WRITE`; if it exists, `TRAN-CAT-BAL` is incremented by the amount and `REWRITE`; both read statuses `'00'` and `'23'` are treated as acceptable.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:469-471], [app/cbl/CBTRN02C.cbl:473-479], [app/cbl/CBTRN02C.cbl:481-493], [app/cbl/CBTRN02C.cbl:495-499], [app/cbl/CBTRN02C.cbl:504-510], [app/cbl/CBTRN02C.cbl:527-528], [app/cbl/CBTRN02C.cbl:93-96], [app/cbl/CBTRN02C.cbl:97]
- **Units affected**: transaction-posting (owns the write to `TCATBALF.VSAM.KSDS`)
- **Glyph**: ● (create-or-increment mechanics: the `WS-CREATE-TRANCAT-REC` flag is set by the `INVALID KEY` clause at [app/cbl/CBTRN02C.cbl:473-479] and branched at [app/cbl/CBTRN02C.cbl:495-499], independently of the status test; the PIC/offset of `TRAN-CAT-BAL` inside the opaque `FD-FD-TRAN-CAT-DATA PIC X(33)` is declared in a copybook outside this unit, ○); ◐ (the "both statuses `'00'` and `'23'` acceptable" clause rests on the syntactically irregular `IF TCATBALF-STATUS = '00' OR '23'` at [app/cbl/CBTRN02C.cbl:481] — the same compiler-dependent construct flagged in BR-013)

## BR-030 Reject capture
- **Statement**: every rejected transaction is appended to the daily rejects file as the 350-byte daily record copied verbatim (`MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA`) plus an 80-byte validation trailer (`WS-VALIDATION-FAIL-REASON 9(04)` + `WS-VALIDATION-FAIL-REASON-DESC X(76)`); the rejects file is a 5-generation SCRATCH GDG of LRECL 430.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:446-465], [app/cbl/CBTRN02C.cbl:176-182], [app/jcl/POSTTRAN.jcl:34-38], [app/jcl/DALYREJS.jcl:21-29]
- **Units affected**: transaction-posting
- **Glyph**: ●

## BR-031 Batch exit contract
- **Statement**: when the run finishes, `RETURN-CODE` is set to 4 iff at least one transaction was rejected, otherwise it stays 0; any open/read/write I/O failure (other than the reason-109 fallthrough path) terminates the run via `CALL 'CEE3ABD'` with abend code 999, `TIMING = 0`.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:229-231], [app/cbl/CBTRN02C.cbl:707-711], [app/jcl/POSTTRAN.jcl:23-43]
- **Units affected**: transaction-posting (JCL layer)
- **Glyph**: ● (code + JCL absence as written — `POSTTRAN.jcl` contains no step-conditional reacting to MAXCC 4; whether a downstream job consumes the exit code is ○)

## BR-032 No uniqueness guard on the master write
- **Statement**: before writing the transaction master, the program does not test whether the `TRAN-ID` already exists; the `WRITE` accepts only status `'00'` and abends (999) on anything else, so a duplicate surfaces as an abend, never as a skip; because no such guard exists, re-running the batch over the same daily input re-adds the amounts to TCATBAL and the account accumulators.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:562-579], [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527], [app/cbl/CBTRN02C.cbl:547-552], [app/jcl/TRANFILE.jcl:49-62]
- **Units affected**: transaction-posting
- **Glyph**: ● (absence of the guard, as read; the re-run double-add is ◐, deducted from the absence; external single-posting control is ○)

## BR-033 CBTRN01C AS-IS: read-only verification pass, not a posting program
- **Statement**: `CBTRN01C` opens its six files (all `OPEN INPUT`), reads the daily transaction file record by record, and for each record performs XREF lookup by card → on hit, account read → `DISPLAY` only; on a card that cannot be verified it displays `'CARD NUMBER … COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID- …'` and moves to the next record — no counter, no reject record, no other persisted effect; the program contains no `WRITE` or `REWRITE` of any file it opens; the header at line 5 claims "Post the records from daily transaction file" and the code refutes it (header/behavior divergence).
- **Implementing anchors**: [app/cbl/CBTRN01C.cbl:164-186], [app/cbl/CBTRN01C.cbl:254], [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:291], [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:327], [app/cbl/CBTRN01C.cbl:345], [app/cbl/CBTRN01C.cbl:180-184], [app/cbl/CBTRN01C.cbl:5]
- **Units affected**: transaction-posting
- **Glyph**: ● (as-is display behavior and header divergence; the absence clause "no `WRITE` or `REWRITE` of any file it opens" is ◐ — the cited anchors show the six `OPEN INPUT`s only, not the absence of writes, and the file's 494 lines exceed a whole-span read, so the absence clause rests on a lower glyph; its operational role is ○ — no JCL in this unit's packet invokes CBTRN01C)

## BR-034 Processing timestamp stamped at post-time
- **Statement**: at posting, `TRAN-PROC-TS` in the master record is overwritten with a 26-byte value assembled from `FUNCTION CURRENT-DATE` as a date/`UU.MM.SS`-shaped string with `'0000'` in the trailing 4 characters — the master's `PROC-TS` records the batch post moment, not the value carried in the daily input record.
- **Implementing anchors**: [app/cbl/CBTRN02C.cbl:437-438], [app/cbl/CBTRN02C.cbl:692-705], [app/cpy/CVTRA05Y.cpy:17]
- **Units affected**: transaction-posting
- **Glyph**: ● (code as-is; whether the emitted value is a genuine DB2 TIMESTAMP is ○ — the source comment at [app/cbl/CBTRN02C.cbl:149] documents `EEEE-MM-DD-UU.MM.SS.HH0000`)

## BR-035 Sign-on PF3 exit: thank-you text, then RETURN — no KSDS read
- **Statement**: when `EIBAID = DFHPF3` (EIBCALEN non-zero), `COSGN00C` moves `CCDA-MSG-THANK-YOU` into `WS-MESSAGE`, performs `SEND-PLAIN-TEXT` (`CICS SEND TEXT ... ERASE FREEKB`), then issues a bare `CICS RETURN` inside `SEND-PLAIN-TEXT` and a final `CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)` at the tail of the mainline — no `RECEIVE MAP`, no `READ USRSEC` happens on this path: the PF3 exit is a text send plus a double RETURN.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:88-90], [app/cbl/COSGN00C.cbl:164-173], [app/cbl/COSGN00C.cbl:98-102]
- **Units affected**: authentication-and-session (session exit path; the bare `RETURN` at [app/cbl/COSGN00C.cbl:171-172] ends the task before the transid-parked tail RETURN is significant — that sequencing is a CICS runtime effect, ◐)
- **Glyph**: ● (both the PF3 branch and the sends/returns are read in source)

## BR-036 Invalid-key (OTHER AID) reshow
- **Statement**: when `EIBAID` is neither `DFHENTER` nor `DFHPF3` (EIBCALEN non-zero), `COSGN00C` falls into `WHEN OTHER`: `WS-ERR-FLG = 'Y'`, the `CCDA-MSG-INVALID-KEY` message is moved to `WS-MESSAGE`, and `SEND-SIGNON-SCREEN` reshows the map with the message on `ERRMSGO`, cursor repositioned (`CICS SEND MAP ... ERASE CURSOR`) — no `RECEIVE MAP` and no `READ USRSEC` occur on this path before the trailing `CICS RETURN`.
- **Implementing anchors**: [app/cbl/COSGN00C.cbl:91-94], [app/cbl/COSGN00C.cbl:145-157], [app/cbl/COSGN00C.cbl:98-102]
- **Units affected**: authentication-and-session (same screen state as a failed sign-on: ZEROED commarea parked on `CC00`)
- **Glyph**: ●

## BR-037 CBTRN01C account-read miss: display and continue
- **Statement**: in `CBTRN01C`, when the XREF lookup for a card succeeds but the subsequent `READ ACCOUNT-FILE ... KEY IS FD-ACCT-ID` returns `INVALID KEY`, the program displays `'INVALID ACCOUNT NUMBER FOUND'` and `'ACCOUNT ' ACCT-ID ' NOT FOUND'`, sets `WS-ACCT-READ-STATUS = 4`, and the main loop simply proceeds to the next daily record — no counter, no reject record, no write, no abend: the miss is display-only.
- **Implementing anchors**: [app/cbl/CBTRN01C.cbl:173-179], [app/cbl/CBTRN01C.cbl:241-250]
- **Units affected**: transaction-posting (verification pass only — no persisted effect, per BR-033)
- **Glyph**: ●

## Critic
- **Round 1** (8 gaps): R1/R2/R6 added BR-035 (PF3 exit), BR-036 (invalid-key reshow), BR-037 (account-read-miss); R3 reworded BR-008 truncation clause (widths-anchored, ◐); R4 corrected BR-014 group id to `A00000000`; R5 BR-033 absence clause → ◐; R7 SM-A `SEEDED→ABSENT` → ● anchored `DUSRSECJ.jcl:62`; R8 admin-user matrix row → ○ unobserved (unit not excavated).
- **Round 2** (2 gaps): G1 BR-014 + READ anchor [app/cbl/CBACT04C.cbl:444-445]; G2 BR-029 "both statuses acceptable" clause → ◐ (irregular `OR '23'` construct, compiler-dependent), anchored on the `WS-CREATE-TRANCAT-REC` path.
- **Round 3** (0 gaps): NO ACTIONABLE GAPS — critic dry. (Hard 3-round ceiling reached; last pass added 0.)
