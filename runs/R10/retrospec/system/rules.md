# Business rules - CardDemo (Lens 2, merged)

## Scope and legend

- Scope: the three units declared in `analysis.scope_units` and excavated - `interest-calculation` (program `CBACT04C`, job `INTCALC`), `transaction-posting` (programs `CBTRN02C`/`CBTRN01C`, jobs `POSTTRAN`, `COMBTRAN`, `TRANFILE`, `TRANIDX`, `DALYREJS`), `authentication-and-session` (program `COSGN00C`, transaction `CC00`, job `DUSRSECJ`). The 12 other units of `retrospec/ledger/units.json` are out of scope by declaration; where a rule below names one of their programs (`COMEN01C`, `COADM01C`, `COUSR01C`), only the cited span was read.
- Source: this file merges the three per-unit fragments in `retrospec/ledger/rules-fragments/` without dropping, re-grading or inventing a rule. Rules are renumbered globally `BR-NNN` in the order interest-calculation, transaction-posting, authentication-and-session; the fragment id is kept as alias in each heading and in the mapping table at the end.
- Glyphs: `●` confirmed in source (the anchor proves it) · `◐` inferred from patterns or conventions · `○` gap, needs a human. Anchors are `[app/path/file.ext:start-end]`, copied verbatim from the fragments (which re-verified them against the source).
- A rule is behavioural and testable: a formula, a written or rewritten record, a rejection, an abend, a routing decision. Rules that only describe a contract are kept and tagged `(descriptive - shared kernel)`.
- Open questions: transaction-posting raised `Q-001..Q-016` in `retrospec/questions.md`; the two other fragments reference their unit `questions.md` by topic (no numbered id exists yet). Anomaly candidates flagged `▲` in the fragments are carried as "anomaly candidate" so the anomaly hunt can cross-reference them.

---

## 0. Cross-cutting rules and shared kernel

Contracts that two or more excavated units depend on. Each line points to the rule(s) that carry the behaviour and its anchors.

| Kernel contract | What every unit must agree on | Carried by | Confidence | Units depending |
|---|---|---|---|---|
| Session/commarea record `CARDDEMO-COMMAREA` (`app/cpy/COCOM01Y.cpy`) | Layout `CDEMO-GENERAL-INFO` (`CDEMO-FROM-TRANID X(04)`, `CDEMO-FROM-PROGRAM X(08)`, `CDEMO-TO-TRANID X(04)`, `CDEMO-TO-PROGRAM X(08)`, `CDEMO-USER-ID X(08)`, `CDEMO-USER-TYPE X(01)`, `CDEMO-PGM-CONTEXT 9(01)`) + customer/account/card/last-map groups; `CDEMO-PGM-CONTEXT` 0 = first entry, 1 = re-entry; no `VALUE` clauses | BR-078, BR-068 | ● [app/cpy/COCOM01Y.cpy:19-44] | authentication-and-session, menu-navigation, user-administration, every online unit copying `COCOM01Y` |
| User-type domain | `88 CDEMO-USRTYP-ADMIN VALUE 'A'`, `88 CDEMO-USRTYP-USER VALUE 'U'` on the commarea; `SEC-USR-TYPE PIC X(01)` on the record has no level-88; seed uses exactly `A`/`U`; behaviour: `'A'` -> `COADM01C`, anything else -> `COMEN01C` | BR-079, BR-069 | ● [app/cpy/COCOM01Y.cpy:26-28] [app/cpy/CSUSR01Y.cpy:22] [app/cbl/COSGN00C.cbl:230-240] | authentication-and-session, menu-navigation, user-administration |
| Sign-on proof and sign-off | Sign-off = `XCTL PROGRAM('COSGN00C')` with no commarea; the menus accept any `EIBCALEN > 0` as proof of sign-on; `CC00` is `RESSEC(NO) CMDSEC(NO)` | BR-075, BR-076, BR-081 | ● [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94] [app/csd/CARDDEMO.CSD:378-385] | authentication-and-session, menu-navigation, user-administration |
| Privilege fixed at sign-on | `CDEMO-USER-TYPE` written once by `COSGN00C`; re-derivation commented out downstream | BR-077 | ◐ [app/cbl/COSGN00C.cbl:227] [app/cbl/COMEN01C.cbl:181-182] [app/cbl/COUSR01C.cbl:172-173] | authentication-and-session, menu-navigation, user-administration |
| Transaction record `TRAN-RECORD` (`app/cpy/CVTRA05Y.cpy`, RECLN 350) | `TRAN-ID X(16)` @0 (KSDS key `KEYS(16 0)`), `TRAN-TYPE-CD X(02)`, `TRAN-CAT-CD 9(04)`, `TRAN-SOURCE X(10)`, `TRAN-DESC X(100)`, `TRAN-AMT S9(09)V99`, `TRAN-MERCHANT-ID 9(09)`, `TRAN-MERCHANT-NAME X(50)`, `TRAN-MERCHANT-CITY X(50)`, `TRAN-MERCHANT-ZIP X(10)`, `TRAN-CARD-NUM X(16)`, `TRAN-ORIG-TS X(26)`, `TRAN-PROC-TS X(26)` @304 (AIX key `KEYS(26 304)`), `FILLER X(20)`; written in full by both `CBTRN02C` and `CBACT04C` | BR-040, BR-010, BR-014, BR-015 | ● [app/cpy/CVTRA05Y.cpy:4-18] [app/jcl/TRANFILE.jcl:53] [app/jcl/TRANFILE.jcl:84] | transaction-posting, interest-calculation, transaction-inquiry, reporting, statements, bill-payment |
| Daily record `DALYTRAN-RECORD` (`app/cpy/CVTRA06Y.cpy`) | Field-for-field identical to `TRAN-RECORD` with prefix `DALYTRAN-`; twelve fields copied one-for-one on posting, `TRAN-PROC-TS` regenerated | BR-040 | ● [app/cpy/CVTRA06Y.cpy:4-18] | transaction-posting |
| Transaction-id schemes | Interest: `PARM-DATE X(10)` ‖ 6-digit per-run sequence from `000001` (unique only within a run); daily: `TRAN-ID <- DALYTRAN-ID` verbatim, assigner unknown; a duplicate on the master WRITE abends; `COMBTRAN` merges `SYSTRAN` and `TRANSACT.BKUP` without de-duplication | BR-011, BR-012, BR-040, BR-046, BR-053 | ● mechanics, ○ cross-producer uniqueness (Q-007, Q-002) [app/cbl/CBACT04C.cbl:474-480] [app/cbl/CBTRN02C.cbl:425-438] [app/jcl/COMBTRAN.jcl:22-37] | interest-calculation, transaction-posting, transaction-inquiry |
| Transaction type/category codes | Interest transactions carry `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'` (stored `0005`), `TRAN-SOURCE = 'System'`, `TRAN-MERCHANT-ID = 0`, description prefix `'Int. for a/c '`; posting validates neither `DALYTRAN-TYPE-CD` nor `DALYTRAN-CAT-CD`; no level-88 or reference table in the excavated packets; the rate table only covers categories 0001-0004 of type 01 | BR-013, BR-052, BR-029, BR-042 | ● codes, ○ valid domain (Q-016) [app/cbl/CBACT04C.cbl:482-484] [app/cbl/CBTRN02C.cbl:370-422] | interest-calculation, transaction-posting, transaction-type-reference, reporting |
| DB2-style timestamp | `YYYY-MM-DD-HH.MM.SS.hh0000` from `FUNCTION CURRENT-DATE`; interest sets `TRAN-ORIG-TS = TRAN-PROC-TS`; posting keeps `DALYTRAN-ORIG-TS` and regenerates `TRAN-PROC-TS`; AIX on `TRAN-PROC-TS` depends on this format | BR-017, BR-040, BR-055 | ● [app/cbl/CBACT04C.cbl:613-624] [app/cbl/CBTRN02C.cbl:692-705] | interest-calculation, transaction-posting, transaction-inquiry, statements |
| Category balance `TRAN-CAT-BAL-RECORD` (`app/cpy/CVTRA01Y.cpy`, RECLN 50) | Key `TRANCAT-ACCT-ID 9(11)` + `TRANCAT-TYPE-CD X(02)` + `TRANCAT-CD 9(04)`; `TRAN-CAT-BAL S9(09)V99`; created lazily and accumulated by posting, read-only and never reset by the interest run | BR-042, BR-003, BR-025 | ● layout and writers, ○ reset job (Q-015) [app/cpy/CVTRA01Y.cpy:4-10] [app/cbl/CBTRN02C.cbl:467-501] [app/cbl/CBACT04C.cbl:236] | transaction-posting, interest-calculation |
| Account fields and cycle-bucket sign contract (`app/cpy/CVACT01Y.cpy`) | Posting: `ACCT-CURR-BAL += DALYTRAN-AMT`; amounts `>= 0` -> `ACCT-CURR-CYC-CREDIT`, `< 0` -> `ACCT-CURR-CYC-DEBIT` (DEBIT is a non-positive running sum). Interest: `ACCT-CURR-BAL += Σ interest`, both buckets reset to 0, whole record rewritten, last account in key order excepted. `ACCT-ACTIVE-STATUS X(01)` is read by neither unit | BR-044, BR-019, BR-020, BR-022, BR-023, BR-052 | ● [app/cbl/CBTRN02C.cbl:545-554] [app/cbl/CBACT04C.cbl:350-369] [app/cpy/CVACT01Y.cpy:7-14]; business meaning of the buckets ○ (Q-003) | transaction-posting, interest-calculation, account-management, bill-payment, statements |
| Overlimit input | `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` against `ACCT-CREDIT-LIMIT`; the buckets it reads are the ones the interest run zeroes | BR-035, BR-020 | ● [app/cbl/CBTRN02C.cbl:403-413] | transaction-posting, interest-calculation |
| Card-to-account resolution `CARD-XREF-RECORD` (`app/cpy/CVACT03Y.cpy`) | `XREF-CARD-NUM X(16)` (key), `XREF-CUST-ID 9(09)`, `XREF-ACCT-ID 9(11)`; posting reads by card, interest reads by alternate key on account id (declared without `WITH DUPLICATES`) | BR-032, BR-033, BR-016 | ● [app/cpy/CVACT03Y.cpy:4-8] [app/cbl/CBTRN02C.cbl:380-392] [app/cbl/CBACT04C.cbl:394-395] | transaction-posting, interest-calculation, card-management |
| Batch file-status / abend policy | Any untolerated status: display `'ERROR ...'`, `'FILE STATUS IS: NNNN'`, `'ABENDING PROGRAM'`, `CALL 'CEE3ABD'` with `ABCODE = 999`, `TIMING = 0` (user abend U0999); no CLOSE before the abend; no checkpoint, no restart, no unit of work. Tolerated: `'10'` on the driver READ (EOF), `'23'` on the first DISCGRP READ (interest) and on the TCATBAL READ (posting); the account REWRITE in posting is the only silent failure (reason 109) | BR-026, BR-049, BR-045, BR-041, BR-027 | ● [app/cbl/CBACT04C.cbl:628-648] [app/cbl/CBTRN02C.cbl:707-727] | interest-calculation, transaction-posting, batch-orchestration |
| Batch/online file coordination | `CLOSEFIL`/`OPENFIL` close and reopen CICS files (`TRANSACT`, `CCXREF`, `ACCTDAT`, `CXACAIX`, `USRSEC`) around the batch chain; while `USRSEC` is closed every sign-on fails with `'Unable to verify the User ...'`; `TCATBALF` is not in the list; `ACCTFILE` is `DISP=SHR` while rewritten by both batch programs | BR-066, BR-051, BR-025 | ● JCL, ◐ operational consequence (Q-012) [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30] [app/jcl/INTCALC.jcl:33-34] | authentication-and-session, transaction-posting, interest-calculation, batch-orchestration |
| Output GDG conventions | `SYSTRAN(+1)` (interest, `RECFM=F,LRECL=350`) and `DALYREJS(+1)` (rejects, `LRECL=430`, base `LIMIT(5) SCRATCH`) are `DISP=(NEW,CATLG,DELETE)`: kept on success, deleted on abend | BR-018, BR-038, BR-056 | ● [app/jcl/INTCALC.jcl:37-41] [app/jcl/POSTTRAN.jcl:34-38] [app/jcl/DALYREJS.jcl:21-28] | interest-calculation, transaction-posting, batch-orchestration |
| Credential store `SEC-USER-DATA` (`app/cpy/CSUSR01Y.cpy`, 80 bytes) | `SEC-USR-ID X(08)` key, `SEC-USR-FNAME X(20)`, `SEC-USR-LNAME X(20)`, `SEC-USR-PWD X(08)` clear text, `SEC-USR-TYPE X(01)`, `SEC-USR-FILLER X(23)`; KSDS `KEYS(8,0) RECORDSIZE(80,80) REUSE`; seeded and reset wholesale by `DUSRSECJ` | BR-080, BR-082, BR-083 | ● [app/cpy/CSUSR01Y.cpy:17-23] [app/jcl/DUSRSECJ.jcl:64-66] | authentication-and-session, user-administration |

---

## 1. Unit interest-calculation (BR-001..BR-031, program CBACT04C, job INTCALC)

### BR-001 - Monthly interest formula (BR-INT-01)
- Statement: For one transaction-category balance row, monthly interest is computed verbatim as `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200`, where `TRAN-CAT-BAL PIC S9(09)V99` is the row balance, `DIS-INT-RATE PIC S9(04)V99` is the rate returned by the disclosure-group lookup, and the result field is `WS-MONTHLY-INT PIC S9(09)V99`. Only executed when `DIS-INT-RATE NOT = 0` (BR-009).
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:464-465] [app/cbl/CBACT04C.cbl:168] [app/cpy/CVTRA01Y.cpy:9] [app/cpy/CVTRA02Y.cpy:9]
- Units affected: interest-calculation
- Related: the divisor 1200 is a literal; nothing names it "months x percent" (BR-004).

### BR-002 - Truncation to the cent, no rounding, no size check (BR-INT-02)
- Statement: The `COMPUTE` carries no `ROUNDED` phrase and no `ON SIZE ERROR`; the exact quotient is stored into `WS-MONTHLY-INT PIC S9(09)V99`, so digits below the second decimal are dropped (COBOL truncation, toward zero) and an overflow of the 9 integer digits would be silently truncated high-order. Example: balance 100.00 at rate 19.99 -> 1999.00 / 1200 = 1.665833... -> stored `1.66` (a `ROUNDED` result would be 1.67); balance -50.00 at 15.00 -> -0.625 -> stored `-0.62`.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:464-465] [app/cbl/CBACT04C.cbl:168]
- Units affected: interest-calculation
- Related: the exact number of intermediate decimals is compiler-defined (◐). Unit questions.md: is truncation (not half-up rounding) the intended policy?

### BR-003 - Interest base is the per-category balance, not the account balance (BR-INT-03)
- Statement: The multiplicand is `TRAN-CAT-BAL` from the current `TRAN-CAT-BAL-RECORD` (one balance per account x transaction type x transaction category); `ACCT-CURR-BAL PIC S9(10)V99` of the account master is never an input to the formula, it is only the target of the roll-up (BR-019).
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:465] [app/cbl/CBACT04C.cbl:352] [app/cpy/CVTRA01Y.cpy:4-10] [app/cpy/CVACT01Y.cpy:7]
- Units affected: interest-calculation, transaction-posting (producer of `TCATBALF` balances - ○ not visible in this unit)
- Related: `CBACT04C` opens `TCATBALF` INPUT only and never resets the balances [app/cbl/CBACT04C.cbl:236]; Q-015.

### BR-004 - The rate is an annual percentage rate applied for one month (BR-INT-04)
- Statement: Dividing `balance x rate` by 1200 (= 12 x 100) means `DIS-INT-RATE` is stored as a percentage per year (e.g. `15.00` = 15 % APR) and one run charges one month (APR / 12). Example: 1000.00 at 15.00 -> 15000.00 / 1200 = 12.50.
- Confidence: ◐
- Anchors: [app/cbl/CBACT04C.cbl:464-465] [app/cpy/CVTRA02Y.cpy:9] [app/data/ASCII/discgrp.txt:1-4]
- Units affected: interest-calculation
- Related: inferred from the literal 1200 and the sample values 15.00 / 25.00; no comment states the rate unit or run frequency. Unit questions.md: is `DIS-INT-RATE` an APR; how often is `INTCALC` scheduled.

### BR-005 - Negative category balances yield negative interest (BR-INT-05)
- Statement: No sign test precedes the computation or the write: a negative `TRAN-CAT-BAL` produces a negative `WS-MONTHLY-INT`, which is added to `WS-TOTAL-INT` (reducing the account balance at flush) and written as a negative `TRAN-AMT` interest transaction.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:464-467] [app/cbl/CBACT04C.cbl:490]
- Units affected: interest-calculation, transaction-posting (consumer of negative "interest" records - ○)
- Related: anomaly candidate. Unit questions.md: should interest be computed on credit balances at all.

### BR-006 - Rate lookup key is (account disclosure group, transaction type, transaction category) (BR-INT-06)
- Statement: For every driver row the program builds `FD-DISCGRP-KEY` from `ACCT-GROUP-ID PIC X(10)` of the account master, `TRANCAT-TYPE-CD PIC X(02)` and `TRANCAT-CD PIC 9(04)` of the balance row, and performs a random `READ DISCGRP-FILE INTO DIS-GROUP-RECORD`. The rate used is `DIS-INT-RATE` of the row found. The key is rebuilt for every row (no caching).
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:210-213] [app/cbl/CBACT04C.cbl:416] [app/cbl/CBACT04C.cbl:76-82] [app/cpy/CVTRA02Y.cpy:4-10] [app/cpy/CVACT01Y.cpy:16]
- Units affected: interest-calculation, account-management (owner of `ACCT-GROUP-ID`)

### BR-007 - Fallback to the `DEFAULT` disclosure group when the account's group has no row (BR-INT-07)
- Statement: If the first `READ DISCGRP-FILE` returns status `'23'` (record not found), the program displays `'DISCLOSURE GROUP RECORD MISSING'` and `'TRY WITH DEFAULT GROUP CODE'`, moves the literal `'DEFAULT'` into `FD-DIS-ACCT-GROUP-ID PIC X(10)` (padded to `'DEFAULT   '`), leaves the type and category parts of the key unchanged, and reads again (`1200-A-GET-DEFAULT-INT-RATE`). Status `'00'` on either read makes that row's `DIS-INT-RATE` the rate in force.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:416-423] [app/cbl/CBACT04C.cbl:436-439] [app/cbl/CBACT04C.cbl:443-447] [app/cbl/CBACT04C.cbl:79] [app/data/ASCII/discgrp.txt:18-34]
- Units affected: interest-calculation
- Related: a rate can never be stale - on the miss path either the DEFAULT row is found or the program abends (BR-008).

### BR-008 - No rate for the type/category in either group aborts the whole run (BR-INT-08)
- Statement: If the DEFAULT-group read returns any status other than `'00'` (including `'23'`), the program displays `'ERROR READING DEFAULT DISCLOSURE GROUP'`, `'FILE STATUS IS: NNNN'` + status, and abends with user code 999 via `CEE3ABD`. Likewise, any status other than `'00'` or `'23'` on the first read displays `'ERROR READING DISCLOSURE GROUP FILE'` and abends. Rows already processed keep their effects (account REWRITEs are already committed to VSAM; the `TRANSACT` output dataset is deleted by the JCL disposition).
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:422-435] [app/cbl/CBACT04C.cbl:443-459] [app/cbl/CBACT04C.cbl:628-632] [app/jcl/INTCALC.jcl:37]
- Units affected: interest-calculation, batch-orchestration
- Related: anomaly candidate (partial run). Unit questions.md: is a full-run abend intended. See BR-029 for the (01, 0005) gap.

### BR-009 - Zero rate: no interest computed, no transaction written, row skipped (BR-INT-09)
- Statement: After the lookup, `IF DIS-INT-RATE NOT = 0` guards both `1300-COMPUTE-INTEREST` and `1400-COMPUTE-FEES`. A row whose resolved rate is `0` produces no `WS-MONTHLY-INT`, no addition to `WS-TOTAL-INT`, and no `TRAN-RECORD`; processing moves to the next row. The account is still flushed at the next break (BR-020), so its cycle counters are reset even when every row was zero-rated.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:214-217] [app/cbl/CBACT04C.cbl:350-356]
- Units affected: interest-calculation
- Related: the test is on the numeric value, so any non-zero negative rate passes. Sample data: BR-030.

### BR-010 - One interest transaction per (account, type, category) row with a non-zero rate (BR-INT-10)
- Statement: `1300-COMPUTE-INTEREST` writes exactly one `TRAN-RECORD` per computed row (`PERFORM 1300-B-WRITE-TX` after the `ADD`), carrying the row's own `WS-MONTHLY-INT` as `TRAN-AMT PIC S9(09)V99` - the per-category detail, not the account total. Rows skipped by BR-009 produce no record.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:467-468] [app/cbl/CBACT04C.cbl:490] [app/cbl/CBACT04C.cbl:500] [app/cpy/CVTRA05Y.cpy:10]
- Units affected: interest-calculation, transaction-posting (consumer of `SYSTRAN`)
- Related: Σ `TRAN-AMT` over an account's interest records = the amount added to `ACCT-CURR-BAL` (BR-019), except for the last account of the run (BR-022).

### BR-011 - Transaction id = 10-byte JCL PARM + 6-digit per-run sequence (BR-INT-11)
- Statement: Before each write `ADD 1 TO WS-TRANID-SUFFIX PIC 9(06) VALUE 0`, then `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE INTO TRAN-ID` - `TRAN-ID PIC X(16)` is exactly `PARM-DATE PIC X(10)` followed by the zero-padded suffix. The sequence restarts at `000001` on every run. With the JCL as shipped (`PARM='2022071800'`) the first id is `2022071800000001`.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:173] [app/cbl/CBACT04C.cbl:474-480] [app/cbl/CBACT04C.cbl:176-178] [app/jcl/INTCALC.jcl:22] [app/cpy/CVTRA05Y.cpy:5]
- Units affected: interest-calculation, transaction-posting, transaction-inquiry
- Related: `PARM-LENGTH` is never inspected; a longer PARM is cut to 10 bytes (●), a shorter one leaks undefined bytes into the id (◐). Unit questions.md: PARM convention.

### BR-012 - Transaction ids are unique only within a run (BR-INT-12)
- Statement: Because the suffix restarts at 1 each run and the prefix is a hard-coded JCL literal, two runs with the same PARM generate identical `TRAN-ID`s; and because the `ADD` has no `ON SIZE ERROR`, a run with more than 999,999 interest rows wraps the suffix to `000000` and repeats ids inside the run.
- Confidence: ◐
- Anchors: [app/cbl/CBACT04C.cbl:173] [app/cbl/CBACT04C.cbl:474] [app/jcl/INTCALC.jcl:22]
- Units affected: interest-calculation, transaction-posting
- Related: anomaly candidate. Mechanics ●; collision with other producers' ids ◐ (Q-007).

### BR-013 - Interest transaction classification codes (BR-INT-13) (descriptive - shared kernel)
- Statement: Every interest transaction is written with `TRAN-TYPE-CD PIC X(02)` = `'01'`, `TRAN-CAT-CD PIC 9(04)` = literal `'05'`, and `TRAN-SOURCE PIC X(10)` = `'System'`.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:482-484] [app/cpy/CVTRA05Y.cpy:6-8]
- Units affected: interest-calculation, transaction-posting, transaction-type-reference, reporting, statements
- Related: `'05'` moved to a 4-digit numeric field is stored as `0005` (◐). No level-88 or reference table in the packet (Q-016).

### BR-014 - Transaction description literal (BR-INT-14)
- Statement: `TRAN-DESC PIC X(100)` receives `STRING 'Int. for a/c ' , ACCT-ID DELIMITED BY SIZE` - the 13-character literal followed by the 11-digit `ACCT-ID PIC 9(11)` (24 bytes). Bytes 25-100 are not written by the STRING and retain whatever `TRAN-RECORD` held before.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:485-489] [app/cpy/CVTRA05Y.cpy:9] [app/cpy/CVACT01Y.cpy:5]
- Units affected: interest-calculation, transaction-posting, transaction-inquiry
- Related: ◐ bytes 25-100 are in practice the WORKING-STORAGE initial content, not guaranteed to be spaces.

### BR-015 - Merchant fields are blank on interest transactions (BR-INT-15)
- Statement: `TRAN-MERCHANT-ID PIC 9(09)` = `0`; `TRAN-MERCHANT-NAME PIC X(50)`, `TRAN-MERCHANT-CITY PIC X(50)`, `TRAN-MERCHANT-ZIP PIC X(10)` = `SPACES`. The trailing `FILLER PIC X(20)` is not set by the program.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:491-494] [app/cpy/CVTRA05Y.cpy:11-14] [app/cpy/CVTRA05Y.cpy:18]
- Units affected: interest-calculation, transaction-posting, reporting

### BR-016 - Card number attributed to the interest transaction (BR-INT-16)
- Statement: At each account break the program reads `XREF-FILE INTO CARD-XREF-RECORD` with `KEY IS FD-XREF-ACCT-ID` (the `ALTERNATE RECORD KEY` on account id, declared without `WITH DUPLICATES`); every interest transaction of that account then carries `TRAN-CARD-NUM PIC X(16)` = `XREF-CARD-NUM` of the single row returned.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:38] [app/cbl/CBACT04C.cbl:204-205] [app/cbl/CBACT04C.cbl:394-395] [app/cbl/CBACT04C.cbl:495] [app/cpy/CVACT03Y.cpy:5-7] [app/cpy/CVTRA05Y.cpy:15]
- Units affected: interest-calculation, card-management, account-management
- Related: anomaly candidate. ◐ multi-card account gets the first card in AIX sequence; ○ whether the AIX path is `UNIQUEKEY`.

### BR-017 - Timestamps are the run's wall-clock time, DB2 format, identical for origin and processing (BR-INT-17)
- Statement: `Z-GET-DB2-FORMAT-TIMESTAMP` moves `FUNCTION CURRENT-DATE` into `COBOL-TS` and rebuilds `DB2-FORMAT-TS PIC X(26)` as `YYYY-MM-DD-HH.MM.SS.hh0000`. Both `TRAN-ORIG-TS` and `TRAN-PROC-TS` receive this same value; `PARM-DATE` plays no role in the timestamps.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:496-498] [app/cbl/CBACT04C.cbl:613-624] [app/cbl/CBACT04C.cbl:141-165] [app/cpy/CVTRA05Y.cpy:16-17]
- Units affected: interest-calculation, transaction-posting, transaction-inquiry, statements

### BR-018 - Interest transactions go to a new sequential dataset, not to the transaction master (BR-INT-18)
- Statement: `TRANSACT-FILE` is `ORGANIZATION IS SEQUENTIAL`, opened `OUTPUT`, allocated as new GDG generation `AWS.M2.CARDDEMO.SYSTRAN(+1)`, `DISP=(NEW,CATLG,DELETE)`, `RECFM=F,LRECL=350`. Records are `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; any write status other than `'00'` displays `'ERROR WRITING TRANSACTION RECORD'` and abends.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:53-56] [app/cbl/CBACT04C.cbl:309] [app/cbl/CBACT04C.cbl:500-514] [app/jcl/INTCALC.jcl:37-41] [app/cpy/CVTRA05Y.cpy:2]
- Units affected: interest-calculation, transaction-posting, batch-orchestration
- Related: the consumer is `COMBTRAN` (BR-053); whether posted interest feeds the next cycle's `TCATBALF` is ○.

### BR-019 - Account balance grows by the sum of its monthly interest rows, once per account (BR-INT-19)
- Statement: `WS-TOTAL-INT PIC S9(09)V99` is zeroed at each account break and accumulates every `WS-MONTHLY-INT` of that account; at the flush `ADD WS-TOTAL-INT TO ACCT-CURR-BAL PIC S9(10)V99` (no `ON SIZE ERROR`) and the whole `ACCOUNT-RECORD` is `REWRITE`n to `ACCOUNT-FILE`. Example: rows 12.50 and 8.33 -> `ACCT-CURR-BAL` 1400.00 -> 1420.83.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:200] [app/cbl/CBACT04C.cbl:467] [app/cbl/CBACT04C.cbl:352] [app/cbl/CBACT04C.cbl:356] [app/cpy/CVACT01Y.cpy:7]
- Units affected: interest-calculation, account-management
- Related: anomaly candidate - not idempotent, a rerun adds the interest again (BR-027).

### BR-020 - Cycle credit/debit counters are reset unconditionally at the flush (BR-INT-20)
- Statement: In `1050-UPDATE-ACCOUNT`, `MOVE 0 TO ACCT-CURR-CYC-CREDIT` and `MOVE 0 TO ACCT-CURR-CYC-DEBIT` (both `PIC S9(10)V99`) execute before the `REWRITE` regardless of the value of `WS-TOTAL-INT`. A `REWRITE` status other than `'00'` displays `'ERROR RE-WRITING ACCOUNT FILE'` and abends. No other field of `ACCOUNT-RECORD` is modified.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:350-369] [app/cpy/CVACT01Y.cpy:13-14]
- Units affected: interest-calculation, account-management, transaction-posting (maintains the same counters, BR-044)
- Related: unit questions.md: is this the intended definition of "cycle end".

### BR-021 - Control break by account id; the flush applies to the previous account (BR-INT-21)
- Statement: Rows arrive in `TCATBALF` key order because the INDEXED file is read `ACCESS MODE IS SEQUENTIAL`. When `TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM PIC X(11) VALUE SPACES`: if `WS-FIRST-TIME NOT = 'Y'` the previous account is flushed (`1050-UPDATE-ACCOUNT`), otherwise `WS-FIRST-TIME` is set to `'N'`; then `WS-TOTAL-INT` = 0, the new id is saved, and the account master and cross-reference rows for the new account are read.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:28-31] [app/cbl/CBACT04C.cbl:167] [app/cbl/CBACT04C.cbl:170] [app/cbl/CBACT04C.cbl:194-205] [app/cpy/CVTRA01Y.cpy:5-8]
- Units affected: interest-calculation
- Related: ◐ numeric-vs-alphanumeric compare behaves as intended. No secondary break on type or category.

### BR-022 - The last account of the run is never flushed (BR-INT-22)
- Statement: `1050-UPDATE-ACCOUNT` is reachable only from the account-break path. The `ELSE PERFORM 1050-UPDATE-ACCOUNT` at lines 219-220 belongs to `IF END-OF-FILE = 'N'`, which is always true inside `PERFORM UNTIL END-OF-FILE = 'Y'`; the branch is dead. Hence the account whose rows are last in key order gets its interest transactions written (BR-010) but its `ACCT-CURR-BAL` is not increased, its cycle counters are not reset and its record is not rewritten.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:137] [app/cbl/CBACT04C.cbl:188-196] [app/cbl/CBACT04C.cbl:218-222] [app/cbl/CBACT04C.cbl:340] [app/cbl/CBACT04C.cbl:350-356]
- Units affected: interest-calculation, account-management, transaction-posting (reconciliation)
- Related: anomaly candidate (money impact every run). Corollary ●: an empty `TCATBALF` ends the run normally with no REWRITE and no transaction.

### BR-023 - Every balance row is processed; no filter on account status, type or category (BR-INT-23)
- Statement: The driver loop reads every record of `TCATBAL-FILE` until status `'10'`, increments `WS-RECORD-COUNT` and `DISPLAY`s the raw record, then processes it. No selection is applied on `TRANCAT-TYPE-CD`, `TRANCAT-CD`, `TRAN-CAT-BAL` or on `ACCT-ACTIVE-STATUS PIC X(01)` (inactive/closed accounts accrue interest and get their counters reset). Any read status other than `'00'`/`'10'` displays `'ERROR READING TRANSACTION CATEGORY FILE'` and abends.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:188-193] [app/cbl/CBACT04C.cbl:325-348] [app/cbl/CBACT04C.cbl:210-217] [app/cpy/CVACT01Y.cpy:6]
- Units affected: interest-calculation, account-management
- Related: `WS-RECORD-COUNT PIC 9(09)` is never displayed (minor). Unit questions.md: should inactive/closed accounts be excluded.

### BR-024 - A missing account master or cross-reference row is fatal (BR-INT-24)
- Statement: `1100-GET-ACCT-DATA` reads `ACCOUNT-FILE INTO ACCOUNT-RECORD` by `FD-ACCT-ID`; `1110-GET-XREF-DATA` reads `XREF-FILE INTO CARD-XREF-RECORD` by alternate key `FD-XREF-ACCT-ID`. In both, `INVALID KEY` only displays `'ACCOUNT NOT FOUND: '` + the key, and the following status test displays `'ERROR READING ACCOUNT FILE'` / `'ERROR READING XREF FILE'` and abends. There is no skip-and-continue path.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:372-391] [app/cbl/CBACT04C.cbl:393-413]
- Units affected: interest-calculation, account-management, card-management
- Related: anomaly candidate (minor): both misses print the same wording.

### BR-025 - File open modes and what is and is not modified (BR-INT-25)
- Statement: `OPEN INPUT TCATBAL-FILE`, `OPEN INPUT XREF-FILE`, `OPEN INPUT DISCGRP-FILE`, `OPEN I-O ACCOUNT-FILE`, `OPEN OUTPUT TRANSACT-FILE`, in that order, each with status check (`'00'` else DISPLAY + abend). The run modifies only the account master (REWRITE) and creates the transaction output; the category balances and the rate table are never written by this program.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:182-186] [app/cbl/CBACT04C.cbl:236] [app/cbl/CBACT04C.cbl:254] [app/cbl/CBACT04C.cbl:272] [app/cbl/CBACT04C.cbl:291] [app/cbl/CBACT04C.cbl:309] [app/jcl/INTCALC.jcl:27-41]
- Units affected: interest-calculation, batch-orchestration
- Related: anomaly candidate: `ACCTFILE` is `DISP=SHR` while opened `I-O` [app/jcl/INTCALC.jcl:33-34]; minor: DISCGRP open failure message reads `'ERROR OPENING DALY REJECTS FILE'` [app/cbl/CBACT04C.cbl:281].

### BR-026 - Uniform error policy: any untolerated I/O status ends the run with user abend 999 (BR-INT-26)
- Statement: Every OPEN, READ, WRITE, REWRITE and CLOSE follows the same pattern: on status other than `'00'` display a message, copy the status to `IO-STATUS`, perform `9910-DISPLAY-IO-STATUS` (`'FILE STATUS IS: NNNN'`) and `9999-ABEND-PROGRAM` (`'ABENDING PROGRAM'`, `ABCODE = 999`, `TIMING = 0`, `CALL 'CEE3ABD'`). Only two non-`'00'` statuses are tolerated: `'10'` on the driver READ and `'23'` on the first DISCGRP READ (BR-007). No file is closed before the abend.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:234-250] [app/cbl/CBACT04C.cbl:330-331] [app/cbl/CBACT04C.cbl:422] [app/cbl/CBACT04C.cbl:436] [app/cbl/CBACT04C.cbl:628-648]
- Units affected: interest-calculation, batch-orchestration
- Related: ◐ `CEE3ABD` with code 999 surfaces as U0999; `DISP=(NEW,CATLG,DELETE)` deletes the partial `SYSTRAN(+1)` while account REWRITEs are kept.

### BR-027 - Job INTCALC: single step, hard-coded PARM, no restart or idempotency control (BR-INT-27)
- Statement: `INTCALC` runs `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'`; DDs `TCATBALF`, `XREFFILE`, `XREFFIL1`, `ACCTFILE`, `DISCGRP` all `DISP=SHR`, `TRANSACT` new GDG generation. No `COND`/`IF`, no restart step, no checkpoint, no pre-step clearing anything. A rerun therefore adds interest to `ACCT-CURR-BAL` a second time and produces a second `SYSTRAN` generation with the same `TRAN-ID`s (BR-011, BR-019).
- Confidence: ●
- Anchors: [app/jcl/INTCALC.jcl:22-41] [app/cbl/CBACT04C.cbl:352] [app/cbl/CBACT04C.cbl:474-480]
- Units affected: interest-calculation, batch-orchestration
- Related: anomaly candidate (non-idempotent). ○ run frequency and the upstream job populating `TCATBALF` (Q-015).

### BR-028 - Rate table is replaced wholesale, has no effective dates (BR-INT-28)
- Statement: Job `DISCGRP` deletes the cluster `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (`SET MAXCC = 0` tolerates absence), redefines it (`KEYS(16 0) RECORDSIZE(50 50) SHAREOPTIONS(2 3) INDEXED`) and `REPRO`s the flat file `AWS.M2.CARDDEMO.DISCGRP.PS` into it. `DIS-GROUP-RECORD` carries no effective-date field, so the rate in force for any `INTCALC` run is whatever the last load contained.
- Confidence: ●
- Anchors: [app/jcl/DISCGRP.jcl:22-61] [app/cpy/CVTRA02Y.cpy:4-10] [app/jcl/INTCALC.jcl:35-36]
- Units affected: interest-calculation, batch-orchestration
- Related: no `COND` between the three steps. Unit questions.md: rate-change governance.

### BR-029 - Interest-category balances (type 01, category 0005) have no rate row in the shipped table (BR-INT-29)
- Statement: The interest transactions carry type `'01'` / category `0005` (BR-013), but the sample rate table has rows only for categories 0001-0004 of type 01 in every group. If a later cycle's `TCATBALF` holds a (01, 0005) balance, the group lookup and the DEFAULT fallback both miss and the run abends (BR-008).
- Confidence: ◐
- Anchors: [app/cbl/CBACT04C.cbl:482-483] [app/data/ASCII/discgrp.txt:1-4] [app/data/ASCII/discgrp.txt:18-21] [app/data/ASCII/discgrp.txt:35-38] [app/cbl/CBACT04C.cbl:443-459]
- Units affected: interest-calculation, transaction-posting
- Related: anomaly candidate; depends on whether posted interest ever reaches `TCATBALF` (Q-015).

### BR-030 - Sample rate semantics: group `ZEROAPR` and types 02/03 never accrue interest (BR-INT-30)
- Statement: Decoding `app/data/ASCII/discgrp.txt` with the `DIS-GROUP-RECORD` layout: group `A000000000` and `DEFAULT   ` carry 15.00 for (01,0001), 25.00 for (01,0002-0004), 0.00 for all type 02 and 03 rows, 15.00 for types 04, 05, 06 (and 07 for `A000000000`, 0.00 for `DEFAULT` 07); group `ZEROAPR   ` carries 0.00 on every row. Those rows fall under BR-009 and produce no interest transaction.
- Confidence: ◐
- Anchors: [app/data/ASCII/discgrp.txt:1-51] [app/cpy/CVTRA02Y.cpy:6-9] [app/cbl/CBACT04C.cbl:214]
- Units affected: interest-calculation, account-management
- Related: sample data, not code; production groups and rates are ○.

### BR-031 - Fees are not assessed (BR-INT-31)
- Statement: `1400-COMPUTE-FEES` is performed for every row with a non-zero rate but contains only the comment `* To be implemented` and `EXIT.`; no fee amount is computed, written or added to any balance.
- Confidence: ●
- Anchors: [app/cbl/CBACT04C.cbl:216] [app/cbl/CBACT04C.cbl:518-520] [app/jcl/INTCALC.jcl:20]
- Units affected: interest-calculation
- Related: anomaly candidate: the JCL comment promises "compute interest and fees".

---

## 2. Unit transaction-posting (BR-032..BR-057, programs CBTRN02C / CBTRN01C, jobs POSTTRAN, COMBTRAN, TRANFILE, TRANIDX, DALYREJS)

### BR-032 - Card number must exist in the cross-reference file (reason 100) (BR-TRP-01)
- Statement: For each daily transaction, `DALYTRAN-CARD-NUM PIC X(16)` is used as the key of a random `READ XREF-FILE INTO CARD-XREF-RECORD` (dataset `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`). If the read raises `INVALID KEY`, the transaction is rejected with `WS-VALIDATION-FAIL-REASON = 100` and `WS-VALIDATION-FAIL-REASON-DESC = 'INVALID CARD NUMBER FOUND'`. The card master (`CARDFILE`) is not opened by CBTRN02C.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:380-392] [app/cbl/CBTRN02C.cbl:28-61] [app/cpy/CVTRA06Y.cpy:15] [app/cpy/CVACT03Y.cpy:5] [app/jcl/POSTTRAN.jcl:32-33]
- Units affected: transaction-posting, card-management
- Related: ◐ `XREFFILE-STATUS` is not tested after the READ; card status/expiry never checked (BR-052, Q-008).

### BR-033 - The cross-referenced account must exist in the account master (reason 101) (BR-TRP-02)
- Statement: When the card lookup succeeded, `XREF-ACCT-ID PIC 9(11)` is moved to `FD-ACCT-ID` and a random `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` is issued against `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`. If the read raises `INVALID KEY`, the transaction is rejected with reason `101` and description `'ACCOUNT RECORD NOT FOUND'`.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:393-399] [app/cpy/CVACT03Y.cpy:7] [app/cbl/CBTRN02C.cbl:86-89] [app/jcl/POSTTRAN.jcl:39-40]
- Units affected: transaction-posting, account-management

### BR-034 - Validation order, short-circuit, and single reason slot (last writer wins) (BR-TRP-03)
- Statement: Validations run in the fixed order 100 -> 101 -> 102 -> 103. The account lookup (101) is performed only `IF WS-VALIDATION-FAIL-REASON = 0`; the overlimit (102) and expiration (103) tests both run, sequentially and unconditionally, inside the `NOT INVALID KEY` branch of the account READ. Because 102 and 103 each `MOVE` into the same `WS-VALIDATION-FAIL-REASON PIC 9(04)` / `WS-VALIDATION-FAIL-REASON-DESC PIC X(76)`, a transaction that is both overlimit and past expiry is rejected with reason `103` only. Exactly one reason code is ever reported per reject.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:370-378] [app/cbl/CBTRN02C.cbl:400-421] [app/cbl/CBTRN02C.cbl:180-182] [app/cbl/CBTRN02C.cbl:208-209]
- Units affected: transaction-posting
- Related: Q-004, Q-008. The section ends with `* ADD MORE VALIDATIONS HERE` [app/cbl/CBTRN02C.cbl:377].

### BR-035 - Overlimit test (reason 102) (BR-TRP-04)
- Statement: The program computes `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` and accepts the transaction `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL` (equality passes). Otherwise it is rejected with reason `102`, description `'OVERLIMIT TRANSACTION'`. `ACCT-CURR-BAL` does not participate. Operands: `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` are `PIC S9(10)V99`; `DALYTRAN-AMT` is `PIC S9(09)V99`; `WS-TEMP-BAL` is `PIC S9(09)V99`.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:403-413] [app/cbl/CBTRN02C.cbl:187] [app/cpy/CVACT01Y.cpy:8] [app/cpy/CVACT01Y.cpy:13-14] [app/cpy/CVTRA06Y.cpy:10]
- Units affected: transaction-posting, account-management, interest-calculation (same cycle buckets)
- Related: ◐ the difference is a gross cycle volume, not a net exposure (Q-003); ◐ `WS-TEMP-BAL` one digit narrower than its operands, no `ON SIZE ERROR` (Q-010).

### BR-036 - Expiration test (reason 103) (BR-TRP-05)
- Statement: The transaction is accepted `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` (identifier typo `EXPIRAION` verbatim; both operands 10-byte alphanumeric compared as text; equality passes). Otherwise it is rejected with reason `103`, description `'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'`.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:414-420] [app/cpy/CVACT01Y.cpy:11] [app/cpy/CVTRA06Y.cpy:16]
- Units affected: transaction-posting, account-management
- Related: ◐ a blank origination timestamp passes; format guarantees ○ (Q-009). `DALYTRAN-PROC-TS` is not used in any validation.

### BR-037 - Accept / reject dispatch per transaction (BR-TRP-06)
- Statement: For every record read from `DALYTRAN-FILE`, `WS-TRANSACTION-COUNT` is incremented, the reason slot is reset (`MOVE 0 TO WS-VALIDATION-FAIL-REASON`, `MOVE SPACES TO WS-VALIDATION-FAIL-REASON-DESC`), and `1500-VALIDATE-TRAN` is performed. If the reason is still `0` the transaction is posted (`2000-POST-TRANSACTION`); otherwise `WS-REJECT-COUNT` is incremented and a reject record is written (`2500-WRITE-REJECT-REC`). A rejected transaction updates no balance and is not written to the transaction master.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:202-219] [app/cbl/CBTRN02C.cbl:184-186]
- Units affected: transaction-posting

### BR-038 - Reject record layout and target file (BR-TRP-07)
- Statement: A reject record is 430 bytes: `REJECT-TRAN-DATA PIC X(350)` = the input `DALYTRAN-RECORD` verbatim, followed by `VALIDATION-TRAILER PIC X(80)` = `WS-VALIDATION-TRAILER` (`WS-VALIDATION-FAIL-REASON PIC 9(04)` zoned, then `WS-VALIDATION-FAIL-REASON-DESC PIC X(76)`). It is written with `WRITE FD-REJS-RECORD FROM REJECT-RECORD` to `DALYREJS` = `AWS.M2.CARDDEMO.DALYREJS(+1)`, `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)`. Reason codes that can appear: `0100`, `0101`, `0102`, `0103`.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:176-182] [app/cbl/CBTRN02C.cbl:446-451] [app/cbl/CBTRN02C.cbl:82-84] [app/cbl/CBTRN02C.cbl:46-49] [app/jcl/POSTTRAN.jcl:34-38]
- Units affected: transaction-posting
- Related: consumer of the rejects ○ (Q-014).

### BR-039 - Reject WRITE failure abends the run (BR-TRP-08)
- Statement: If `DALYREJS-STATUS` is not `'00'` after the reject WRITE, the program displays `'ERROR WRITING TO REJECTS FILE'`, the status, and abends.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:450-464]
- Units affected: transaction-posting

### BR-040 - Construction of the transaction-master record from the daily record (BR-TRP-09)
- Statement: On acceptance, twelve fields are copied one-for-one from `DALYTRAN-RECORD` to `TRAN-RECORD` (`TRAN-ID <- DALYTRAN-ID`, `TRAN-TYPE-CD`, `TRAN-CAT-CD`, `TRAN-SOURCE`, `TRAN-DESC`, `TRAN-AMT`, `TRAN-MERCHANT-ID`, `TRAN-MERCHANT-NAME`, `TRAN-MERCHANT-CITY`, `TRAN-MERCHANT-ZIP`, `TRAN-CARD-NUM`, `TRAN-ORIG-TS`). `TRAN-PROC-TS PIC X(26)` is NOT copied from `DALYTRAN-PROC-TS`; it is generated from `FUNCTION CURRENT-DATE` as `DB2-FORMAT-TS` = `YYYY-MM-DD-HH.MM.SS.hh0000`. The trailing `FILLER PIC X(20)` is never assigned.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:425-438] [app/cbl/CBTRN02C.cbl:692-705] [app/cbl/CBTRN02C.cbl:150-174] [app/cpy/CVTRA05Y.cpy:5-18] [app/cpy/CVTRA06Y.cpy:5-18]
- Units affected: transaction-posting, transaction-inquiry, reporting, bill-payment, interest-calculation
- Related: `TRAN-ID` is not assigned by this program - uniqueness of `DALYTRAN-ID` is ○ (Q-007).

### BR-041 - Posting order and absence of atomicity (BR-TRP-10)
- Statement: A posted transaction updates three files in the fixed order (1) category balance `TCATBAL-FILE` (`2700-UPDATE-TCATBAL`), (2) account master `ACCOUNT-FILE` (`2800-UPDATE-ACCOUNT-REC`), (3) transaction master `TRANSACT-FILE` (`2900-WRITE-TRANSACTION-FILE`). There is no commit point, checkpoint, restart key or compensation: a failure at step 2 or 3 leaves earlier steps applied.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:193-234]
- Units affected: transaction-posting, batch-orchestration
- Related: ◐ a plain rerun re-adds already-posted amounts (Q-006); reason 109 case BR-045 (Q-005).

### BR-042 - Transaction-category balance: add, create if missing (BR-TRP-11)
- Statement: The category-balance key is `(FD-TRANCAT-ACCT-ID <- XREF-ACCT-ID, FD-TRANCAT-TYPE-CD <- DALYTRAN-TYPE-CD, FD-TRANCAT-CD <- DALYTRAN-CAT-CD)`. A random `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD` is issued; `TCATBALF-STATUS` `'00'` or `'23'` are accepted, any other status abends. If the key is absent (`INVALID KEY`, flag `WS-CREATE-TRANCAT-REC = 'Y'`, message `'TCATBAL record not found for key : ' FD-TRAN-CAT-KEY '.. Creating.'`) the record is created: `INITIALIZE TRAN-CAT-BAL-RECORD`, key fields set, `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `WRITE`. If present: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `REWRITE`. `TRAN-CAT-BAL` is `PIC S9(09)V99`.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:467-501] [app/cbl/CBTRN02C.cbl:503-510] [app/cbl/CBTRN02C.cbl:526-528] [app/cbl/CBTRN02C.cbl:91-97] [app/cpy/CVTRA01Y.cpy:4-10] [app/jcl/POSTTRAN.jcl:41-42]
- Units affected: transaction-posting, interest-calculation
- Related: ◐ no `ON SIZE ERROR`; unknown codes create rows (Q-016); no reset job in this unit (Q-015).

### BR-043 - Category-balance WRITE / REWRITE failures abend the run (BR-TRP-12)
- Statement: After the create `WRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD` or the `REWRITE`, any `TCATBALF-STATUS` other than `'00'` displays `'ERROR WRITING TRANSACTION BALANCE FILE'` (create) or `'ERROR REWRITING TRANSACTION BALANCE FILE'` (update), the 4-digit status, and abends (BR-049).
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:510-524] [app/cbl/CBTRN02C.cbl:528-542]
- Units affected: transaction-posting
- Related: the only failure in the post path that does not leave a partial posting.

### BR-044 - Account balance update: current balance and cycle buckets by sign (BR-TRP-13)
- Statement: For a posted transaction the account image read in BR-033 is updated as: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL` (always); then `IF DALYTRAN-AMT >= 0` -> `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT`, `ELSE` -> `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT`. A zero amount goes to the CREDIT bucket. The DEBIT bucket accumulates negative values. The record is then `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`; all other account fields are rewritten unchanged. Targets are `PIC S9(10)V99`.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:545-554] [app/cpy/CVACT01Y.cpy:7] [app/cpy/CVACT01Y.cpy:13-14] [app/cbl/CBTRN02C.cbl:395]
- Units affected: transaction-posting, account-management, interest-calculation, bill-payment, transaction-inquiry
- Related: ◐ no `ON SIZE ERROR`; bucket naming vs card-industry usage ○ (Q-003).

### BR-045 - Reason 109 on account REWRITE failure is recorded but has no effect (BR-TRP-14)
- Statement: If the account `REWRITE` raises `INVALID KEY`, the program sets `WS-VALIDATION-FAIL-REASON = 109` and `WS-VALIDATION-FAIL-REASON-DESC = 'ACCOUNT RECORD NOT FOUND'` (same text as reason 101) and continues: no reject record is written, no abend occurs, the category balance has already been updated, and the transaction is still written to the transaction master. Reason 109 never appears in `AWS.M2.CARDDEMO.DALYREJS(+1)` and does not affect `WS-REJECT-COUNT` or the return code.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:554-559] [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:208-216]
- Units affected: transaction-posting
- Related: Q-005. ◐ `ACCTFILE-STATUS` not tested after the REWRITE either.

### BR-046 - Transaction-master WRITE; any non-'00' status abends (BR-TRP-15)
- Statement: `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (key `FD-TRANS-ID PIC X(16)` = `TRAN-ID`). If `TRANFILE-STATUS` is not `'00'` the program displays `'ERROR WRITING TO TRANSACTION FILE'`, the status, and abends. There is no duplicate-key handling: a duplicate `TRAN-ID` terminates the run after the category balance and the account have already been updated for that transaction.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:562-579] [app/cbl/CBTRN02C.cbl:34-38] [app/cbl/CBTRN02C.cbl:71-74] [app/jcl/POSTTRAN.jcl:28-29]
- Units affected: transaction-posting, transaction-inquiry, reporting
- Related: ◐ duplicate key yields VSAM status `'22'`; Q-007.

### BR-047 - File open modes; the transaction master is opened OUTPUT (load mode) (BR-TRP-16)
- Statement: CBTRN02C opens `DALYTRAN-FILE` INPUT, `TRANSACT-FILE` OUTPUT, `XREF-FILE` INPUT, `DALYREJS-FILE` OUTPUT, `ACCOUNT-FILE` I-O, `TCATBAL-FILE` I-O, in that order, before reading any transaction; any open with a status other than `'00'` abends. Opening the KSDS `OUTPUT` means the daily run writes the master in load mode rather than extending an existing populated cluster, even though the job comment says "update transaction master vsam".
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:236-343] [app/cbl/CBTRN02C.cbl:256] [app/cbl/CBTRN02C.cbl:195-200] [app/jcl/POSTTRAN.jcl:19-21] [app/jcl/POSTTRAN.jcl:28-29]
- Units affected: transaction-posting, transaction-inquiry, reporting, batch-orchestration
- Related: cluster defined without `REUSE` [app/jcl/TRANFILE.jcl:49-58]; ◐ `OPEN OUTPUT` on a non-empty non-REUSE KSDS fails; intent ○ (Q-001, Q-002).

### BR-048 - Return code: 4 when at least one reject, else 0 (BR-TRP-17)
- Statement: At end of file the program displays `'TRANSACTIONS PROCESSED :' WS-TRANSACTION-COUNT` and `'TRANSACTIONS REJECTED  :' WS-REJECT-COUNT`; `IF WS-REJECT-COUNT > 0` it sets `RETURN-CODE = 4`, otherwise the return code is left at 0. Reason 109 events (BR-045) do not count as rejects.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:227-232] [app/cbl/CBTRN02C.cbl:206] [app/cbl/CBTRN02C.cbl:214]
- Units affected: transaction-posting, batch-orchestration
- Related: whether RC=4 is monitored ○ (Q-014).

### BR-049 - Abend policy: any unexpected file status ends the run with user abend 999 (BR-TRP-18)
- Statement: Every OPEN, CLOSE, sequential READ (other than EOF), category-balance READ (other than `'00'`/`'23'`), WRITE and REWRITE (except the account REWRITE, BR-045) that returns a status other than `'00'` displays a file-specific `'ERROR ...'` message, then `'FILE STATUS IS: NNNN'`, then `'ABENDING PROGRAM'`, and calls `CEE3ABD` with `ABCODE = 999`, `TIMING = 0` (user abend U0999). Processing stops at the current transaction.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:707-711] [app/cbl/CBTRN02C.cbl:714-727] [app/cbl/CBTRN02C.cbl:236-343] [app/cbl/CBTRN02C.cbl:481-493] [app/cbl/CBTRN02C.cbl:582-690]
- Units affected: transaction-posting, batch-orchestration
- Related: `9300-DALYREJS-CLOSE` moves `XREFFILE-STATUS` on failure (copy-paste defect) [app/cbl/CBTRN02C.cbl:637-653]; no restart (Q-006).

### BR-050 - End-of-file detection on the daily file (BR-TRP-19)
- Statement: `READ DALYTRAN-FILE INTO DALYTRAN-RECORD`: status `'00'` -> process; status `'10'` -> `END-OF-FILE = 'Y'` and the main loop terminates without processing a record; any other status -> `'ERROR READING DALYTRAN FILE'` and abend. The main loop guards the per-record processing with `IF END-OF-FILE = 'N'`, so no stale record is processed at EOF.
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:345-369] [app/cbl/CBTRN02C.cbl:202-219] [app/cbl/CBTRN02C.cbl:146]
- Units affected: transaction-posting
- Related: an empty daily file yields counts 0/0 and RC=0 (BR-048).

### BR-051 - POSTTRAN is a single-step job binding exactly six datasets (BR-TRP-20) (descriptive - shared kernel)
- Statement: `POSTTRAN` runs one step `STEP15 EXEC PGM=CBTRN02C` with DD `TRANFILE` = `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`, `DALYTRAN` = `AWS.M2.CARDDEMO.DALYTRAN.PS`, `XREFFILE` = `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, `DALYREJS` = `AWS.M2.CARDDEMO.DALYREJS(+1)`, `ACCTFILE` = `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, `TCATBALF` = `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`; all `DISP=SHR` except the new rejects generation. No PARM is passed. The job contains no SORT, IDCAMS or CICS close/open step.
- Confidence: ●
- Anchors: [app/jcl/POSTTRAN.jcl:23-42] [app/cbl/CBTRN02C.cbl:193] [app/jcl/POSTTRAN.jcl:1-45]
- Units affected: transaction-posting, batch-orchestration
- Related: CICS close/open done by separate jobs `CLOSEFIL`/`OPENFIL` (◐); `TCATBALF` not among the CICS files they handle (Q-012); producer of `DALYTRAN.PS` ○ (Q-013).

### BR-052 - Attributes deliberately NOT validated (accepted as-is) (BR-TRP-21)
- Statement: A transaction is accepted regardless of: `ACCT-ACTIVE-STATUS PIC X(01)` (never referenced - an inactive/closed account posts normally); card status or card expiry (card master not opened); `DALYTRAN-TYPE-CD PIC X(02)` and `DALYTRAN-CAT-CD PIC 9(04)` (no reference-file lookup - unknown codes post and create a new category-balance row, BR-042); the sign or magnitude of `DALYTRAN-AMT`; `DALYTRAN-PROC-TS`; duplicate `DALYTRAN-ID` within the input (only detected at WRITE time, BR-046).
- Confidence: ●
- Anchors: [app/cbl/CBTRN02C.cbl:370-422] [app/cpy/CVACT01Y.cpy:6] [app/cbl/CBTRN02C.cbl:28-61] [app/cpy/CVTRA06Y.cpy:6-7]
- Units affected: transaction-posting, account-management, card-management, transaction-type-reference
- Related: Q-008, Q-016.

### BR-053 - COMBTRAN: merge backup and system-generated transactions sorted on TRAN-ID, then load the master (BR-TRP-22)
- Statement: `STEP05R EXEC PGM=SORT` concatenates `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` and `AWS.M2.CARDDEMO.SYSTRAN(0)` as `SORTIN`, with `SYMNAMES` `TRAN-ID,1,16,CH` and `SORT FIELDS=(TRAN-ID,A)`, writing `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` with `DCB=(*.SORTIN)`. `STEP10 EXEC PGM=IDCAMS` then `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` loads that combined file into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`. No de-duplication option is coded in the SORT.
- Confidence: ●
- Anchors: [app/jcl/COMBTRAN.jcl:22-37] [app/jcl/COMBTRAN.jcl:41-49]
- Units affected: transaction-posting, interest-calculation, batch-orchestration
- Related: ◐ REPRO rejects duplicate keys; how duplicates across BKUP, SYSTRAN and the daily load are avoided ○ (Q-002, Q-007).

### BR-054 - TRANFILE: full redefinition and seeding of the transaction master, with CICS close/open around it (BR-TRP-23)
- Statement: Steps in order: (1) `CLCIFIL EXEC PGM=SDSF` issues `/F CICSAWSA,'CEMT SET FIL(TRANSACT ) CLO'` and `/F CICSAWSA,'CEMT SET FIL(CXACAIX ) CLO'`; (2) `STEP05 IDCAMS` `DELETE ... TRANSACT.VSAM.KSDS CLUSTER` and `DELETE ... TRANSACT.VSAM.AIX ALTERNATEINDEX`, each followed by `IF MAXCC LE 08 THEN SET MAXCC = 0`; (3) `STEP10 IDCAMS DEFINE CLUSTER` `KEYS(16 0) RECORDSIZE(350 350) SHAREOPTIONS(2 3) ERASE INDEXED`, no `REUSE`; (4) `STEP15 IDCAMS REPRO` from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` into the KSDS; (5) `STEP20 DEFINE ALTERNATEINDEX ... KEYS(26 304) NONUNIQUEKEY UPGRADE`; (6) `STEP25 DEFINE PATH`; (7) `STEP30 BLDINDEX`; (8) `OPCIFIL EXEC PGM=SDSF` reopens `TRANSACT` and `CXACAIX` with `CEMT SET FIL(...) OPE`.
- Confidence: ●
- Anchors: [app/jcl/TRANFILE.jcl:22-28] [app/jcl/TRANFILE.jcl:32-41] [app/jcl/TRANFILE.jcl:46-62] [app/jcl/TRANFILE.jcl:67-75] [app/jcl/TRANFILE.jcl:79-92] [app/jcl/TRANFILE.jcl:96-102] [app/jcl/TRANFILE.jcl:106-112] [app/jcl/TRANFILE.jcl:116-122]
- Units affected: transaction-posting, transaction-inquiry, batch-orchestration
- Related: seed from a "daily transaction INIT" dataset ○ (Q-013); ◐ `UPGRADE` means every WRITE by CBTRN02C also maintains the AIX.

### BR-055 - TRANIDX: rebuild only the alternate index on the processing timestamp (BR-TRP-24)
- Statement: `TRANIDX` runs the same three IDCAMS steps as TRANFILE steps 5-7 (`STEP20 DEFINE ALTERNATEINDEX ... KEYS(26 304) NONUNIQUEKEY UPGRADE`, `STEP25 DEFINE PATH`, `STEP30 BLDINDEX`) without touching the base cluster, CICS, or the data. Key offset 304 length 26 is exactly `TRAN-PROC-TS PIC X(26)`, so the AIX orders transactions by processing timestamp and admits duplicates.
- Confidence: ●
- Anchors: [app/jcl/TRANIDX.jcl:22-35] [app/jcl/TRANIDX.jcl:39-45] [app/jcl/TRANIDX.jcl:49-55] [app/cpy/CVTRA05Y.cpy:5-17]
- Units affected: transaction-posting, transaction-inquiry, reporting
- Related: ◐ no DELETE precedes the DEFINE, so the job fails if the AIX already exists; position relative to POSTTRAN/COMBTRAN ○ (Q-002).

### BR-056 - Reject generations: GDG with 5-generation retention, one new generation per run (BR-TRP-25)
- Statement: The GDG base `AWS.M2.CARDDEMO.DALYREJS` is defined `LIMIT(5) SCRATCH`. Each POSTTRAN execution allocates `AWS.M2.CARDDEMO.DALYREJS(+1)` with `DISP=(NEW,CATLG,DELETE)` (kept on success, deleted on abend), so at most five reject generations are retained and the oldest is scratched when a sixth is catalogued. A run with zero rejects still creates an empty generation.
- Confidence: ●
- Anchors: [app/jcl/DALYREJS.jcl:21-28] [app/jcl/POSTTRAN.jcl:34-38] [app/cbl/CBTRN02C.cbl:291-307]
- Units affected: transaction-posting, batch-orchestration
- Related: copy-paste job comment [app/jcl/DALYREJS.jcl:18-20]; retention adequacy ○ (Q-014).

### BR-057 - CBTRN01C performs lookups and displays only; it posts nothing (BR-TRP-26)
- Statement: CBTRN01C opens all six of its files (`DALYTRAN`, `CUSTFILE`, `XREFFILE`, `CARDFILE`, `ACCTFILE`, `TRANFILE`) `INPUT`, echoes every daily record with `DISPLAY DALYTRAN-RECORD`, looks up the card in XREF (`INVALID KEY` -> `'INVALID CARD NUMBER FOR XREF'`, status 4) then the account (`'INVALID ACCOUNT NUMBER FOUND'`, status 4), and displays `'CARD NUMBER ' DALYTRAN-CARD-NUM ' COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-' DALYTRAN-ID` or `'ACCOUNT ' ACCT-ID ' NOT FOUND'`. It contains no WRITE/REWRITE/DELETE, never sets `RETURN-CODE`, and no JCL or scheduler entry under `app/` invokes it. Because the lookups sit outside the inner `IF END-OF-DAILY-TRANS-FILE = 'N'`, the EOF iteration repeats the lookups once on the previous record's content.
- Confidence: ●
- Anchors: [app/cbl/CBTRN01C.cbl:155-197] [app/cbl/CBTRN01C.cbl:227-250] [app/cbl/CBTRN01C.cbl:254-345]
- Units affected: transaction-posting
- Related: status ○ (Q-011); close-message defect [app/cbl/CBTRN01C.cbl:361-376]; "no invoking JCL" rests on an inventory search (◐).

---

## 3. Unit authentication-and-session (BR-058..BR-083, program COSGN00C, transaction CC00, job DUSRSECJ)

### BR-058 - First entry shows a blank sign-on screen with the cursor on User ID (BR-AUT-01)
- Statement: When `COSGN00C` is entered with no commarea (`EIBCALEN = 0`), it clears the symbolic map (`MOVE LOW-VALUES TO COSGN0AO`), places the cursor on the user-id field (`MOVE -1 TO USERIDL OF COSGN0AI`), sends map `COSGN0A` of mapset `COSGN00` with `ERASE CURSOR`, and returns to CICS with `TRANSID('CC00')`. No credential check and no file access occur on this leg.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:80-83] [app/cbl/COSGN00C.cbl:145-157] [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COSGN00C.cbl:36-37]
- Units affected: authentication-and-session, menu-navigation, user-administration
- Related: the commarea returned on this first `RETURN` has no `VALUE` clauses and is never `INITIALIZE`d, so its content is undefined [app/cpy/COCOM01Y.cpy:19-44].

### BR-059 - Only ENTER and PF3 are accepted on the sign-on screen (BR-AUT-02)
- Statement: On re-entry (`EIBCALEN > 0`) the program dispatches solely on `EIBAID`: `DFHENTER` runs the credential check, `DFHPF3` exits (BR-060), and any other attention key sets `WS-ERR-FLG = 'Y'`, puts `CCDA-MSG-INVALID-KEY` = `'Invalid key pressed. Please see below...'` in the message line and re-sends the sign-on screen. The screen footer documents exactly these two keys: `'ENTER=Sign-on  F3=Exit'`.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:85-95] [app/cpy/CSMSG01Y.cpy:20-21] [app/bms/COSGN00.bms:201-205]
- Units affected: authentication-and-session
- Related: ◐ on the invalid-key path the map is sent without clearing; `CC00` is `STORAGECLEAR(NO)` [app/csd/CARDDEMO.CSD:378-380].

### BR-060 - PF3 on the sign-on screen ends the conversation with a plain-text thank-you (BR-AUT-03)
- Statement: Pressing PF3 on the sign-on screen sends `CCDA-MSG-THANK-YOU` = `'Thank you for using CardDemo application...'` as unformatted text (`EXEC CICS SEND TEXT ... ERASE FREEKB`) and issues `EXEC CICS RETURN` with no `TRANSID` and no `COMMAREA`: the pseudo-conversation ends. No sign-off side effect (audit, CICS `SIGNOFF`) is performed.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:88-90] [app/cbl/COSGN00C.cbl:162-172] [app/cpy/CSMSG01Y.cpy:18-19]
- Units affected: authentication-and-session
- Related: asymmetric with the menus, whose PF3 restarts the sign-on screen (BR-075).

### BR-061 - A blank User ID is rejected before anything else is checked (BR-AUT-04)
- Statement: After `RECEIVE MAP('COSGN0A')`, if `USERIDI OF COSGN0AI` is `SPACES OR LOW-VALUES` the attempt is rejected with `'Please enter User ID ...'`, the cursor is placed on the user-id field, `WS-ERR-FLG` is set to `'Y'`, the screen is re-sent and the `USRSEC` file is not read. The user-id test is the first `WHEN` of an `EVALUATE TRUE`, so a blank id and a blank password together produce only the user-id message.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:110-122] [app/cbl/COSGN00C.cbl:138-140]
- Units affected: authentication-and-session
- Related: the `RESP` of the `RECEIVE MAP` is never tested; the upper-cased input is still moved to `CDEMO-USER-ID` (BR-070).

### BR-062 - A blank password is rejected with its own message (BR-AUT-05)
- Statement: If the user id is present but `PASSWDI OF COSGN0AI` is `SPACES OR LOW-VALUES`, the attempt is rejected with `'Please enter Password ...'`, the cursor is placed on the password field, `WS-ERR-FLG` is set to `'Y'`, the screen is re-sent and `USRSEC` is not read.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:123-127] [app/cbl/COSGN00C.cbl:138-140]
- Units affected: authentication-and-session
- Related: ◐ the `PASSWD` map field is `ATTRB=(DRK,FSET,UNPROT)` with `INITIAL='________'` [app/bms/COSGN00.bms:175-180]; the branch may be unreachable on a real terminal.

### BR-063 - User ID and password are folded to upper case before use (BR-AUT-06)
- Statement: Both `USERIDI` and `PASSWDI` are passed through `FUNCTION UPPER-CASE` before the file lookup and the password comparison. Consequently the user id lookup and the password check are case-insensitive: `password`, `Password` and `PASSWORD` are all accepted for a stored `PASSWORD`.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:132-136] [app/cbl/COSGN00C.cbl:223]
- Units affected: authentication-and-session, user-administration (◐ a password stored with lower-case letters can never match)
- Related: anomaly candidate: case-folding reduces the effective password space.

### BR-064 - The user is looked up by an exact 8-byte key on CICS file USRSEC (BR-AUT-07)
- Statement: The credential record is fetched with `EXEC CICS READ DATASET('USRSEC  ') INTO(SEC-USER-DATA) RIDFLD(WS-USER-ID) KEYLENGTH(8)`: a full-key equal read (no `GENERIC`, no `GTEQ`, no `UPDATE`) using the upper-cased user id space-padded to `PIC X(08)`. A shorter id such as `admin1` becomes `'ADMIN1  '` and does not match `'ADMIN001'`. The CICS file `USRSEC` is the KSDS `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` with `KEYS(8,0)`.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:45-46] [app/cbl/COSGN00C.cbl:209-219] [app/csd/CARDDEMO.CSD:88-89] [app/jcl/DUSRSECJ.jcl:64-65]
- Units affected: authentication-and-session, user-administration
- Related: user id and password capped at 8 characters by the map [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180].

### BR-065 - Unknown user id: "User not found" (BR-AUT-08)
- Statement: When the `READ` returns `RESP = 13` (NOTFND), the attempt is rejected with `'User not found. Try again ...'`, `WS-ERR-FLG = 'Y'`, the cursor is placed on the user-id field and the sign-on screen is re-sent. The response is tested as the raw numeric `13`, not `DFHRESP(NOTFND)`.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:221] [app/cbl/COSGN00C.cbl:247-251]
- Units affected: authentication-and-session
- Related: anomaly candidate: user enumeration (distinct from the wrong-password message, BR-067).

### BR-066 - Any other file error: "Unable to verify the User" (BR-AUT-09)
- Statement: When the `READ` returns any `RESP` other than `0` or `13` (file closed, disabled, I/O error, ...), the attempt is rejected with `'Unable to verify the User ...'`, `WS-ERR-FLG = 'Y'`, cursor on the user-id field, screen re-sent. `WS-REAS-CD` (RESP2) is captured but never examined or displayed.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:252-256] [app/cbl/COSGN00C.cbl:43-44]
- Units affected: authentication-and-session, transaction-posting (◐ the batch chain closes `USRSEC` via `CLOSEFIL` and reopens it via `OPENFIL`; while closed every sign-on lands here) [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30]

### BR-067 - Password check is a plaintext 8-byte equality; mismatch yields "Wrong Password" (BR-AUT-10)
- Statement: When the user record is found (`RESP = 0`), the sign-on succeeds if and only if `SEC-USR-PWD = WS-USER-PWD`, a byte-for-byte comparison of the stored `PIC X(08)` clear-text password with the upper-cased, space-padded input. On mismatch the message `'Wrong Password. Try again ...'` is shown, the cursor is placed on the password field and the screen is re-sent. Example: stored `PASSWORD`, typed `passwor` -> `'PASSWOR '` differs -> rejected.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:221-223] [app/cbl/COSGN00C.cbl:241-246] [app/cpy/CSUSR01Y.cpy:21]
- Units affected: authentication-and-session, user-administration
- Related: anomaly candidate: clear-text storage and comparison. No CICS `SIGNON`, `VERIFY PASSWORD` or ESM call in the program [app/cbl/COSGN00C.cbl:72-257]. Only error branch that does not set `WS-ERR-FLG` (no functional consequence).

### BR-068 - Successful sign-on writes the session context into the commarea (BR-AUT-11)
- Statement: On a password match the program fills exactly five commarea fields before transferring control: `CDEMO-FROM-TRANID <- 'CC00'`, `CDEMO-FROM-PROGRAM <- 'COSGN00C'`, `CDEMO-USER-ID <- WS-USER-ID`, `CDEMO-USER-TYPE <- SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT <- ZEROS` (= `CDEMO-PGM-ENTER`). `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM` and every field outside `CDEMO-GENERAL-INFO` are left untouched.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:224-228] [app/cpy/COCOM01Y.cpy:20-31] [app/cpy/COCOM01Y.cpy:32-44]
- Units affected: authentication-and-session, menu-navigation, user-administration
- Related: the untouched fields carry undefined working-storage content on the XCTL (BR-074).

### BR-069 - Routing after sign-on: type 'A' goes to the admin menu, everything else to the user menu (BR-AUT-12)
- Statement: After the commarea is populated, `IF CDEMO-USRTYP-ADMIN` (`CDEMO-USER-TYPE = 'A'`) the program issues `EXEC CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)`; otherwise it issues `EXEC CICS XCTL PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)`. The `ELSE` branch takes every non-`'A'` value - `'U'`, blank, or any other character - to the standard user menu; `CDEMO-USRTYP-USER` is never tested and no value is rejected.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:26-28]
- Units affected: authentication-and-session, menu-navigation, user-administration
- Related: anomaly candidate: unknown or blank user types silently receive standard-user access. ◐ `XCTL` without `LENGTH` defaults to the full commarea.

### BR-070 - The attempted user id is stored in the commarea before authentication succeeds (BR-AUT-13)
- Statement: The upper-cased user id is moved to `CDEMO-USER-ID` at lines 132-134, before the file read and regardless of the outcome. After a rejected ENTER the commarea returned to CICS with `TRANSID('CC00')` therefore carries the attempted id in `CDEMO-USER-ID`, while `CDEMO-USER-TYPE` remains whatever working storage held.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:132-134] [app/cbl/COSGN00C.cbl:98-102]
- Units affected: authentication-and-session
- Related: anomaly candidate (hygiene); no downstream consumer found.

### BR-071 - Every rejection re-displays the full sign-on screen with the message in red and the cursor on the offending field (BR-AUT-14)
- Statement: All error paths go through `SEND-SIGNON-SCREEN`: the header is re-populated (BR-072), `WS-MESSAGE PIC X(80)` is moved to `ERRMSGO PIC X(78)` (row 23, `ATTRB=(ASKIP,BRT,FSET) COLOR=RED`), and the whole map is sent with `ERASE CURSOR` (no `DATAONLY`), so the cursor lands on the field whose `<field>L` was set to `-1`. The mapset is defined `CTRL=(ALARM,FREEKB)`.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:145-157] [app/cbl/COSGN00C.cbl:38] [app/cpy-bms/COSGN00.CPY:152] [app/bms/COSGN00.bms:197-200] [app/bms/COSGN00.bms:19-25]
- Units affected: authentication-and-session
- Related: ◐ because `COSGN0AO REDEFINES COSGN0AI`, an error re-display sends back the received `PASSWDI` bytes into the dark field.

### BR-072 - Every screen send stamps the header with date, time, transaction, program, region (BR-AUT-15)
- Statement: `POPULATE-HEADER-INFO` runs before each `SEND MAP` and fills `TITLE01O`, `TITLE02O`, `TRNNAMEO <- 'CC00'`, `PGMNAMEO <- 'COSGN00C'`, `CURDATEO <- WS-CURDATE-MM-DD-YY` (`mm/dd/yy`), `CURTIMEO <- WS-CURTIME-HH-MM-SS` (`HH:MM:SS`), `APPLIDO <- EXEC CICS ASSIGN APPLID`, `SYSIDO <- EXEC CICS ASSIGN SYSID`. Example: `CURRENT-DATE` = `20260920142530...` -> `CURDATEO = '09/20/26'`, `CURTIMEO = '14:25:30'`.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:177-204] [app/cpy/CSDAT01Y.cpy:17-41] [app/cpy/COTTL01Y.cpy:17-22]
- Units affected: authentication-and-session
- Related: display-only; no last-logon stamp (BR-073).

### BR-073 - Sign-on has no persisted side effect: no lockout, no attempt counter, no audit, no last-logon (BR-AUT-16)
- Statement: The only I/O of the sign-on is the non-`UPDATE` `READ` of `USRSEC`. There is no `WRITE`/`REWRITE`, no `WRITEQ TS/TD`, no journal, no `SYNCPOINT`, no failed-attempt counter and no lockout: the N-th failed attempt is treated exactly like the first, and a correct password is accepted regardless of how many failures preceded it. The user record has no field to hold such state (`SEC-USR-FILLER PIC X(23)` is the only spare space).
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:72-257] [app/cbl/COSGN00C.cbl:209-219] [app/cpy/CSUSR01Y.cpy:17-23]
- Units affected: authentication-and-session
- Related: anomaly candidate: no brute-force protection and no authentication audit trail.

### BR-074 - The inbound commarea is never read; EIBCALEN is only a "not first time" flag (BR-AUT-17)
- Statement: `DFHCOMMAREA`/`LK-COMMAREA` (`PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`) are declared but never referenced in the PROCEDURE DIVISION; `EIBCALEN` is tested only for `= 0`. Nothing a caller places in the commarea passed to `COSGN00C` influences the sign-on or survives into the commarea handed to the menus.
- Confidence: ●
- Anchors: [app/cbl/COSGN00C.cbl:64-67] [app/cbl/COSGN00C.cbl:80] [app/cbl/COSGN00C.cbl:72-257]
- Units affected: authentication-and-session, user-administration (`COUSR01C.RETURN-TO-PREV-SCREEN` XCTLs to `CDEMO-TO-PROGRAM`, default `'COSGN00C'`, WITH a commarea [app/cbl/COUSR01C.cbl:165-178] - ◐ reachability)
- Related: contrast the menus, which do `MOVE DFHCOMMAREA(1:EIBCALEN) TO CARDDEMO-COMMAREA` [app/cbl/COMEN01C.cbl:86] [app/cbl/COADM01C.cbl:90].

### BR-075 - Sign-off is "transfer to COSGN00C without a commarea" (BR-AUT-18)
- Statement: The application's sign-off is PF3 on a menu: `COMEN01C` and `COADM01C` set `CDEMO-TO-PROGRAM = 'COSGN00C'` and perform `RETURN-TO-SIGNON-SCREEN`, which defaults `CDEMO-TO-PROGRAM` to `'COSGN00C'` when `LOW-VALUES OR SPACES` and issues `EXEC CICS XCTL PROGRAM(CDEMO-TO-PROGRAM)` with NO `COMMAREA`. `COSGN00C` then sees `EIBCALEN = 0` and shows the blank sign-on screen (BR-058). Nothing is written or invalidated server-side.
- Confidence: ●
- Anchors: [app/cbl/COMEN01C.cbl:96-98] [app/cbl/COMEN01C.cbl:196-203] [app/cbl/COADM01C.cbl:100-102] [app/cbl/COADM01C.cbl:163-170] [app/cbl/COSGN00C.cbl:80-83]
- Units affected: authentication-and-session, menu-navigation, user-administration
- Related: a menu started without a commarea takes the same path [app/cbl/COMEN01C.cbl:82-84] [app/cbl/COADM01C.cbl:86-88]. Menus are out-of-scope units; only these spans were read.

### BR-076 - A non-empty commarea is the only proof of sign-on the menus require (BR-AUT-19)
- Statement: On entry, `COMEN01C` and `COADM01C` test only `IF EIBCALEN = 0` (-> `MOVE 'COSGN00C' TO CDEMO-FROM-PROGRAM`, `PERFORM RETURN-TO-SIGNON-SCREEN`); otherwise they copy `DFHCOMMAREA(1:EIBCALEN)` into `CARDDEMO-COMMAREA` and proceed. Neither `CDEMO-USER-ID` nor `CDEMO-USER-TYPE` is checked for being non-blank or for matching a `USRSEC` record. The CICS transaction `CC00` is defined `RESSEC(NO) CMDSEC(NO)`.
- Confidence: ●
- Anchors: [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94] [app/csd/CARDDEMO.CSD:378-385]
- Units affected: authentication-and-session, menu-navigation, user-administration
- Related: code facts ●; ◐ the security consequence (a menu transaction started directly with a crafted commarea is accepted). See `permissions.md`.

### BR-077 - Privilege is fixed at sign-on and trusted for the rest of the pseudo-conversation (BR-AUT-20)
- Statement: `CDEMO-USER-TYPE` is written once, by `COSGN00C` from `SEC-USR-TYPE` (BR-068), and carried unchanged by every subsequent `XCTL ... COMMAREA(CARDDEMO-COMMAREA)`. The downstream statements that would re-derive it are commented out: `*              MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` in `COMEN01C` and `*    MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` in `COUSR01C`. A change of a user's type (or deletion of the user) in `USRSEC` therefore takes effect only at the user's next sign-on.
- Confidence: ◐
- Anchors: [app/cbl/COSGN00C.cbl:227] [app/cbl/COMEN01C.cbl:181-182] [app/cbl/COUSR01C.cbl:172-173]
- Units affected: authentication-and-session, menu-navigation, user-administration
- Related: the two commented-out lines are ●; the generalisation rests on targeted spans of two out-of-scope programs, hence ◐.

### BR-078 - Commarea layout COCOM01Y is the shared session record; CDEMO-PGM-CONTEXT distinguishes first entry from re-entry (BR-AUT-21) (descriptive - shared kernel)
- Statement: `CARDDEMO-COMMAREA` is: `CDEMO-GENERAL-INFO` (`CDEMO-FROM-TRANID X(04)`, `CDEMO-FROM-PROGRAM X(08)`, `CDEMO-TO-TRANID X(04)`, `CDEMO-TO-PROGRAM X(08)`, `CDEMO-USER-ID X(08)`, `CDEMO-USER-TYPE X(01)`, `CDEMO-PGM-CONTEXT 9(01)`), `CDEMO-CUSTOMER-INFO` (`CDEMO-CUST-ID 9(09)`, `CDEMO-CUST-FNAME/MNAME/LNAME X(25)`), `CDEMO-ACCOUNT-INFO` (`CDEMO-ACCT-ID 9(11)`, `CDEMO-ACCT-STATUS X(01)`), `CDEMO-CARD-INFO` (`CDEMO-CARD-NUM 9(16)`), `CDEMO-MORE-INFO` (`CDEMO-LAST-MAP X(7)`, `CDEMO-LAST-MAPSET X(7)`). `CDEMO-PGM-CONTEXT` has `88 CDEMO-PGM-ENTER VALUE 0` and `88 CDEMO-PGM-REENTER VALUE 1`; a program receiving `0` treats the call as a first entry, `1` as a re-entry. `COSGN00C` hands `0` to the menus.
- Confidence: ●
- Anchors: [app/cpy/COCOM01Y.cpy:19-44] [app/cbl/COSGN00C.cbl:228] [app/cbl/COMEN01C.cbl:86-90] [app/cbl/COADM01C.cbl:90-94]
- Units affected: authentication-and-session, menu-navigation, user-administration, every online unit that copies `COCOM01Y`
- Related: no `VALUE` clauses; initial content is the caller's responsibility.

### BR-079 - User-type domain: 'A' = administrator, 'U' = standard user; the domain lives on the commarea, not on the record (BR-AUT-22) (descriptive - shared kernel)
- Statement: The only declared user-type values are the level-88s on the commarea mirror: `88 CDEMO-USRTYP-ADMIN VALUE 'A'` and `88 CDEMO-USRTYP-USER VALUE 'U'`. The stored field `SEC-USR-TYPE PIC X(01)` in `CSUSR01Y` carries no level-88 and no validation in this unit; the seed data uses exactly `A` (ADMIN001-ADMIN005) and `U` (USER0001-USER0005). Behaviourally, `'A'` selects `COADM01C` and any other value selects `COMEN01C` (BR-069).
- Confidence: ●
- Anchors: [app/cpy/COCOM01Y.cpy:26-28] [app/cpy/CSUSR01Y.cpy:22] [app/jcl/DUSRSECJ.jcl:35-44]
- Units affected: authentication-and-session, user-administration, menu-navigation
- Related: unit questions.md: are 'A' and 'U' the only legal types, and should an unknown or blank type be rejected at sign-on.

### BR-080 - User security record layout (CSUSR01Y) is the credential store schema (BR-AUT-23) (descriptive - shared kernel)
- Statement: A `USRSEC` record is the 80-byte `SEC-USER-DATA`: `SEC-USR-ID PIC X(08)` (key), `SEC-USR-FNAME PIC X(20)`, `SEC-USR-LNAME PIC X(20)`, `SEC-USR-PWD PIC X(08)` (clear text), `SEC-USR-TYPE PIC X(01)`, `SEC-USR-FILLER PIC X(23)`. The VSAM cluster is defined `KEYS(8,0) RECORDSIZE(80,80)`, matching the layout exactly. Sign-on reads `SEC-USR-PWD` and `SEC-USR-TYPE` only.
- Confidence: ●
- Anchors: [app/cpy/CSUSR01Y.cpy:17-23] [app/jcl/DUSRSECJ.jcl:64-66] [app/cbl/COSGN00C.cbl:223] [app/cbl/COSGN00C.cbl:227]
- Units affected: authentication-and-session, user-administration
- Related: seed example `ADMIN001MARGARET            GOLD                PASSWORDA` [app/jcl/DUSRSECJ.jcl:35].

### BR-081 - The application is the sole authenticator: no CICS/ESM sign-on is involved (BR-AUT-24)
- Statement: Transaction `CC00` is defined `RESSEC(NO) CMDSEC(NO)`, and `COSGN00C` contains no `EXEC CICS SIGNON`, `SIGNOFF`, `VERIFY PASSWORD` or `QUERY SECURITY`. Authentication is entirely the VSAM record comparison of BR-064/BR-067, and the resulting identity exists only in the commarea (BR-068), not as a CICS user id on the terminal.
- Confidence: ●
- Anchors: [app/csd/CARDDEMO.CSD:378-385] [app/cbl/COSGN00C.cbl:72-257]
- Units affected: authentication-and-session, menu-navigation, user-administration
- Related: `CONFDATA(NO)`, `TRACE(YES)`, `DUMP(YES)`, program `CEDF(YES)` [app/csd/CARDDEMO.CSD:249-253]; ◐ the received clear-text password is not marked confidential for trace/dump/EDF.

### BR-082 - DUSRSECJ seeds exactly ten users: five administrators and five standard users, all with password PASSWORD (BR-AUT-25)
- Statement: `STEP01` (`IEBGENER`) writes the in-stream records `ADMIN001`..`ADMIN005` with `SEC-USR-TYPE = 'A'` and `USER0001`..`USER0005` with `SEC-USR-TYPE = 'U'`, every one with `SEC-USR-PWD = 'PASSWORD'`, into `AWS.M2.CARDDEMO.USRSEC.PS` (`LRECL=80,RECFM=FB`). With this seed, sign-on `ADMIN001`/`password` routes to `COADM01C` and `USER0001`/`password` routes to `COMEN01C` (BR-063, BR-069).
- Confidence: ●
- Anchors: [app/jcl/DUSRSECJ.jcl:32-52] [app/jcl/DUSRSECJ.jcl:35-44]
- Units affected: authentication-and-session, user-administration
- Related: anomaly candidate: clear-text credentials in JCL and a shared default password.

### BR-083 - Running DUSRSECJ resets the credential store to the seed (existing users are lost) (BR-AUT-26)
- Statement: `PREDEL` deletes the previous `AWS.M2.CARDDEMO.USRSEC.PS` (`DISP=(MOD,DELETE,DELETE)`); `STEP02` (`IDCAMS`) issues `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, `SET MAXCC = 0`, then `DEFINE CLUSTER (... KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192))`; `STEP03` `REPRO INFILE(IN) OUTFILE(OUT)` loads the PS into the KSDS. After the job the KSDS contains exactly the ten seed records; any user added online beforehand no longer exists.
- Confidence: ●
- Anchors: [app/jcl/DUSRSECJ.jcl:23-26] [app/jcl/DUSRSECJ.jcl:58-73] [app/jcl/DUSRSECJ.jcl:80-87] [app/jcl/DUSRSECJ.jcl:46-49]
- Units affected: authentication-and-session, user-administration
- Related: ◐ no CICS close/open step for `FILE(USRSEC)` and no scheduler entry under `app/`; one-time seed vs reset procedure ○.

---

## 4. Counts per unit

Counts below are of rules in this file (not of source artefacts).

| Unit | Rules | Range | ● | ◐ | ○ |
|---|---|---|---|---|---|
| interest-calculation | 31 | BR-001..BR-031 | 27 | 4 (BR-004, BR-012, BR-029, BR-030) | 0 |
| transaction-posting | 26 | BR-032..BR-057 | 26 | 0 | 0 |
| authentication-and-session | 26 | BR-058..BR-083 | 25 | 1 (BR-077) | 0 |
| Total | 83 | BR-001..BR-083 | 78 | 5 | 0 |

Gaps (○) are carried inside the rules' "Related" lines and in `retrospec/questions.md` (Q-001..Q-016) or the unit `questions.md` files; no rule was re-graded during the merge.

## 5. Rules by fragment (alias -> BR-NNN)

| Fragment alias | BR | Fragment alias | BR | Fragment alias | BR |
|---|---|---|---|---|---|
| BR-INT-01 | BR-001 | BR-TRP-01 | BR-032 | BR-AUT-01 | BR-058 |
| BR-INT-02 | BR-002 | BR-TRP-02 | BR-033 | BR-AUT-02 | BR-059 |
| BR-INT-03 | BR-003 | BR-TRP-03 | BR-034 | BR-AUT-03 | BR-060 |
| BR-INT-04 | BR-004 | BR-TRP-04 | BR-035 | BR-AUT-04 | BR-061 |
| BR-INT-05 | BR-005 | BR-TRP-05 | BR-036 | BR-AUT-05 | BR-062 |
| BR-INT-06 | BR-006 | BR-TRP-06 | BR-037 | BR-AUT-06 | BR-063 |
| BR-INT-07 | BR-007 | BR-TRP-07 | BR-038 | BR-AUT-07 | BR-064 |
| BR-INT-08 | BR-008 | BR-TRP-08 | BR-039 | BR-AUT-08 | BR-065 |
| BR-INT-09 | BR-009 | BR-TRP-09 | BR-040 | BR-AUT-09 | BR-066 |
| BR-INT-10 | BR-010 | BR-TRP-10 | BR-041 | BR-AUT-10 | BR-067 |
| BR-INT-11 | BR-011 | BR-TRP-11 | BR-042 | BR-AUT-11 | BR-068 |
| BR-INT-12 | BR-012 | BR-TRP-12 | BR-043 | BR-AUT-12 | BR-069 |
| BR-INT-13 | BR-013 | BR-TRP-13 | BR-044 | BR-AUT-13 | BR-070 |
| BR-INT-14 | BR-014 | BR-TRP-14 | BR-045 | BR-AUT-14 | BR-071 |
| BR-INT-15 | BR-015 | BR-TRP-15 | BR-046 | BR-AUT-15 | BR-072 |
| BR-INT-16 | BR-016 | BR-TRP-16 | BR-047 | BR-AUT-16 | BR-073 |
| BR-INT-17 | BR-017 | BR-TRP-17 | BR-048 | BR-AUT-17 | BR-074 |
| BR-INT-18 | BR-018 | BR-TRP-18 | BR-049 | BR-AUT-18 | BR-075 |
| BR-INT-19 | BR-019 | BR-TRP-19 | BR-050 | BR-AUT-19 | BR-076 |
| BR-INT-20 | BR-020 | BR-TRP-20 | BR-051 | BR-AUT-20 | BR-077 |
| BR-INT-21 | BR-021 | BR-TRP-21 | BR-052 | BR-AUT-21 | BR-078 |
| BR-INT-22 | BR-022 | BR-TRP-22 | BR-053 | BR-AUT-22 | BR-079 |
| BR-INT-23 | BR-023 | BR-TRP-23 | BR-054 | BR-AUT-23 | BR-080 |
| BR-INT-24 | BR-024 | BR-TRP-24 | BR-055 | BR-AUT-24 | BR-081 |
| BR-INT-25 | BR-025 | BR-TRP-25 | BR-056 | BR-AUT-25 | BR-082 |
| BR-INT-26 | BR-026 | BR-TRP-26 | BR-057 | BR-AUT-26 | BR-083 |
| BR-INT-27 | BR-027 | | | | |
| BR-INT-28 | BR-028 | | | | |
| BR-INT-29 | BR-029 | | | | |
| BR-INT-30 | BR-030 | | | | |
| BR-INT-31 | BR-031 | | | | |

Note: the brief's summary of the fragments quoted `BR-INT-01..24` and `BR-TRP-01..25`; the fragment files actually hold `BR-INT-01..31` and `BR-TRP-01..26`, and all of them are merged here.
