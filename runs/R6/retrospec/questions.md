# Open questions

Open questions collected during excavation. Each `○` GAP that only a domain
expert can resolve lives here; the verify phase (`/speckit.verify`) and the
human drive them toward `ANSWERED` / `INTEGRATED`. A question is closed by
writing an answer here — never by deleting it.

## Collection log
| When run | Phase | Unit | Added | Running total |
|---|---|---|---|---|
| - | excavate | interest-calculation | +13 | 13 |
| - | excavate | transaction-posting | +6 | 19 |
| - | excavate | authentication-and-session | +8 | 27 |
| - | excavate | authentication-and-session (re-excavation; supersedes Q-021/Q-023/Q-024/Q-025/Q-027, adds 3 new; Q-020/Q-022/Q-026 remain open) | +8 | 35 |

## Q-001 — What are the exact PIC / offsets of `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-GROUP-ID`? They live in copybook `CVACT01Y` (referenced by `COPY CVACT01Y` [app/cbl/CBACT04C.cbl:112]) which is not in this packet, so the write-back `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352] and the two zeroings [app/cbl/CBACT04C.cbl:353-354] cannot be type-checked here.
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:352-356], ○
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-002 — What does the program write into `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` — what are these "current cycle" fields, and why does an *interest* program reset both to zero?
- Status: OPEN
- Context: 
  [app/cbl/CBACT04C.cbl:353-354], ○
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-003 — What is the full layout/type of `TRAN-RECORD` and of the settlement-file `FD-TRANFILE-REC` (16 + 334 = 350 bytes, LRECL=350 [app/jcl/INTCALC.jcl:39])? The program sets `TRAN-ID`,`TRAN-TYPE-CD`, `TRAN-CAT-CD`,`TRAN-SOURCE`,`TRAN-DESC`,`TRAN-AMT`, `TRAN-CARD-NUM`, `TRAN-ORIG-TS`,`TRAN-PROC-TS` and merchant fields [app/cbl/CBACT04C.cbl:482-495] but the definitions are in non-packet copybook `CVTRA05Y` (`COPY CVTRA05Y` [app/cbl/CBACT04C.cbl:117]).
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:473-515], ○
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-004 — Does the interest formula `(TRAN-CAT-BAL * DIS-INT-RATE) / 1200` [app/cbl/CBACT04C.cbl:464-465] intend `DIS-INT-RATE` as an annual % (APR) with a flat 1/12 month accrual (÷1200 = ÷100÷12)? Confirm the business basis — is there no day-count (actual/360, actual/365) or grace-day adjustment anywhere?
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:464-465], ◐
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-005 — Is the missing `1400-COMPUTE-FEES` (body is only `* To be implemented` / `EXIT` [app/cbl/CBACT04C.cbl:518-520]) an acceptable known gap, or is fee posting expected elsewhere? The JCL header advertises "compute interest **and fees**" [app/jcl/INTCALC.jcl:20].
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:518-520], ○
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-006 — `'ZEROAPR'` appears only in the data table [app/data/ASCII/discgrp.txt:35-51] with every rate `00000`, but the program never builds a `'ZEROAPR'` key — is it a live group assigned to accounts (via `ACCT-GROUP-ID`) and therefore a zero-interest tier, or legacy/unused?
- Status: OPEN
- Context:  [app/data/ASCII/discgrp.txt:35-51], ○
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-007 — The `DEFAULT` fallback re-read at `1200-A` reads the DISCGRP file with NO explicit `KEY IS`, on a random file [app/cbl/CBACT04C.cbl:444-459]. For a random file a READ without a key reads by the last key; confirm the intent here is to re-read using the (now `'DEFAULT'`) key left in `FD-DIS-ACCT-GROUP-ID`, as opposed to a sequential next-record read.
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:436-459], ○
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-008 — Interest write-back uses `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352] and there is no reversal/compensation in this unit; is re-running with the same `PARM` (and the same `WS-TRANID-SUFFIX` reset to 0 [app/cbl/CBACT04C.cbl:173] producing the same `TRAN-ID` prefix [app/cbl/CBACT04C.cbl:476-480]) expected to double-accrue, or is a compensating post / balance reset expected to exist in another unit?
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:352, 476-480], ◐
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-009 — The per-group accumulation assumes the TCATBAL input is sorted by `TRANCAT-ACCT-ID` in input order [app/cbl/CBACT04C.cbl:194-220]; is that sort guaranteed upstream, and what happens (double post? missed post?) if it is not?
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:194], ◐
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-010 — `TRAN-AMT` is set to the per-category `WS-MONTHLY-INT` [app/cbl/CBACT04C.cbl:490] while the account master receives the per-account sum `WS-TOTAL-INT` [app/cbl/CBACT04C.cbl:352] — confirm the reconciliation contract between the settlement file (per-category) and the account master (per-account sum).
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:352, 490], ◐
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-011 — `1200-GET-INTEREST-RATE` gates with the literally malformed predicate `IF DISCGRP-STATUS = '00' OR '23'` [app/cbl/CBACT04C.cbl:422], which syntactically tests only `= '00'` (the `OR '23'` is a bare string, not a second comparison). Was the intent "OK on status `00` **or** `23`, else abend" [app/cbl/CBACT04C.cbl:422-435], and should this be corrected to `IF DISCGRP-STATUS = '00' OR DISCGRP-STATUS = '23'`? Under the language rules the bare `'23'` may make the condition always true, making the abend branch unreachable — is that the live behavior?
- Status: OPEN
- Context: 
  [app/cbl/CBACT04C.cbl:422-438], ◐
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-012 — Across [app/data/ASCII/discgrp.txt:1-17] the `DIS-ACCT-GROUP-ID` (positions 1-10, `PIC X(10)` [app/cpy/CVTRA02Y.cpy:6]) is the **single** constant value `A000000000`, while `DIS-TRAN-TYPE-CD` (positions 11-12) varies `01`…`07`. Is `A000000000` a real, meaningful disclosure-group id, or a shared placeholder — and, given only one group id is present, how is the per-account `ACCT-GROUP-ID` [app/cbl/CBACT04C.cbl:210] expected to map onto these rows (or the `'DEFAULT'` fallback)?
- Status: OPEN
- Context: 
  [app/data/ASCII/discgrp.txt:1-17], [app/cpy/CVTRA02Y.cpy:6], ○
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-013 — If the **first** `READ` on TCATBAL returns EOF, the loop's `ELSE` runs `1050-UPDATE-ACCOUNT` unconditionally [app/cbl/CBACT04C.cbl:219-221], `REWRITE`ing `ACCOUNT-RECORD` [app/cbl/CBACT04C.cbl:356] that was never READ [app/cbl/CBACT04C.cbl:203]. Was an **empty** TCATBALF input intended to be possible/safe, and should a "did we read any row?" guard precede the EOF flush?
- Status: OPEN
- Context:  [app/cbl/CBACT04C.cbl:188-221, 330-356], ○
- Unit: interest-calculation
- Artifacts: retrospec/units/interest-calculation/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (first excavated unit — not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-014 — Is the debit-cycle balance stored as a signed negative in `ACCT-CURR-CYC-DEBIT` (CBTRN02C adds `DALYTRAN-AMT` to it with the debit's sign) so that the credit-limit formula `CYC-CREDIT - CYC-DEBIT + AMT` then *adds* the debit magnitude instead of subtracting it? As written the two are inconsistent; confirm the intended sign convention before any remediation. [app/cbl/CBTRN02C.cbl:403-405, 547-552]
- Status: OPEN
- Context:  [app/cbl/CBTRN02C.cbl:403-405, 547-552], ◐
- Unit: transaction-posting
- Artifacts: retrospec/units/transaction-posting/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-015 — CBTRN01C's job card, DD bindings and production role are not in this unit's JCL: which job runs it (if any), and is it a pre-POSTTRAN validation pass or an obsolete duplicate of CBTRN02C? [app/cbl/CBTRN01C.cbl:4-5] vs [app/jcl/POSTTRAN.jcl:23]
- Status: OPEN
- Context:  [app/cbl/CBTRN01C.cbl:4-5], [app/jcl/POSTTRAN.jcl:23], ○
- Unit: transaction-posting
- Artifacts: retrospec/units/transaction-posting/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-016 — In CBTRN01C, `CUSTOMER-FILE`, `CARD-FILE` and `TRANSACT-FILE` are opened but never read in the transaction loop; confirm they are dead opens (safe to drop) before any cleanup. [app/cbl/CBTRN01C.cbl:34-62, 164-186]
- Status: OPEN
- Context:  [app/cbl/CBTRN01C.cbl:34-62, 164-186], ○
- Unit: transaction-posting
- Artifacts: retrospec/units/transaction-posting/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-017 — CBTRN02C opens `TRANSACT-FILE` (the transaction master KSDS) with `OPEN OUTPUT`, which destroys the cluster contents at job start; is that intended (master rebuilt from scratch each run, with TRANFILE/COMBTRAN rebuilding it afterwards) or should the open be `EXTEND`/`INPUT OUTPUT`? [app/cbl/CBTRN02C.cbl:256][app/jcl/POSTTRAN.jcl:28-29]
- Status: OPEN
- Context:  [app/cbl/CBTRN02C.cbl:256], [app/jcl/POSTTRAN.jcl:28-29], ◐
- Unit: transaction-posting
- Artifacts: retrospec/units/transaction-posting/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-018 — `ACCT-EXPIRAION-DATE PIC X(10)` is compared date-string-against `DALYTRAN-ORIG-TS(1:10)`; the exact date format on each side (YYYYMMDDHHMM? YYYY-MM-DD?) is not derivable from this unit — a mismatch would make the expiry check silently always-or-never true. [app/cbl/CBTRN02C.cbl:414][app/cpy/CVACT01Y.cpy:11][app/cpy/CVTRA06Y.cpy:16]
- Status: OPEN
- Context:  [app/cbl/CBTRN02C.cbl:414], [app/cpy/CVACT01Y.cpy:11], [app/cpy/CVTRA06Y.cpy:16], ○
- Unit: transaction-posting
- Artifacts: retrospec/units/transaction-posting/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-019 — The AIX key `KEYS(26 304)` is declared on a 350-byte record, but 304+26 = 330 leaves 20 trailing bytes unindexed; confirm `TRAN-PROC-TS` (offset 304, length 26) is the intended key field and the trailing filler is deliberately excluded. [app/jcl/TRANFILE.jcl:84][app/cpy/CVTRA05Y.cpy:17-18]
- Status: OPEN
- Context:  [app/jcl/TRANFILE.jcl:84], [app/cpy/CVTRA05Y.cpy:17-18], ○
- Unit: transaction-posting
- Artifacts: retrospec/units/transaction-posting/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-020 — Is cleartext storage of the password in `SEC-USR-PWD` acceptable here, or was an encrypted/salted credential expected and lost? [app/cpy/CSUSR01Y.cpy:21][app/cbl/COSGN00C.cbl:223]
- Status: OPEN
- Context:  [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223], ◐
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-021 — Was the `PASSWD` BMS field intended to carry a `PROT` (protected) attribute to mask keystrokes? Currently only `DRK` + INITIAL `'________'` is present, so typed characters are not masked. [app/bms/COSGN00.bms:175-180]
- Status: OPEN
- Context:  [app/bms/COSGN00.bms:175-180], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-022 — Is the case-insensitive password comparison (both the entry and the stored value upper-cased/compared as X(08)) intended, or a defect that removes password case-sensitivity? [app/cbl/COSGN00C.cbl:135-136, 223]
- Status: OPEN
- Context:  [app/cbl/COSGN00C.cbl:135-136, 223], ◐
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-023 — What CSD entry binds CICS file name `USRSEC` to DSN `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, and does it specify the same key/record length the code relies on? The binding is not present in this unit's files. [app/cbl/COSGN00C.cbl:212-216] ○
- Status: OPEN
- Context:  [app/cbl/COSGN00C.cbl:212-216], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-024 — Are the PF3 `CICS RETURN` (no TRANSID/COMMAREA) and the main success `RETURN TRANSID('CC00')` both intended session teardown, or does one path leak session state? [app/cbl/COSGN00C.cbl:98-102, 171-172]
- Status: OPEN
- Context:  [app/cbl/COSGN00C.cbl:98-102, 171-172], ◐
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-025 — What do `COADM01C` and `COMEN01C` consume from `CARDDEMO-COMMAREA` (`CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-PGM-CONTEXT`), and do they re-authenticate or trust the commarea as-is? The consumers are outside this unit. [app/cbl/COSGN00C.cbl:224-240] ○
- Status: OPEN
- Context:  [app/cbl/COSGN00C.cbl:224-240], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-026 — Is there any intended lockout or attempt-limit on repeated sign-on failures, or is the unbounded retry loop on invalid credentials acceptable for this demo? [app/cbl/COSGN00C.cbl:241-256]
- Status: OPEN
- Context:  [app/cbl/COSGN00C.cbl:241-256], ◐
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-027 — Confirm all 10 seeded identities sharing `PASSWORD` is a demo-only artefact and not a production credential default. [app/jcl/DUSRSECJ.jcl:35-44]
- Status: OPEN
- Context:  [app/jcl/DUSRSECJ.jcl:35-44], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly; the specify/interpret phases will link it)
- Impact if unanswered: stays ○ in the unit analysis; a dependent rewrite rule/FR must defer to it until answered.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-028 — `SEC-USR-TYPE` is trusted verbatim from the `USRSEC` file to select the `COADM01C`/`COMEN01C` target, and this unit performs no further authorization. Do the downstream `COADM01C`/`COMEN01C` programs re-check `CDEMO-USER-TYPE`/`CDEMO-USER-ID` before allowing privileged action, or is the sign-on role the only gate? (re-excavation; supersedes Q-025; consumers are outside this unit)
- Status: OPEN
- Context: [app/cbl/COSGN00C.cbl:230-239], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly)
- Impact if unanswered: the authorization boundary stays ○ — a sign-on FR cannot distinguish "trust downstream" from "single gate" until answered.
- Supersedes: Q-025
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-029 — Is the `PASSWD` BMS field `ATTRB=(DRK,FSET,UNPROT)`, `HILIGHT=OFF`, `INITIAL='________'` an intentional plaintext (visible) entry, or should it carry `PROT` to mask keystrokes? If visible, it is a further exposure issue on top of the stored `SEC-USR-PWD` cleartext. (re-excavation; supersedes Q-021)
- Status: OPEN
- Context: [app/bms/COSGN00.bms:175-180], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly)
- Impact if unanswered: sign-on UX/security requirement stays ○.
- Supersedes: Q-021
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-030 — The CICS `READ` captures `RESP2` into `WS-REAS-CD`, but only `WS-RESP-CD` is evaluated. Should a non-zero `RESP2` (e.g. a specific not-found/lock reason) be surfaced to the operator, or is discarding it intended? (re-excavation)
- Status: OPEN
- Context: [app/cbl/COSGN00C.cbl:113-114, 217-218, 221], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly)
- Impact if unanswered: error-reporting behaviour stays ○.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-031 — On a successful sign-on the program performs a one-way `XCTL`; the final `MAIN-PARA` `RETURN` (with the commarea) is therefore unreachable on the success path and only effective on the F3/blank/invalid-key paths. Can the operator ever re-enter `COSGN00C` with a populated commarea (EIBCALEN≠0) and have it ignored, or is it only ever invoked with a zero-length commarea? (re-excavation; refines/supersedes Q-024)
- Status: OPEN
- Context: [app/cbl/COSGN00C.cbl:80-102], ◐
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly)
- Impact if unanswered: session-teardown semantics stay ○.
- Supersedes: Q-024
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-032 — All ten seeded credentials use the single password `PASSWORD` (5 admin + 5 user). Is this a demo-only seed, or an acceptable default that must be rotated before real use? (re-excavation; supersedes Q-027)
- Status: OPEN
- Context: [app/jcl/DUSRSECJ.jcl:35-44], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly)
- Impact if unanswered: the credential-default handling stays ○.
- Supersedes: Q-027
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-033 — The CSD entry binding CICS file name `USRSEC` to `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` is not in this unit's files. Confirm the `USRSEC` → KSDS binding and that the KSDS key length (8) matches the `KEYLENGTH(8)` the program relies on. (re-excavation; supersedes Q-023)
- Status: OPEN
- Context: [app/cbl/COSGN00C.cbl:39, 212, 216], [app/jcl/DUSRSECJ.jcl:65], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly)
- Impact if unanswered: the credential-store contract stays ○.
- Supersedes: Q-023
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-034 — `WS-TIMESTAMP` (`YYYY-MM-DD HH:MM:SS.mmmmmm`) in `CSDAT01Y` is defined but never referenced by `COSGN00C`. Is it consumed by another program that also copies this copybook, or is it dead structure? (re-excavation)
- Status: OPEN
- Context: [app/cpy/CSDAT01Y.cpy:42-55], [app/cbl/COSGN00C.cbl:179-196], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly)
- Impact if unanswered: the copybook's intended consumers stay ○.
- Answer: _(human writes here)_
- Answered by: _(-)_

## Q-035 — `CDEMO-PGM-CONTEXT` is set to `0` (ENTER) at sign-on; is the `1` (REENTER) state ever entered from `COSGN00C` in this flow, or do only downstream programs ever set it to REENTER? (re-excavation)
- Status: OPEN
- Context: [app/cpy/COCOM01Y.cpy:29-31], [app/cbl/COSGN00C.cbl:228], ○
- Unit: authentication-and-session
- Artifacts: retrospec/units/authentication-and-session/{analysis.md, flows.md, data-dictionary.md, entities.md, questions.md}
- Affects: (not yet bound to a spec FR or an anomaly)
- Impact if unanswered: the commarea context-state contract stays ○.
- Answer: _(human writes here)_
- Answered by: _(-)_
