# Open questions

Questions a domain expert can answer without reading code. Emitted by `/speckit.retrospec.excavate`; answers are integrated by `/speckit.retrospec.questions`. Status: OPEN | ANSWERED | INTEGRATED | N/A.

## Q-001 - Is the daily posting run meant to REPLACE the transaction master (OPEN OUTPUT) or add to it?
- Status: OPEN
- Context: CBTRN02C opens the transaction master `OUTPUT` (VSAM load mode) while the job comment says "update transaction master vsam" and TRANFILE/COMBTRAN load the same KSDS by REPRO. Is the daily run meant to replace the master with the day's transactions, or to add to it? Is the cluster expected to be empty (deleted by TRANBKP?) when POSTTRAN starts, and is it defined REUSE anywhere?
  [app/cbl/CBTRN02C.cbl:256] [app/jcl/POSTTRAN.jcl:20-21,28-29] [app/jcl/TRANFILE.jcl:49-58] [app/jcl/COMBTRAN.jcl:41-49]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-002 - What is the intended daily/monthly job sequence among TRANBKP, POSTTRAN, COMBTRAN and TRANIDX?
- Status: OPEN
- Context: What is the intended daily/monthly job sequence among TRANBKP (backup + delete master), POSTTRAN (`OPEN OUTPUT` + write), COMBTRAN (REPRO backup + interest transactions) and TRANIDX (AIX rebuild)? Which job is expected to find the master empty, and how are duplicate `TRAN-ID`s across these loads avoided?
  [app/jcl/COMBTRAN.jcl:22-49] [app/jcl/TRANIDX.jcl:22-55] [app/scheduler/CardDemo.controlm:8-12,75-83]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-003 - Is the overlimit rule (limit >= cycle credit - cycle debit + amount, ignoring current balance) intended, and what is the sign convention of the amount?
- Status: OPEN
- Context: The overlimit rule is `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`, where positive amounts accumulate into the CREDIT bucket and negative amounts into the DEBIT bucket (so the difference is a gross cycle volume), and `ACCT-CURR-BAL` is not used. Is this the intended business rule, and what is the sign convention of `DALYTRAN-AMT` (is a purchase positive)?
  [app/cbl/CBTRN02C.cbl:403-413,548-552]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-004 - Should a reject carry every failed rule, or is last-writer-wins (103 over 102) acceptable?
- Status: OPEN
- Context: When a transaction is both overlimit and past the account expiry, only reason 103 is reported (it overwrites 102). Is single-reason, last-writer-wins reporting acceptable, or should rejects carry every failed rule and/or a defined precedence?
  [app/cbl/CBTRN02C.cbl:403-420,180-182]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-005 - What should happen when the account REWRITE fails (reason 109) after the category balance was already updated?
- Status: OPEN
- Context: Reason 109 (account REWRITE `INVALID KEY`) is set but never written to the reject file nor abends; the category balance has already been updated and the transaction is still written to the master. What is the expected behaviour when the account rewrite fails after the category balance was updated?
  [app/cbl/CBTRN02C.cbl:440-442,554-559]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-006 - What is the restart procedure after a mid-file abend, given a rerun re-posts already-posted amounts?
- Status: OPEN
- Context: Updates are applied in the order TCATBAL → ACCOUNT → TRANSACT with an abend (U0999) on any later I/O error, and no checkpoint/restart. What is the operational restart procedure after a mid-file abend, given that a plain rerun re-reads `DALYTRAN.PS` from the top and re-adds already-posted amounts?
  [app/cbl/CBTRN02C.cbl:202-219,440-442,562-579]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-007 - Who assigns the daily transaction id and what guarantees its uniqueness on the transaction master?
- Status: OPEN
- Context: `TRAN-ID` is a verbatim copy of `DALYTRAN-ID`; a duplicate key on the master WRITE abends the run. Who assigns `DALYTRAN-ID`, and what guarantees uniqueness against interest transaction ids (PARM + 6-digit sequence, unit interest-calculation) and online-created ids?
  [app/cbl/CBTRN02C.cbl:425,564-577]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-008 - Which additional posting validations (account status, card status/expiry, type/category, amount) are expected in production?
- Status: OPEN
- Context: The validation section ends with `* ADD MORE VALIDATIONS HERE`; `ACCT-ACTIVE-STATUS`, card status/expiry (card master not opened), transaction type/category codes and amount plausibility are never checked. Which of these rules are expected in production posting?
  [app/cbl/CBTRN02C.cbl:370-378] [app/cpy/CVACT01Y.cpy:6]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-009 - Are expiry date and origination timestamp guaranteed populated as YYYY-MM-DD, and is 'equal to expiry' meant to pass?
- Status: OPEN
- Context: The expiry check is an alphanumeric compare of `ACCT-EXPIRAION-DATE X(10)` with `DALYTRAN-ORIG-TS(1:10)`. Are both fields guaranteed to be populated as zero-padded `YYYY-MM-DD` (a blank origination timestamp passes the check), and is "equal to expiry date" correctly treated as still valid?
  [app/cbl/CBTRN02C.cbl:414-420] [app/cpy/CVACT01Y.cpy:11] [app/cpy/CVTRA06Y.cpy:16]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-010 - Is 999,999,999.99 an accepted ceiling for cycle totals (silent truncation in the overlimit temp field)?
- Status: OPEN
- Context: `WS-TEMP-BAL` is `PIC S9(09)V99` while the account amounts are `PIC S9(10)V99` and the COMPUTE has no `ON SIZE ERROR`; sums of 1,000,000,000.00 or more truncate silently and then pass the limit test. Is 999,999,999.99 an accepted business ceiling for cycle totals?
  [app/cbl/CBTRN02C.cbl:187,403-407] [app/cpy/CVACT01Y.cpy:8,13-14]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-011 - Is CBTRN01C retired, a manual diagnostic, or an unfinished prototype?
- Status: OPEN
- Context: CBTRN01C carries the same "Post the records" header as CBTRN02C but performs lookups and displays only, opens customer/card/transaction files it never reads, and is referenced by no JCL or scheduler entry found under `app/`. Is it retired, a manual diagnostic, or an unfinished prototype that should be removed?
  [app/cbl/CBTRN01C.cbl:5,154-197,254-345]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-012 - What does CBPAUP0J do, and is the category-balance file (TCATBALF) left open in CICS during batch posting?
- Status: OPEN
- Context: The CA7 chain is `CLOSEFIL → CBPAUP0J → POSTTRAN → WAITSTEP → OPENFIL`; `CLOSEFIL`/`OPENFIL` close/reopen `TRANSACT`, `CCXREF`, `ACCTDAT`, `CXACAIX`, `USRSEC` in CICS but no CICS file for the category-balance KSDS (`TCATBALF`, opened `I-O` by CBTRN02C). What does `CBPAUP0J` do (no JCL under `app/jcl/`), and is `TCATBALF` never opened by CICS, or left open during batch posting?
  [app/jcl/POSTTRAN.jcl:23-42] [app/cbl/CBTRN02C.cbl:329] [app/scheduler/CardDemo.ca7:18,42-43,70,97,124] [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-013 - What produces the daily transaction input, and is DALYTRAN.PS.INIT really the intended seed of the master?
- Status: OPEN
- Context: What produces `AWS.M2.CARDDEMO.DALYTRAN.PS` (the daily input), and is `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — a "daily transaction" named dataset — really the intended seed of the transaction master in TRANFILE.jcl STEP15?
  [app/jcl/POSTTRAN.jcl:30-31] [app/jcl/TRANFILE.jcl:67-75]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-014 - Who consumes the reject generations, is RC=4 monitored, and is 5-generation retention sufficient?
- Status: OPEN
- Context: Who consumes the reject generations `AWS.M2.CARDDEMO.DALYREJS(+1)` (no reader in this packet), is RC=4 monitored by the scheduler, and is a 5-generation retention (`LIMIT(5) SCRATCH`) sufficient for reprocessing or audit?
  [app/cbl/CBTRN02C.cbl:229-231,446-465] [app/jcl/DALYREJS.jcl:24-28] [app/jcl/POSTTRAN.jcl:34-38]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-015 - Which job resets or rolls the category balances between cycles?
- Status: OPEN
- Context: `TCATBALF` balances are incremented by every posted transaction and (per unit interest-calculation) only read by the interest run. Which job resets or rolls the category balances between cycles, and where does it sit relative to POSTTRAN and INTCALC?
  [app/cbl/CBTRN02C.cbl:508,527] [app/jcl/POSTTRAN.jcl:41-42]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-016 - What are the valid transaction type/category codes, and should unknown codes be rejected rather than create a balance row?
- Status: OPEN
- Context: `DALYTRAN-TYPE-CD` / `DALYTRAN-CAT-CD` are never validated, and a key miss on `TCATBALF` creates a new category-balance row for whatever codes the input carries. What are the valid values of the two codes (reference files are not opened by this unit), and should a transaction with an unknown type/category be rejected rather than create a `TCATBAL` row?
  [app/cbl/CBTRN02C.cbl:370-378,467-479,503-510] [app/cpy/CVTRA06Y.cpy:6-7]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md (unit transaction-posting)
- Impact if unanswered: the related claims stay ○ in the unit analysis and the rewrite spec must defer them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_
