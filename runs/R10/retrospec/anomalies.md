# Anomalies - CardDemo (interpret / Lens 1: anomaly hunt)

- System: CardDemo - legacy COBOL/CICS/BMS/JCL/VSAM card-management demo, source under `app/`.
- Scope: 3 of 15 units in `retrospec/ledger/units.json` - `interest-calculation`, `transaction-posting`, `authentication-and-session`. The 12 other units (`user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration`) are OUT OF SCOPE by declaration (`analysis.scope_units` in `retrospec-config.yml`, mirrored in `retrospec/state.json` `phases.excavate.units_out_of_scope`); they were not excavated and their anomaly candidates were not judged. This is a scoping decision, not an oversight.
- Execution note: the hunt ran as per-unit judge packets (`retrospec/ledger/judge-plan.json`, grouping `unit`): `interest-calculation.j1` (21 candidates, scanner classes D4/D5/D9), `transaction-posting.j1` (32 candidates, D4/D5/D9), `authentication-and-session.j1` (38 candidates, D4/D5/D7/S1). Each packet worker read its unit's source end to end, instantiated all 12 checklist classes for the COBOL/CICS/JCL/VSAM stack (not only the packet's scanner classes) and recorded a verdict per class. Ensemble = 1: one worker per unit, so there was no ensembling or voting. This file is a scribe's merge of the three fragments; no finding was re-graded, merged away, dropped or added at merge.
- Candidate universe: `retrospec/ledger/anomaly-candidates.json` (engine `rg+re`, 240 files scanned, 1355 candidates over 12 classes: 8 scanned, 4 manual; D2 and D9 additionally carry a graph query).

## Severity distribution

| Severity | Count | Findings |
|---|---|---|
| CRITICAL | 1 | A-029 |
| HIGH | 6 | A-001, A-013, A-014, A-016, A-030, A-031 |
| MEDIUM | 16 | A-002, A-003, A-004, A-005, A-015, A-017, A-019, A-021, A-022, A-028, A-032, A-033, A-035, A-037, A-038, A-039 |
| LOW | 18 | A-006, A-007, A-008, A-009, A-010, A-011, A-012, A-018, A-020, A-023, A-024, A-025, A-026, A-027, A-034, A-036, A-040, A-041 |
| Total | 41 | |

Every fragment finding carried a Severity; none was assigned at merge.

## Candidates judged vs manually found

| | interest-calculation | transaction-posting | authentication-and-session | Total |
|---|---|---|---|---|
| Scanner candidates judged | 21 | 32 | 38 | 91 |
| Confirmed from candidates | 2 (A-006, A-011) | 0 | 2 (A-029, A-033) | 4 |
| Dismissed | 19 | 32 | 36 | 87 |
| Manually found (checklist hunt, excavation markers, graph lens) | 10 | 16 | 11 | 37 |
| Findings | 12 | 16 | 13 | 41 |

Scanner candidates in out-of-scope units, not judged: 704 across the 12 declared out-of-scope units (`user-administration` 60, `menu-navigation` 22, `card-management` 65, `account-management` 117, `transaction-inquiry` 49, `bill-payment` 16, `customer-data-management` 62, `transaction-type-reference` 58, `authorization-processing` 124, `statements` 30, `reporting` 74, `batch-orchestration` 27), plus 560 in `_unassigned` (files attributed to no unit; not a unit), i.e. 1264 of 1355 candidates were not judged. 91 + 704 + 560 = 1355.

Global numbering follows the excavation order: interest-calculation (A-001..A-012), transaction-posting (A-013..A-028), authentication-and-session (A-029..A-041). Unit-local ids (A-INT-nn, A-TRP-nn, A-AUT-nn) are kept as aliases because ADRs and business rules written concurrently reference them.

---

# Unit: interest-calculation

Files read by the judge: app/cbl/CBACT04C.cbl (652 lines, read in full, no windowing); app/cpy/CVTRA01Y.cpy (13); app/cpy/CVTRA02Y.cpy (13); app/jcl/INTCALC.jcl (44); app/jcl/DISCGRP.jcl (65); app/data/ASCII/discgrp.txt (51); referenced-only copybooks app/cpy/CVACT01Y.cpy, app/cpy/CVACT03Y.cpy, app/cpy/CVTRA05Y.cpy (layouts of the records CBACT04C reads/writes); unit artifacts retrospec/units/interest-calculation/{analysis,flows,data-dictionary,entities,questions}.md (all `▲ anomaly-candidate:` markers folded in, see the marker map after the findings). Graph lens: `parse.sh lens find CBACT04C`, `lens neighbors app/cbl/CBACT04C.cbl::CBACT04C`, `lens impact app/cbl/CBACT04C.cbl::CBACT04C` (impact radius: INTCALC.jcl STEP15 only; no other program references CBACT04C).

Stack instantiation used per class (COBOL batch / VSAM / JCL):
- D1: every writer of `END-OF-FILE` (VALUE at 137, MOVE 'Y' at 340), `WS-FIRST-TIME` (170, 198), `APPL-RESULT` (8/0/12/16 writers), `DISCGRP-STATUS`; IF/ELSE nesting of the main `PERFORM UNTIL` traced line by line.
- D2: read-add-REWRITE on a shared VSAM KSDS (`READ ACCOUNT-FILE` ... `ADD` ... `REWRITE` with the JCL `DISP=`), and in-memory ID generators (`WS-TRANID-SUFFIX`) feeding a persisted key (`TRAN-ID`).
- D3: paragraphs whose name promises work (`COMPUTE-FEES`, `COMPUTE-INTEREST`) with empty/constant bodies.
- D4: `PIC 9(n)` counters incremented without `ON SIZE ERROR`; numeric literals on the money path (`/ 1200`), literal group ids and type/category codes.
- D5: `FUNCTION CURRENT-DATE` decomposition, 4-vs-2-digit years, `PARM-DATE` as a date carrier, wall-clock vs processing-date timestamps.
- D6: control-break on `TRANCAT-ACCT-ID` vs `WS-LAST-ACCT-NUM`; first-record init (`WS-FIRST-TIME`), flush at group change, flush after status `'10'`.
- D7: `INVALID KEY` clauses followed (or not) by a status test, tolerated non-`'00'` statuses, `DISPLAY`-then-continue paths, fallback keys.
- D8: fields set but never read, values always overwritten, duplicate data-names, copy-pasted messages contradicting the file they describe.
- D9: each `OPEN` vs the CLOSE paragraphs on the normal path, and the `CEE3ABD` exit path.
- S1: grep `PASSWORD|PASSWD|PWD|SECRET|USER=` over the six unit files.
- S2: batch program - looked for any caller identity / role test in the program and any RACF/scheduler control in the JCL.
- S3: JCL `PARM` consumed via LINKAGE (`PARM-LENGTH`, `PARM-DATE`) - checked whether length/format is validated before use in a persisted key; `STRING` targets.

## A-001 - Last account of the run never flushed: interest transactions written but ACCT-CURR-BAL never updated (A-INT-01)
- Alias: A-INT-01
- Severity: HIGH
- Class: D6 Loop-tail / last-record loss
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:188-222] [app/cbl/CBACT04C.cbl:350-356]
- What: `1050-UPDATE-ACCOUNT` (ADD `WS-TOTAL-INT` TO `ACCT-CURR-BAL`, reset of `ACCT-CURR-CYC-CREDIT`/`-DEBIT`, `REWRITE`) is reached only from the account-break branch at line 196, i.e. for the *previous* account when a new `TRANCAT-ACCT-ID` arrives. The only EOF flush, `ELSE PERFORM 1050-UPDATE-ACCOUNT` at 219-220, is the ELSE of `IF END-OF-FILE = 'N'` (189), which is always true inside `PERFORM UNTIL END-OF-FILE = 'Y'` (188) because `END-OF-FILE` only ever holds `'N'` (VALUE, 137) or `'Y'` (340). When the driver READ returns `'10'`, control falls 218 -> 221 -> 222 and the loop ends without a flush. First-record initialisation is correct (`WS-FIRST-TIME` suppresses the flush before the first account, 195-199) and the mid-file break is correct (flush happens before `FD-ACCT-ID` is overwritten at 202); only the tail is lost.
- Impact: for the account whose rows are last in `TCATBALF` key order, every run writes its per-row interest transactions to `SYSTRAN(+1)` (1300-B-WRITE-TX) but never adds the total to `ACCT-CURR-BAL`, never resets its cycle counters and never REWRITEs it. Transaction file and account master disagree by exactly that account's monthly interest on every cycle; the reconciliation invariant sum(TRAN-AMT) = sum(ACCT-CURR-BAL deltas) does not hold. Highest account id is systematically under-charged.
- Remediation hint: after the loop (between 222 and 224) add `IF WS-FIRST-TIME NOT = 'Y' PERFORM 1050-UPDATE-ACCOUNT END-IF`, and delete the dead ELSE (219-220). Do not simply move the PERFORM into the inner `ELSE`: on an empty driver file that would REWRITE an unread `ACCOUNT-RECORD`. See A-INT-02 for the dead branch.
- Confidence: ●
- Source: excavation marker (analysis §1.4 step 9, §1.8; flows Flow 2) + manual
- See also: A-002 (root cause), A-024 (the other D6 loop-tail defect, transaction-posting)

## A-002 - Unreachable ELSE branch carrying the EOF flush (A-INT-02)
- Alias: A-INT-02
- Severity: MEDIUM
- Class: D1 Unreachable / dead paths
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:188-191] [app/cbl/CBACT04C.cbl:218-222] [app/cbl/CBACT04C.cbl:137] [app/cbl/CBACT04C.cbl:340]
- What: writers of the discriminating variable `END-OF-FILE`: `VALUE 'N'` (137) and `MOVE 'Y' TO END-OF-FILE` (340) - nothing else. `PERFORM UNTIL END-OF-FILE = 'Y'` is a test-before loop, so on every entry into the body `END-OF-FILE = 'N'`; the outer `IF END-OF-FILE = 'N'` (189) is a tautology and its `ELSE` (219-220) can never execute. The inner `IF END-OF-FILE = 'N'` (191) is the one that actually discriminates the post-READ state.
- Impact: the code the author wrote to flush the last account is dead; root cause of A-INT-01. Also misleads readers into believing an EOF flush exists.
- Remediation hint: remove the outer IF/ELSE (189, 219-221) and perform the flush after `END-PERFORM` as described in A-INT-01.
- Confidence: ●
- Source: manual
- See also: A-027 (same always-true outer EOF guard in CBTRN02C/CBTRN01C, harmless there)

## A-003 - `1400-COMPUTE-FEES` is an empty stub on the money path (A-INT-03)
- Alias: A-INT-03
- Severity: MEDIUM
- Class: D3 Stub bodies
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:518-520] [app/cbl/CBACT04C.cbl:214-217]
- What: paragraph body is the comment `* To be implemented` and `EXIT.`; it is PERFORMed for every driver row with a non-zero rate right after `1300-COMPUTE-INTEREST`. The JCL comment promises "compute interest and fees" [app/jcl/INTCALC.jcl:20].
- Impact: no fee is ever assessed by this job although the job's stated function and call structure claim it; any downstream reconciliation expecting fee transactions in `SYSTRAN(+1)` finds none. Silent functional gap rather than an error.
- Remediation hint: implement or delete the paragraph and correct the JCL comment; open question Q in questions.md ("Are fees computed elsewhere?") must be answered first.
- Confidence: ●
- Source: excavation marker (analysis §1.9) + manual (scanner had no D3 candidate here)

## A-004 - Read-add-REWRITE of the account master on a DISP=SHR VSAM cluster, no serialization (A-INT-04)
- Alias: A-INT-04
- Severity: MEDIUM
- Class: D2 Non-atomic counters & IDs
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:373] [app/cbl/CBACT04C.cbl:350-356] [app/jcl/INTCALC.jcl:33-34] [app/cbl/CBACT04C.cbl:291]
- What: `ACCOUNT-RECORD` is READ once at the account break (373), held in WORKING-STORAGE while all the account's category rows are processed, then `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` and `REWRITE` (352-356). The cluster `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` is allocated `DISP=SHR` and defined `SHAREOPTIONS(2 3)` [app/jcl/ACCTFILE.jcl:42]; other programs in the repo REWRITE the same record (grep: COACTUPC.cbl, COBIL00C.cbl, CBTRN02C.cbl also REWRITE the account file). No ENQ, no re-read before REWRITE, no batch-window guard in the JCL.
- Impact: if an online update (bill payment, account update) or another batch REWRITEs the same account between the READ and the REWRITE, that update is overwritten with the stale copy plus interest (lost update). Money impact depends on scheduling discipline that is not in the repo.
- Remediation hint: run INTCALC with `ACCTFILE` closed to CICS or allocated `DISP=OLD`; or re-READ the record immediately before the REWRITE and apply the delta.
- Confidence: ◐ (code facts ●; whether concurrent writers exist in the batch window is ○)
- Source: excavation marker (analysis §3.1 `DISP=SHR`) + manual (graph query for D2 returned no candidate here)
- See also: A-015 (same pattern on the same cluster from CBTRN02C, transaction-posting)

## A-005 - `TRAN-ID` uniqueness rests on a JCL-literal PARM plus a per-run counter restarting at 000001 (A-INT-05)
- Alias: A-INT-05
- Severity: MEDIUM
- Class: D2 Non-atomic counters & IDs
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:474-480] [app/cbl/CBACT04C.cbl:173] [app/jcl/INTCALC.jcl:22]
- What: `TRAN-ID` = `PARM-DATE` (10 bytes) + `WS-TRANID-SUFFIX` (6 digits, `VALUE 0`, `ADD 1` per posting). The suffix is an in-memory counter reset every run; the prefix is hard-coded `PARM='2022071800'` in the only JCL that runs the program. No shared sequence, no check against existing ids.
- Impact: two runs with the same PARM (rerun, or the JCL not edited per cycle) produce identical `TRAN-ID`s; ids can also collide with any other producer using a date-prefixed 16-byte scheme. Whichever job posts `SYSTRAN(+1)` into the transaction master will hit duplicate keys or silently overwrite.
- Remediation hint: derive the prefix from a controlled cycle-date source (control card / GDG date) and take the suffix from a persisted sequence, or include a run-unique component.
- Confidence: ◐ (code facts ●; PARM governance per cycle is ○, see questions.md)
- Source: excavation marker (analysis §1.7)
- See also: A-006, A-012, A-014 (the consumer side: duplicate `TRAN-ID` abends CBTRN02C after balances were updated)

## A-006 - `WS-TRANID-SUFFIX PIC 9(06)` wraps silently after 999,999 postings (A-INT-06)
- Alias: A-INT-06
- Severity: LOW
- Class: D4 Hardcoded limits
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:173] [app/cbl/CBACT04C.cbl:474]
- What: `ADD 1 TO WS-TRANID-SUFFIX` with no `ON SIZE ERROR`; the field is six digits.
- Impact: in a run with more than 999,999 interest rows the counter truncates to 000000 and the run emits duplicate `TRAN-ID`s (aggravates A-INT-05). Not reachable at demo volumes; reachable at portfolio scale.
- Remediation hint: widen the suffix or add `ON SIZE ERROR` -> abend.
- Confidence: ●
- Source: candidate (scanner, line 173) + excavation marker (analysis §1.7)

## A-007 - Business constants hard-coded on the money path: `/ 1200`, `'DEFAULT'`, `'01'`/`'05'` (A-INT-07)
- Alias: A-INT-07
- Severity: LOW
- Class: D4 Hardcoded limits
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:464-465] [app/cbl/CBACT04C.cbl:437] [app/cbl/CBACT04C.cbl:482-483]
- What: the divisor `1200` fixes the accrual period (monthly) and the rate unit (percent APR); `'DEFAULT'` is the fallback disclosure group id; `'01'`/`'05'` classify every interest transaction. None is a named constant, none is documented, `TRAN-CAT-CD` receives an alphanumeric `'05'` into `PIC 9(04)`.
- Impact: the program cannot be run for any other period or rate convention without a code change; a rename of the DEFAULT group in `discgrp.txt` silently turns every fallback into an abend (A-INT-09); the (01, 0005) classification has no rate row in the sample DEFAULT group [app/data/ASCII/discgrp.txt:18-21], so if interest-category balances ever appear in `TCATBALF` the DEFAULT lookup misses and the job abends.
- Remediation hint: move to named constants / a control record; align the interest category with the rate table or exclude type 01 / cat 0005 rows from accrual.
- Confidence: ● (constants) / ◐ (consequences)
- Source: manual + excavation marker (analysis §1.5 item 7)
- See also: A-022 (transaction-posting mints TCATBAL rows for unknown type/category codes, which this lookup then cannot price)

## A-008 - Transaction timestamps are wall-clock run time, not the processing date carried in PARM (A-INT-08)
- Alias: A-INT-08
- Severity: LOW
- Class: D5 Date & century handling
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:496-498] [app/cbl/CBACT04C.cbl:613-624] [app/cbl/CBACT04C.cbl:476]
- What: `TRAN-ORIG-TS` and `TRAN-PROC-TS` are both built from `FUNCTION CURRENT-DATE`; the `TRAN-ID` prefix comes from `PARM-DATE`. Years are 4-digit everywhere (`COB-YYYY`, `DB2-YYYY`), no century window - the three scanner hits are benign. `PARM-DATE` is never validated as a date.
- Impact: a run executed after midnight or a re-run for a past cycle stamps transactions with a date that contradicts their own id prefix and the cycle they belong to; interest-posting date and statement cycle can diverge by a day or more. Origination time = processing time for a computed accrual is also semantically dubious.
- Remediation hint: derive `TRAN-ORIG-TS` from the cycle/processing date (validated PARM) and keep `TRAN-PROC-TS` as run time.
- Confidence: ◐
- Source: manual (3 D5 candidates dismissed, see table)

## A-009 - Missing disclosure-group row silently re-prices the account at the DEFAULT group rate (A-INT-09)
- Alias: A-INT-09
- Severity: LOW
- Class: D7 Silent fallbacks
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:416-420] [app/cbl/CBACT04C.cbl:436-439] [app/cbl/CBACT04C.cbl:443-449]
- What: on status `'23'` (no row for `ACCT-GROUP-ID`/type/category) the program displays two SYSOUT lines and retries with group `'DEFAULT'`; a hit there is taken as the rate with `APPL-RESULT = 0` and no counter, no report record, no flag on the transaction. Only a second miss abends. Every other non-`'00'` status in the program abends; `INVALID KEY` on account/xref reads DISPLAYs then abends via the status test (fail-loud, not silent) - checked 372-413.
- Impact: an account with a blank, misspelled or retired `ACCT-GROUP-ID` is priced at the DEFAULT rate (15-25 percent in the sample data) instead of its contract rate, with the only trace a free-text SYSOUT line that no downstream job reads. Designed fallback, but unbounded and unaudited.
- Remediation hint: count DEFAULT fallbacks and fail or report when the count is non-zero; consider only falling back when `ACCT-GROUP-ID` is itself blank.
- Confidence: ●
- Source: manual (scanner had no D7 candidate here)

## A-010 - Dead values and copy-paste diagnostics (A-INT-10)
- Alias: A-INT-10
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:172] [app/cbl/CBACT04C.cbl:192] [app/cbl/CBACT04C.cbl:87] [app/cbl/CBACT04C.cbl:92] [app/cbl/CBACT04C.cbl:235] [app/cbl/CBACT04C.cbl:281] [app/cbl/CBACT04C.cbl:375] [app/cbl/CBACT04C.cbl:397]
- What: (a) `WS-RECORD-COUNT` is incremented (192) and never read or displayed - grep shows only 172 and 192; (b) `MOVE 8 TO APPL-RESULT` before every OPEN/CLOSE (235 and siblings) is always overwritten by the following IF, value 8 is never observed; (c) data-name `FD-ACCT-DATA` is declared in two FDs (X(289) and X(334)) - never referenced, so no compile error, but any future reference is ambiguous; (d) DISCGRP open failure prints `'ERROR OPENING DALY REJECTS FILE'` (281) - the message names a file this program does not have; (e) account-master miss and cross-reference miss print the identical text `'ACCOUNT NOT FOUND: '` (375, 397).
- Impact: no runtime money effect; operators diagnosing an abend are pointed at the wrong file (d) or cannot tell which lookup failed without the follow-up line (e); (a) removes the only record count that could feed a control total.
- Remediation hint: display `WS-RECORD-COUNT` at end of run as a control total; fix the two messages; drop the dead `MOVE 8`; rename one `FD-ACCT-DATA`.
- Confidence: ●
- Source: excavation markers (analysis §1.9, three minor markers) + manual
- See also: A-025, A-026 (same copy-paste diagnostics and the same dead `MOVE 8` / duplicate `FD-ACCT-DATA` in the posting programs)

## A-011 - Abend exit bypasses all CLOSE paragraphs; account master left half-updated with no restart (A-INT-11)
- Alias: A-INT-11
- Severity: LOW
- Class: D9 Resource leaks / unclosed handles
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:291] [app/cbl/CBACT04C.cbl:628-632] [app/jcl/INTCALC.jcl:22] [app/jcl/INTCALC.jcl:37]
- What: the five files are closed on the single normal exit (224-228). Every error path ends in `9999-ABEND-PROGRAM` -> `CALL 'CEE3ABD'` with no CLOSE. For the four INPUT/OUTPUT files this is harmless (OS termination closes them; `TRANSACT` is `DISP=(NEW,CATLG,DELETE)` so the partial output is deleted). For `ACCOUNT-FILE` opened `I-O` (291) an abend mid-run leaves the accounts already REWRITTEN charged and the rest not, and the JCL has a single step with no restart/checkpoint logic; a plain rerun re-charges the first accounts (the program is not idempotent: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`). The VSAM cluster may also need IDCAMS VERIFY after the abnormal close.
- Impact: any mid-run abend (e.g. a missing DEFAULT rate row, a missing xref row) requires manual repair of the account master before rerun; nothing in the code or JCL supports it.
- Remediation hint: add a restart key (last account flushed) or run against a backup/restore point; at minimum CLOSE files before `CEE3ABD`.
- Confidence: ◐
- Source: candidate (scanner, line 291 confirmed; 4 other OPENs dismissed) + excavation marker (analysis §1.8 "not idempotent / no restart")
- See also: A-014 (same abend-without-restart, non-idempotent rerun in CBTRN02C, judged there as D2)

## A-012 - JCL PARM used unvalidated as the 10-byte prefix of a persisted key (A-INT-12)
- Alias: A-INT-12
- Severity: LOW
- Class: S3 Injection / unvalidated input
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:176-178] [app/cbl/CBACT04C.cbl:476] [app/jcl/INTCALC.jcl:22]
- What: `PARM-LENGTH` is declared and never referenced (grep: line 177 only); `PARM-DATE PIC X(10)` is STRINGed `DELIMITED BY SIZE` into `TRAN-ID`. A PARM shorter than 10 bytes leaves the tail of `PARM-DATE` as whatever storage follows the PARM in the caller's area; longer PARMs are silently truncated; a non-numeric PARM is accepted.
- Impact: garbage or non-date bytes in every `TRAN-ID` of the run, with no diagnostic; combined with A-INT-05 this is the only guard on id uniqueness. Not an injection vector (no dynamic command/SQL is built), hence LOW.
- Remediation hint: check `PARM-LENGTH = 10` and `PARM-DATE NUMERIC` at start, abend otherwise.
- Confidence: ●
- Source: manual (analysis §1.1 notes it as ◐)
- See also: A-028 (unvalidated external input in the posting program)

### Excavation markers folded (map) - interest-calculation
- last account never flushed -> A-INT-01; dead ELSE -> A-INT-02; stub `1400-COMPUTE-FEES` -> A-INT-03; `DISP=SHR` I-O -> A-INT-04; TRAN-ID uniqueness -> A-INT-05; suffix wrap -> A-INT-06; (01, 0005) has no DEFAULT rate row -> A-INT-07; not idempotent / no restart -> A-INT-11; `DALY REJECTS`, duplicate `ACCOUNT NOT FOUND`, duplicate `FD-ACCT-DATA`, unused `WS-RECORD-COUNT` -> A-INT-10.
- "interest attributed to one card of a multi-card account" [app/cbl/CBACT04C.cbl:394-395] [app/cbl/CBACT04C.cbl:495]: NOT promoted to a finding. The `ALTERNATE RECORD KEY` at line 38 has no `WITH DUPLICATES`, so either the AIX is UNIQUEKEY (one card per account, the case cannot arise) or the OPEN fails with status `'39'` and the job abends before any read; which one holds depends on the AIX definition that is not in the repo (○). Stays an open question in questions.md.

---

# Unit: transaction-posting

Files read by the judge: app/cbl/CBTRN02C.cbl (731 lines, end to end), app/cbl/CBTRN01C.cbl (494, end to end), app/cpy/CVTRA05Y.cpy (21), app/cpy/CVTRA06Y.cpy (21), app/jcl/POSTTRAN.jcl (45), app/jcl/COMBTRAN.jcl (52), app/jcl/TRANFILE.jcl (125), app/jcl/TRANIDX.jcl (58), app/jcl/DALYREJS.jcl (32). Consulted for PIC clauses / operational context only: app/cpy/CVACT01Y.cpy, app/cpy/CVTRA01Y.cpy, app/cpy/CVACT03Y.cpy (record layouts), app/jcl/CLOSEFIL.jcl:26-30, app/jcl/ACCTFILE.jcl:42, app/jcl/TCATBALF.jcl:42 (SHAREOPTIONS), app/scheduler/CardDemo.ca7 (grep: POSTTRAN trigger chain, OWNER), app/csd/CARDDEMO.CSD (grep: FILE definitions). Unit artifacts retrospec/units/transaction-posting/{analysis,flows,data-dictionary,entities,questions}.md read; all 16 `▲ anomaly-candidate:` markers of analysis.md §5 folded in (the marker provenance is carried in each finding's Source line). Substrate lens: `lens find CBTRN02C` (125 nodes), `lens neighbors app/cbl/CBTRN02C.cbl::CBTRN02C` (129 declares edges: 6 File nodes, 25 paragraphs), `lens impact` (POSTTRAN.jcl STEP15 is the only dependent).

Stack instantiation used per class (COBOL batch / VSAM / JCL):
- D1: every writer of END-OF-FILE / END-OF-DAILY-TRANS-FILE, WS-VALIDATION-FAIL-REASON (0/100/101/102/103/109), WS-CREATE-TRANCAT-REC, APPL-RESULT traced; each IF/EVALUATE branch checked for a producer of the matched value.
- D2: read-ADD-REWRITE sequences on shared KSDS (ACCOUNT-FILE, TCATBAL-FILE), multi-file update ordering, checkpoint/restart, JCL DISP and IDCAMS SHAREOPTIONS, CICS close/open chain.
- D3: paragraphs whose name/header promises work vs body (WRITE/REWRITE presence, `ADD MORE VALIDATIONS HERE` marker).
- D4: PIC clause widths of every arithmetic target vs its operands, ON SIZE ERROR presence, counters.
- D5: 2-digit year fields, century pivots, string date compares (`>=` on X(10) / reference-modified timestamp), FUNCTION CURRENT-DATE mapping.
- D6: PERFORM UNTIL loops: EOF guard placement, work done on the iteration that reads status '10', pending updates after loop exit.
- D7: file-status tests after every OPEN/READ/WRITE/REWRITE/CLOSE, INVALID KEY-only handlers, reason codes without consumer, lookup misses that continue.
- D8: duplicate/overwriting writers of one reason slot, flags set but never read, dead stores, diagnostics reporting a different file than the one tested, OPEN mode vs documented intent.
- D9: every OPEN paired with a CLOSE on the normal path; early-exit paths (CEE3ABD) enumerated.
- S1: grep PASSWORD/PASSWD/USER=/SECRET/PWD in the unit's JCL and COBOL.
- S2: PROCEDURE DIVISION USING / role fields / RACF / CA7 owner for who may run the job.
- S3: input fields from DALYTRAN-RECORD used in arithmetic or as VSAM keys without NUMERIC / format checks; dynamic JCL or command construction.

## A-013 - Account REWRITE failure (reason 109) is swallowed: no reject, transaction still posted, RC stays 0 (A-TRP-01)
- Alias: A-TRP-01
- Severity: HIGH
- Class: D7 Silent fallbacks
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:545-560] [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:202-219]
- What: `2800-UPDATE-ACCOUNT-REC` handles the account `REWRITE` with `INVALID KEY` only, setting `WS-VALIDATION-FAIL-REASON` to 109. Nothing reads that value afterwards: the main loop tested the reason before `2000-POST-TRANSACTION` and resets it to 0 on the next iteration; `2900-WRITE-TRANSACTION-FILE` is performed unconditionally right after (line 442). `ACCTFILE-STATUS` is never inspected after the REWRITE, so a non-key failure (status '3x'/'9x') is not detected at all.
- Impact: when the account rewrite fails, the category balance has already been updated (line 440), the transaction is still written to the master, no reject record is produced, `WS-REJECT-COUNT` is not incremented, and the job ends RC=0 unless other rejects occurred. Account balance and transaction master diverge silently.
- Remediation hint: test `ACCTFILE-STATUS` after the REWRITE; on any non-'00' status either abend (consistent with every other I/O in the program) or route to the reject file and skip `2900-WRITE-TRANSACTION-FILE`; consider ordering the account update before the category update or adding compensation.
- Confidence: ●
- Source: excavation marker (analysis.md §1.6 item 6, §5) + manual

## A-014 - Three-file posting is non-atomic with no checkpoint/restart; duplicate TRAN-ID abends after balances were already updated (A-TRP-02)
- Alias: A-TRP-02
- Severity: HIGH
- Class: D2 Non-atomic counters & IDs
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:562-579] [app/cbl/CBTRN02C.cbl:193-234]
- What: per transaction the program updates TCATBAL (WRITE or REWRITE), then REWRITEs the account, then WRITEs the transaction master, in that order. Any non-'00' status on the final WRITE (`2900-WRITE-TRANSACTION-FILE`) calls `9999-ABEND-PROGRAM` (CEE3ABD U0999). There is no checkpoint, restart key, or commit scope anywhere in the PROCEDURE DIVISION (lines 193-234): each VSAM WRITE/REWRITE is final when it completes. `TRAN-ID` is a verbatim copy of `DALYTRAN-ID` (line 425); ◐ a duplicate key on the KSDS yields status '22', so the uniqueness failure is discovered last.
- Impact: a mid-file abend (duplicate id, I/O error, S0C7 on bad data - see A-TRP-16) leaves the transactions already processed posted to ACCTFILE/TCATBALF, and the failing transaction half-posted (balances updated, master not written). A plain rerun of POSTTRAN re-reads `AWS.M2.CARDDEMO.DALYTRAN.PS` from the top and adds every amount a second time.
- Remediation hint: validate `TRAN-ID` uniqueness (READ master) in `1500-VALIDATE-TRAN` before any update; write the master first or add a compensating path; add a restart mechanism (processed-id checkpoint or rerun from a dated reject/processed file).
- Confidence: ●
- Source: excavation marker (analysis.md §1.4 item 8, §1.6 item 7, §5) + manual
- See also: A-011 (same abend-without-restart in CBACT04C, judged there as D9), A-005 (the producer of colliding `TRAN-ID`s)

## A-015 - read-ADD-REWRITE on shared account and category balances with no program-level serialization; protection is only the scheduler's CICS close chain and does not cover TCATBALF (A-TRP-03)
- Alias: A-TRP-03
- Severity: MEDIUM
- Class: D2 Non-atomic counters & IDs
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:393-395] [app/cbl/CBTRN02C.cbl:547-554] [app/cbl/CBTRN02C.cbl:474-479] [app/cbl/CBTRN02C.cbl:526-528] [app/jcl/POSTTRAN.jcl:39-42]
- What: the account is READ during validation (line 395), its balances incremented in working storage (547-551) and REWRITTEN (554) with no lock/ENQ; same pattern for TCATBAL (READ 474, ADD 527, REWRITE 528). Both datasets are allocated `DISP=SHR` and defined `SHAREOPTIONS(2 3)` [app/jcl/ACCTFILE.jcl:42] [app/jcl/TCATBALF.jcl:42], which permits one writer plus concurrent readers across regions with no read integrity. ◐ The only serialization found is operational: CA7 chain `CLOSEFIL -> CBPAUP0J -> POSTTRAN` [app/scheduler/CardDemo.ca7:70] where CLOSEFIL issues `CEMT SET FIL(ACCTDAT) CLO` [app/jcl/CLOSEFIL.jcl:26-30]; the category-balance KSDS is not in that CEMT list and has no FILE definition in app/csd/CARDDEMO.CSD (grep `TCATBAL` returns nothing), so no CICS writer was found for it.
- Impact: if POSTTRAN is run outside the CA7 chain (manual rerun, restart after abend - see A-TRP-02) while CICS has ACCTDAT open, an online update between the READ at 395 and the REWRITE at 554 is overwritten by the batch image (lost update). For TCATBALF the risk is limited to other batch writers running concurrently (INTCALC reads it).
- Remediation hint: make the dependency explicit (JCL-level ENQ/DISP=OLD on ACCTFILE and TCATBALF, or RLS with record locking); document in POSTTRAN that it must not run while ACCTDAT is open in CICS.
- Confidence: ◐
- Source: manual (graph class D2, lens neighbors on the File nodes; no scanner candidate)
- See also: A-004 (same pattern on the same account cluster from CBACT04C)

## A-016 - Transaction master opened OUTPUT (VSAM load mode) while the job documents an "update" of an existing, separately loaded KSDS (A-TRP-04)
- Alias: A-TRP-04
- Severity: HIGH
- Class: D8 Dead or contradictory logic
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:254-270] [app/jcl/POSTTRAN.jcl:20-29] [app/jcl/TRANFILE.jcl:49-58] [app/jcl/COMBTRAN.jcl:41-48]
- What: `0100-TRANFILE-OPEN` issues `OPEN OUTPUT TRANSACT-FILE` on the indexed file assigned to `TRANFILE`, allocated `DISP=SHR` on `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`. The step comment says "update transaction master vsam"; the same cluster is loaded by REPRO in TRANFILE.jcl STEP15 and COMBTRAN.jcl STEP10 and is defined without `REUSE` (TRANFILE.jcl 49-58). Every other updated file in the program is opened `I-O` (311, 329).
- Impact: ◐ under standard VSAM rules an `OPEN OUTPUT` on a non-empty, non-REUSE KSDS fails (the program then abends before reading any transaction, so daily posting never happens), and on an empty cluster it loads rather than appends - in neither case does the day's activity get added to an existing master as the comment states. The intended semantics are an open question (questions.md, first two items).
- Remediation hint: open `I-O` (or `EXTEND` is not valid for random-access KSDS; use `I-O` with WRITE) so records are inserted into the existing master; align the job comment and the TRANBKP/COMBTRAN sequencing with whichever behaviour is intended.
- Confidence: ●
- Source: excavation marker (analysis.md §1.3, §5)

## A-017 - Card-xref and account lookups test INVALID KEY only; a non-key I/O error is treated as success and posts against the previous transaction's record (A-TRP-05)
- Alias: A-TRP-05
- Severity: MEDIUM
- Class: D7 Silent fallbacks
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:380-392] [app/cbl/CBTRN02C.cbl:393-422]
- What: `READ XREF-FILE INTO CARD-XREF-RECORD` and `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` each carry an `INVALID KEY` branch (reasons 100 / 101) and a `NOT INVALID KEY` branch, but `XREFFILE-STATUS` / `ACCTFILE-STATUS` are never examined after the READ. Because a FILE STATUS clause is declared (44, 55), a non-key error (status '3x', '4x', '9x') does not abend the run unit; `READ ... INTO` does not move on an unsuccessful read, so `CARD-XREF-RECORD` / `ACCOUNT-RECORD` keep the previous transaction's content. Contrast with `2700-UPDATE-TCATBAL`, which does test `TCATBALF-STATUS = '00' OR '23'` after its READ (481-485).
- Impact: on such an error the current transaction is validated against, and posted to (2700/2800 use `XREF-ACCT-ID` and `ACCOUNT-RECORD`), the account of the previous transaction. Rare trigger, silent and financially wrong result.
- Remediation hint: after each READ test the status for '00' (found) / '23' (not found) and abend on anything else, as `2700-UPDATE-TCATBAL` already does.
- Confidence: ●
- Source: excavation marker (analysis.md §1.5 reasons 100/101, §5)

## A-018 - Single reason slot: expiry reason 103 overwrites overlimit reason 102 (A-TRP-06)
- Alias: A-TRP-06
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:403-420] [app/cbl/CBTRN02C.cbl:180-182]
- What: the overlimit test (407-413) and the expiry test (414-420) execute sequentially inside the same `NOT INVALID KEY` branch and both `MOVE` into `WS-VALIDATION-FAIL-REASON` / `-DESC`. A transaction failing both rules is written to DALYREJS with reason 103 only.
- Impact: multi-cause rejects are under-reported; anyone reconciling rejects by reason code undercounts overlimit events. No money impact (the transaction is rejected either way).
- Remediation hint: evaluate the expiry test only `IF WS-VALIDATION-FAIL-REASON = 0`, or carry a list of reasons in the 80-byte trailer.
- Confidence: ●
- Source: excavation marker (analysis.md §1.5 precedence, §5)

## A-019 - Overlimit work field WS-TEMP-BAL is one digit narrower than its operands and the COMPUTE has no ON SIZE ERROR (A-TRP-07)
- Alias: A-TRP-07
- Severity: MEDIUM
- Class: D4 Hardcoded limits
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:187] [app/cbl/CBTRN02C.cbl:403-407] [app/cpy/CVACT01Y.cpy:8] [app/cpy/CVACT01Y.cpy:13-14]
- What: `WS-TEMP-BAL PIC S9(09)V99` receives `ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` where the two account fields are `PIC S9(10)V99` and `ACCT-CREDIT-LIMIT` (the comparand) is `PIC S9(10)V99`; the `COMPUTE` carries no `ON SIZE ERROR`.
- Impact: ◐ a result of 1,000,000,000.00 or more loses its high-order digit (IBM COBOL truncates on the left without SIZE ERROR), e.g. 999,999,999.99 + 1.00 is stored as 0.99 and then passes `ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`. The effective ceiling of 999,999,999.99 is a hidden limit smaller than the data model allows.
- Remediation hint: declare `WS-TEMP-BAL PIC S9(11)V99` (one digit of headroom over the sum) and add `ON SIZE ERROR` that rejects the transaction.
- Confidence: ●
- Source: excavation marker (analysis.md §1.5 reason 102, §5)

## A-020 - Balance accumulators are incremented with ADD and no ON SIZE ERROR (TRAN-CAT-BAL is S9(09)V99) (A-TRP-08)
- Alias: A-TRP-08
- Severity: LOW
- Class: D4 Hardcoded limits
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:503-510] [app/cbl/CBTRN02C.cbl:526-528] [app/cbl/CBTRN02C.cbl:547-551] [app/cpy/CVTRA01Y.cpy:9]
- What: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` (508 and 527) targets `PIC S9(09)V99`; `ADD DALYTRAN-AMT TO ACCT-CURR-BAL / ACCT-CURR-CYC-CREDIT / ACCT-CURR-CYC-DEBIT` (547-551) target `PIC S9(10)V99`. None of the four ADDs has `ON SIZE ERROR`, and nothing in this unit resets the category balances between cycles (open question in questions.md).
- Impact: ◐ once a category or account accumulator exceeds its PIC, the high-order digit is silently dropped and the stored balance wraps; downstream interest calculation (INTCALC reads TCATBALF) and the overlimit rule (A-TRP-07) then work on a wrong figure.
- Remediation hint: add `ON SIZE ERROR` (abend or reject) on each ADD; confirm with the business that 9,999,999,999.99 / 999,999,999.99 are acceptable ceilings.
- Confidence: ◐
- Source: manual
- See also: A-006 (the same missing `ON SIZE ERROR` on a counter in CBACT04C)

## A-021 - Account expiry rule is an alphanumeric compare of a X(10) date against the first 10 bytes of a X(26) timestamp, with no format validation (A-TRP-09)
- Alias: A-TRP-09
- Severity: MEDIUM
- Class: D5 Date & century handling
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:414-420] [app/cpy/CVACT01Y.cpy:11] [app/cpy/CVTRA06Y.cpy:16]
- What: `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` compares two alphanumeric fields byte by byte. Correctness depends on both being zero-padded `YYYY-MM-DD` in the same layout; neither is checked (no NUMERIC/format test on the input timestamp, no test that the account field is populated).
- Impact: ◐ a blank or LOW-VALUES origination timestamp compares lower than any digit and passes the check (never rejected as expired); a blank `ACCT-EXPIRAION-DATE` rejects every transaction on that account with reason 103; a timestamp in another layout (e.g. `MM/DD/YYYY` or DB2 `YYYY-MM-DD-hh.mm.ss` is fine but `YYYYMMDD` is not) silently changes the outcome. Century handling itself is 4-digit (COBOL-TS / DB2-FORMAT-TS, 150-174) and correct.
- Remediation hint: validate `DALYTRAN-ORIG-TS(1:10)` as a date (FUNCTION TEST-DATE-YYYYMMDD after stripping hyphens, or a NUMERIC test on the digit positions) and reject with a dedicated reason when absent or malformed; treat a blank expiry date explicitly.
- Confidence: ●
- Source: excavation marker (analysis.md §5 D5) + manual

## A-022 - Validation is explicitly unfinished: no account-status, card-status, or type/category check; unknown codes create category-balance rows (A-TRP-10)
- Alias: A-TRP-10
- Severity: MEDIUM
- Class: D3 Stub bodies
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:370-378] [app/cbl/CBTRN02C.cbl:467-479] [app/cbl/CBTRN02C.cbl:503-510] [app/cpy/CVACT01Y.cpy:6]
- What: `1500-VALIDATE-TRAN` performs only the two key lookups and ends with the developer marker `* ADD MORE VALIDATIONS HERE`. `ACCT-ACTIVE-STATUS PIC X(01)` is never referenced anywhere in the program; the card master (CARDFILE) is not among the six SELECTed files (28-61), so card status/expiry is never examined; `DALYTRAN-TYPE-CD` / `DALYTRAN-CAT-CD` are copied straight into the TCATBAL key (469-471) and a key miss (`INVALID KEY`, status '23') is treated as "create a new row" (478, 495-496, 503-510) rather than as a rejection.
- Impact: transactions on closed/inactive accounts and on inactive cards are posted; any typo in a type or category code silently mints a new category-balance record that INTCALC will later price with a missing disclosure-group rate (interest-calculation unit) or skip.
- Remediation hint: add rules for `ACCT-ACTIVE-STATUS`, card status (open CARDFILE or trust the xref only if documented), and validate TYPE-CD/CAT-CD against the reference files (TRANTYPE / TRANCATG) before creating a TCATBAL row; give each a reason code and description.
- Confidence: ●
- Source: excavation marker (analysis.md §1.5, §5 D3 and missing-rule markers)
- See also: A-007, A-009 (what CBACT04C does with a category it cannot price)

## A-023 - CBTRN01C claims to post daily transactions but writes nothing, opens three files it never reads, and is invoked by no JCL or scheduler entry (A-TRP-11)
- Alias: A-TRP-11
- Severity: LOW
- Class: D3 Stub bodies
- Unit: transaction-posting
- Location: [app/cbl/CBTRN01C.cbl:2-5] [app/cbl/CBTRN01C.cbl:155-197] [app/cbl/CBTRN01C.cbl:254-345]
- What: the header reads "Function : Post the records from daily transaction file" (identical to CBTRN02C), yet the PROCEDURE DIVISION (read end to end, 154-489) contains no WRITE/REWRITE/DELETE; all six files are opened INPUT (254, 273, 291, 309, 327, 345); CUSTOMER-FILE, CARD-FILE and TRANSACT-FILE are opened and closed without a single READ. The body displays each record and performs xref/account lookups only. `grep -rn CBTRN01C app/jcl app/proc app/scheduler` returns nothing.
- Impact: misleading artefact - a reader (or a migration inventory) will count two posting programs; risk of the wrong one being wired into a job. No runtime money impact.
- Remediation hint: retire the program or re-title it as a diagnostic/lookup utility and remove the unused file definitions.
- Confidence: ●
- Source: excavation marker (analysis.md §2, §5)

## A-024 - CBTRN01C runs the lookup block once more on the stale last record after EOF (A-TRP-12)
- Alias: A-TRP-12
- Severity: LOW
- Class: D6 Loop-tail / last-record loss
- Unit: transaction-posting
- Location: [app/cbl/CBTRN01C.cbl:164-186] [app/cbl/CBTRN01C.cbl:202-225]
- What: inside `PERFORM UNTIL END-OF-DAILY-TRANS-FILE = 'Y'`, only the `DISPLAY DALYTRAN-RECORD` (168) is guarded by the inner EOF test (167-169); the xref lookup, account lookup and their DISPLAYs (170-184) run unconditionally, so on the iteration in which `1000-DALYTRAN-GET-NEXT` returns status '10' they execute against the `DALYTRAN-RECORD` left over from the previous record (`READ ... INTO` does not move on an unsuccessful read).
- Impact: one duplicate lookup and a duplicate "SUCCESSFUL READ" trace for the final record per run. Harmless today only because the program writes nothing (A-TRP-11); the same defect in a writing program would double-post the last record. CBTRN02C does not have this defect: its whole processing block is inside `IF END-OF-FILE = 'N'` (205-217) and every transaction is fully committed within its own iteration, so nothing is pending at loop exit.
- Remediation hint: move the closing `END-IF` of the inner EOF test after line 184 (or exit the loop on EOF).
- Confidence: ●
- Source: excavation marker (analysis.md §2 item 4, §5)
- See also: A-001 (the opposite loop-tail manifestation in CBACT04C: last group never flushed)

## A-025 - Close-error diagnostics report the status of a different file than the one being closed (A-TRP-13)
- Alias: A-TRP-13
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:637-653] [app/cbl/CBTRN01C.cbl:361-377]
- What: `9300-DALYREJS-CLOSE` tests `DALYREJS-STATUS` but on failure moves `XREFFILE-STATUS` to `IO-STATUS` before `9910-DISPLAY-IO-STATUS` (649). In CBTRN01C, `9000-DALYTRAN-CLOSE` tests `DALYTRAN-STATUS` but displays `'ERROR CLOSING CUSTOMER FILE'` and moves `CUSTFILE-STATUS` (372-373). Copy-paste of the neighbouring paragraph.
- Impact: an operator investigating a rejects-file close failure sees the cross-reference file's status (normally '00'), i.e. "FILE STATUS IS: 0000" for a failing close; the abend (U0999) still happens, so no data impact.
- Remediation hint: move `DALYREJS-STATUS` (resp. `DALYTRAN-STATUS`) and fix the message text.
- Confidence: ●
- Source: excavation marker (analysis.md §1.9, §2, §5)
- See also: A-010 (d) (the `DALY REJECTS` message in CBACT04C)

## A-026 - Dead declarations and dead stores: duplicate unreferenced FD data-names and an APPL-RESULT sentinel that is always overwritten before being read (A-TRP-14)
- Alias: A-TRP-14
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:74] [app/cbl/CBTRN02C.cbl:89] [app/cbl/CBTRN01C.cbl:69] [app/cbl/CBTRN01C.cbl:74] [app/cbl/CBTRN01C.cbl:89] [app/cbl/CBTRN01C.cbl:94] [app/cbl/CBTRN02C.cbl:254-261]
- What: (a) `FD-ACCT-DATA` is declared under both `FD-TRANFILE-REC` (X(334)) and `FD-ACCTFILE-REC` (X(289)) in CBTRN02C; CBTRN01C additionally declares `FD-CUST-DATA` twice (X(334) / X(491)). None of these names is referenced in either PROCEDURE DIVISION, so the duplication is legal but any future unqualified reference is ambiguous. (b) Every OPEN/CLOSE/WRITE paragraph starts with `MOVE 8 TO APPL-RESULT` (e.g. 255) and then unconditionally overwrites it with 0 or 12 (257-261) before the first `IF APPL-AOK`; the value 8 has no reader. `WS-CREATE-TRANCAT-REC` and `END-OF-FILE`, by contrast, are set and read correctly.
- Impact: none at runtime; maintenance hazard (a future `MOVE ... TO FD-ACCT-DATA` fails to compile or silently binds to the wrong record if qualified wrongly).
- Remediation hint: rename the FD filler fields distinctly (or use FILLER); drop the `MOVE 8` sentinels or make the status test three-valued.
- Confidence: ●
- Source: excavation marker (analysis.md §1.3, §2, §5) + manual
- See also: A-010 (b), (c) (same dead `MOVE 8` and duplicate `FD-ACCT-DATA` in CBACT04C)

## A-027 - Always-true inner EOF guard inside the read loop (redundant condition) (A-TRP-15)
- Alias: A-TRP-15
- Severity: LOW
- Class: D1 Unreachable / dead paths
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:202-203] [app/cbl/CBTRN02C.cbl:146] [app/cbl/CBTRN02C.cbl:361] [app/cbl/CBTRN01C.cbl:164-165]
- What: `END-OF-FILE PIC X(01)` has exactly two writers: `VALUE 'N'` (146) and `MOVE 'Y' TO END-OF-FILE` (361, on status '10'). The loop is `PERFORM UNTIL END-OF-FILE = 'Y'`, so on entry to the body the flag is necessarily 'N' and the first statement `IF END-OF-FILE = 'N'` (203) can never be false; its implicit ELSE path (fall to END-PERFORM) is unreachable. Identical construction in CBTRN01C (164-165, writers 146 and 217). Other discriminating variables were traced and have live branches: `WS-VALIDATION-FAIL-REASON` (writers 208, 385, 397, 410, 417, 556 - the 556 writer is dead output, reported as A-TRP-01), `WS-CREATE-TRANCAT-REC` (473, 478; read 495), `TCATBALF-STATUS = '00' OR '23'` (481; '23' is produced by the INVALID KEY read at 474-479).
- Impact: none; readability only.
- Remediation hint: remove the outer `IF END-OF-FILE = 'N'` and keep the inner one that follows the READ.
- Confidence: ●
- Source: manual
- See also: A-002 (same construct in CBACT04C, where it carries the lost EOF flush)

## A-028 - Daily-file numeric fields are used in arithmetic and as VSAM keys without a NUMERIC test (A-TRP-16)
- Alias: A-TRP-16
- Severity: MEDIUM
- Class: S3 Injection & unvalidated input
- Unit: transaction-posting
- Location: [app/cbl/CBTRN02C.cbl:403-405] [app/cbl/CBTRN02C.cbl:469-471] [app/cbl/CBTRN02C.cbl:547-551] [app/cpy/CVTRA06Y.cpy:7-10]
- What: `DALYTRAN-AMT PIC S9(09)V99` and `DALYTRAN-CAT-CD PIC 9(04)` come straight from the sequential input `AWS.M2.CARDDEMO.DALYTRAN.PS` (an external feed; producer unknown, see questions.md). The program never tests them with `IS NUMERIC`: `DALYTRAN-AMT` enters `COMPUTE WS-TEMP-BAL` (403) and four ADDs (508, 527, 547-551); `DALYTRAN-CAT-CD` / `DALYTRAN-TYPE-CD` are moved into the TCATBAL key (469-471). No command or JCL is built from input (no dynamic SQL/command in the unit), so classic injection is absent.
- Impact: ◐ a non-numeric or space-filled amount raises a data exception (S0C7) in the COMPUTE at 403 - a hard abend mid-file with the partial-posting consequences of A-TRP-02 - or, depending on compiler options (NUMPROC), yields arbitrary arithmetic; garbage in the codes creates junk TCATBAL rows (A-TRP-10).
- Remediation hint: add `IF DALYTRAN-AMT IS NUMERIC AND DALYTRAN-CAT-CD IS NUMERIC` (and a format test on the timestamp, A-TRP-09) as the first validation, with a dedicated reject reason.
- Confidence: ◐
- Source: manual
- See also: A-012 (unvalidated JCL PARM in CBACT04C)

### Excavation markers folded - transaction-posting
All 16 `▲ anomaly-candidate:` markers of retrospec/units/transaction-posting/analysis.md §5 were folded; the fragment carries the mapping in each finding's Source line (analysis.md §1.3 -> A-TRP-04, A-TRP-14; §1.4 item 8 / §1.6 item 7 -> A-TRP-02; §1.5 reasons 100/101 -> A-TRP-05; §1.5 reason 102 -> A-TRP-07; §1.5 precedence -> A-TRP-06; §1.5 / §5 D3 and missing-rule markers -> A-TRP-10; §1.6 item 6 -> A-TRP-01; §1.9 / §2 -> A-TRP-13; §2 -> A-TRP-11; §2 item 4 -> A-TRP-12; §5 D5 -> A-TRP-09). A-TRP-03, A-TRP-08, A-TRP-15 and A-TRP-16 are manual findings with no marker.

---

# Unit: authentication-and-session

Files read by the judge (full, with `cat -n`): app/cbl/COSGN00C.cbl (260 lines, read end to end), app/cpy/CSUSR01Y.cpy (26), app/cpy/COCOM01Y.cpy (47), app/cpy/CSDAT01Y.cpy (58), app/cpy/CSMSG01Y.cpy (24), app/cpy/COTTL01Y.cpy (27), app/jcl/DUSRSECJ.jcl (92), app/bms/COSGN00.bms (210); app/cpy-bms/COSGN00.CPY (152) read for the `I`/`O` field layout only. Targeted spans re-opened with `sed -n` in other units for S2 tracing: app/cbl/COMEN01C.cbl:82-90,134-140,180-183; app/cbl/COADM01C.cbl:86-94; app/cbl/COUSR01C.cbl:171-174; app/csd/CARDDEMO.CSD:249-254,378-386; app/catlg/LISTCAT.txt:3831,3868-3869. Unit artifacts read: analysis.md, flows.md, data-dictionary.md, questions.md (30 `▲ anomaly-candidate:` markers folded in; the marker provenance is carried in each finding's Source line as analysis.md / data-dictionary.md line numbers). Substrate lens run: `lens find COSGN00C`, `lens find USRSEC`, `lens neighbors app/cbl/COSGN00C.cbl::COSGN00C`, `lens impact app/cbl/COSGN00C.cbl::COSGN00C`, `lens neighbors app/csd/CARDDEMO.CSD::USRSEC`, `lens neighbors app/cbl/COSGN00C.cbl::WS-USRSEC-FILE`.

Stack instantiation used per class (COBOL/CICS/BMS/JCL):
- D1: every writer of `WS-ERR-FLG`, `EIBAID`, `WS-RESP-CD`, `SEC-USR-TYPE`/`CDEMO-USER-TYPE`, `USERIDI`/`PASSWDI` traced; BMS `ATTRB`/`INITIAL` of input fields checked for values that make a `SPACES OR LOW-VALUES` test unreachable.
- D2: read-add-REWRITE on VSAM (`READ UPDATE`/`REWRITE`, counters in commarea); lens `neighbors`/`impact` on the program and the USRSEC file node.
- D3: paragraphs whose name promises work but whose body is empty/constant (`CONTINUE`, `EXIT`, hardcoded result).
- D4: `OCCURS n`, `PIC 9(n)` bounds, BMS `LENGTH=` on credential fields, VSAM `KEYS`/`RECORDSIZE` in JCL.
- D5: `yy`/2-digit year, `(3:2)` substring of a 4-digit year, century pivots, date arithmetic on strings.
- D6: `PERFORM ... UNTIL/VARYING`, `STARTBR/READNEXT` browse loops, control-break flush at `AT END`.
- D7: `WHEN OTHER`, `ELSE` that swallows a value set, `RESP`/`RESP2` captured but not tested, `NOHANDLE`.
- D8: flags set but never read, duplicate `MOVE`s to the same target on one path, branches with asymmetric side effects.
- D9: `STARTBR` without `ENDBR`, `WRITEQ`/`READQ` TS/TD without delete, files opened by the program (CICS-managed files excluded).
- S1: `PIC X` password field, `IF <pwd> = <pwd>` clear comparison, in-stream `DD *` credentials in JCL, catalog `RACF`/`ENCRYPTION` flags, CSD `CONFDATA`/`CEDF` on the sign-on transaction.
- S2: how `SEC-USR-TYPE` reaches `CDEMO-USER-TYPE`, who tests the 88-levels `CDEMO-USRTYP-ADMIN`/`CDEMO-USRTYP-USER`, what the XCTL targets require as proof of sign-on, whether `EXEC CICS SIGNON`/`VERIFY PASSWORD` is used, CSD `RESSEC`/`CMDSEC`.
- S3: terminal input used as `RIDFLD`, in `PROGRAM()`/`DATASET()` names, dynamic SQL/command building; length/format validation before use.

## A-029 - Passwords stored and compared in clear text, case-folded (A-AUT-01)
- Alias: A-AUT-01
- Severity: CRITICAL
- Class: S1 Plaintext secrets
- Unit: authentication-and-session
- Location: [app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:132-136] [app/cbl/COSGN00C.cbl:221-223]
- What: the credential record holds the password as `05 SEC-USR-PWD PIC X(08).` (clear text, 8 bytes). The sign-on upper-cases the typed password (`MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD`, lines 135-136) and authenticates with a byte-for-byte compare `IF SEC-USR-PWD = WS-USER-PWD` (line 223). No hashing, no salting, no `EXEC CICS SIGNON`/`VERIFY PASSWORD`, no ESM call anywhere in the program (grep `SIGNON|VERIFY` hits only the paragraph name `SEND-SIGNON-SCREEN`).
- Impact: anyone who can read `USRSEC` (CICS `READ`, IDCAMS `PRINT`, the seed PS) holds every user's password. Case-folding makes `PassWord`, `password` and `PASSWORD` equivalent, shrinking the effective key space to upper-case 8-character strings.
- Remediation hint: replace the field compare with an ESM verification (`EXEC CICS VERIFY PASSWORD` / RACF) or store a salted hash; drop the `UPPER-CASE` on the password (keep it on the user id only).
- Confidence: ●
- Source: candidate (scanner, S1 line 223) + excavation markers (analysis.md:62,45,161,162)

## A-030 - Seed credentials in clear text in JCL, shared default password, unprotected credential datasets (A-AUT-02)
- Alias: A-AUT-02
- Severity: HIGH
- Class: S1 Plaintext secrets
- Unit: authentication-and-session
- Location: [app/jcl/DUSRSECJ.jcl:34-47] [app/jcl/DUSRSECJ.jcl:58-87] [app/catlg/LISTCAT.txt:3831] [app/catlg/LISTCAT.txt:3868-3869]
- What: `STEP01` loads ten users from in-stream `SYSUT1 DD *` data; per the `CSUSR01Y` layout (id 1-8, fname 9-28, lname 29-48, pwd 49-56, type 57) every record carries the password `PASSWORD` followed by the type letter (`PASSWORDA` / `PASSWORDU`). The job writes them to `AWS.M2.CARDDEMO.USRSEC.PS` with `DISP=(NEW,CATLG,DELETE)` and never deletes it after the `REPRO` (no post-delete step); the catalog snapshot shows the PS still catalogued and the KSDS with `RACF (NO)`, `PROTECTION-PSWD (NULL)`, `DATA SET ENCRYPTION (NO)`. `STEP02`/`STEP03` `DELETE`/`DEFINE`/`REPRO` the live KSDS with no CICS `CLOSE`/`OPEN` step and no scheduler guard.
- Impact: credentials for five admin and five user accounts are committed to source; a rerun wipes any user added online and resets everyone to the shared password; the clear-text seed remains readable on disk.
- Remediation hint: move seed data out of the repository (or ship hashed values), add a post-load delete of the PS, protect both datasets with the ESM, and gate the reload behind a CICS `CEMT SET FILE(USRSEC) CLOSED` step or an explicit environment-reset procedure.
- Confidence: ● (in-stream credentials, missing post-delete, delete/reload of the KSDS); ◐ that the catalog listing reflects the target environment
- Source: excavation markers (data-dictionary.md:56; analysis.md:132,133,171,172)

## A-031 - Session identity and privilege live only in the commarea; menus accept any non-empty commarea as proof of sign-on (A-AUT-03)
- Alias: A-AUT-03
- Severity: HIGH
- Class: S2 Authorization gaps
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:224-240] [app/cpy/COCOM01Y.cpy:25-28] [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94] [app/cbl/COMEN01C.cbl:180-183] [app/cbl/COUSR01C.cbl:171-174] [app/csd/CARDDEMO.CSD:385]
- What: on a successful compare COSGN00C copies `SEC-USR-TYPE` into `CDEMO-USER-TYPE` (line 227) and XCTLs to `COADM01C` or `COMEN01C` with `CARDDEMO-COMMAREA` (lines 230-240). It never issues `EXEC CICS SIGNON`, so no CICS/ESM user identity is established; `RESSEC(NO) CMDSEC(NO)` on `CC00` means transaction security cannot compensate. Both menus test only `IF EIBCALEN = 0` before trusting `DFHCOMMAREA(1:EIBCALEN)`; `CDEMO-USER-ID`/`CDEMO-USER-TYPE` are never re-validated against `USRSEC`, and the re-derivation `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` is commented out in `COMEN01C` (line 182) and `COUSR01C` (line 173). Downstream, `COMEN01C:136-137` enforces admin-only options purely from `CDEMO-USRTYP-USER` in the commarea.
- Impact: a task started with a crafted commarea (`CECI`, another program, a `START` with data) is treated as an authenticated admin; a user whose type is changed or who is deleted keeps their privilege for the life of the pseudo-conversation.
- Remediation hint: establish a real CICS sign-on (or re-read `USRSEC` on entry to privileged programs), or at minimum carry a tamper-evident token in the commarea and re-verify the user type before admin-only actions.
- Confidence: ● (COSGN00C side and the menu guards read in source); ◐ that a crafted-commarea entry is reachable in the target region (depends on region security, outside this unit)
- Source: manual (S2 trace) + excavation markers (analysis.md:77,174,177)

## A-032 - Unknown user type silently granted standard-user access (A-AUT-04)
- Alias: A-AUT-04
- Severity: MEDIUM
- Class: D7 Silent fallbacks
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:26-28]
- What: routing is `IF CDEMO-USRTYP-ADMIN ... ELSE XCTL PROGRAM('COMEN01C')`. The 88-level `CDEMO-USRTYP-USER VALUE 'U'` is declared but never tested in this program; blank, low-values, or any garbage in `SEC-USR-TYPE` (column 57 of a record loaded by `REPRO` without validation) falls into the `ELSE` and reaches the user menu.
- Impact: a malformed or partially written user record still logs in; no error surfaces to the user or operations.
- Remediation hint: `EVALUATE TRUE WHEN CDEMO-USRTYP-ADMIN ... WHEN CDEMO-USRTYP-USER ... WHEN OTHER` reject with a message and leave the user on the sign-on screen.
- Confidence: ●
- Source: excavation marker (analysis.md:67,165) + manual

## A-033 - RECEIVE MAP response ignored; READ failure reason discarded (A-AUT-05)
- Alias: A-AUT-05
- Severity: MEDIUM
- Class: D7 Silent fallbacks
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:110-118] [app/cbl/COSGN00C.cbl:252-256] [app/cbl/COSGN00C.cbl:43-44]
- What: `EXEC CICS RECEIVE MAP ... RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` (110-115) is followed directly by `EVALUATE TRUE` on `USERIDI`/`PASSWDI` (117-130); `WS-RESP-CD` is never tested after the RECEIVE, so a `MAPFAIL` or any other exception is processed as if data had arrived (the program then tests whatever `COSGN0AI` holds). After the file READ, `WHEN OTHER` (252-256) maps every non-0/non-13 response to the fixed text `'Unable to verify the User ...'`; `WS-REAS-CD` is written by both `RESP2` clauses and never read anywhere in the program. Raw literals `0`/`13` are used instead of `DFHRESP(NORMAL)`/`DFHRESP(NOTFND)` (221-247).
- Impact: a closed file (`CLOSEFIL` during batch), a disabled file, or an I/O error is indistinguishable to users and operators from a transient failure; a MAPFAIL produces a misleading `'Please enter User ID ...'` rather than a diagnostic.
- Remediation hint: test `WS-RESP-CD` after the RECEIVE (`DFHRESP(MAPFAIL)` -> re-send map); log or display `WS-RESP-CD`/`WS-REAS-CD` in the `WHEN OTHER` branch; use `DFHRESP()` symbolics.
- Confidence: ●
- Source: candidate (scanner, D7 line 252) + excavation markers (analysis.md:39,166,173)

## A-034 - Error flag written on three paths that never read it; inconsistent flagging between failure branches (A-AUT-06)
- Alias: A-AUT-06
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:91-94] [app/cbl/COSGN00C.cbl:138-140] [app/cbl/COSGN00C.cbl:241-256]
- What: `WS-ERR-FLG` has six writers (75 OFF; 92, 119, 124, 248, 253 -> `'Y'`) and exactly one reader, `IF NOT ERR-FLG-ON` at line 138. The write at line 92 (invalid AID) happens in `MAIN-PARA` on a path that never reaches line 138 (control falls to `RETURN` at 98). The writes at 248 and 253 happen inside `READ-USER-SEC-FILE`, i.e. after the only reader has already executed; nothing downstream tests the flag. Contradiction: the `'Wrong Password'` branch (241-246) does not set the flag while the sibling `WHEN 13`/`WHEN OTHER` branches do, with no observable difference.
- Impact: none at runtime today; the flag misleads maintainers into believing the failure branches are distinguished, and any future code that relies on `ERR-FLG-ON` after the READ will behave differently for a wrong password than for an unknown user.
- Remediation hint: either remove the dead writes or set the flag uniformly on every failure branch and test it before `RETURN`.
- Confidence: ●
- Source: manual (D8 flag trace)

## A-035 - "Please enter Password" branch practically unreachable: FSET password field pre-filled with underscores (A-AUT-07)
- Alias: A-AUT-07
- Severity: MEDIUM
- Class: D1 Unreachable / dead paths
- Unit: authentication-and-session
- Location: [app/bms/COSGN00.bms:175-180] [app/cbl/COSGN00C.cbl:123-127] [app/cbl/COSGN00C.cbl:223]
- What: `PASSWD DFHMDF ATTRB=(DRK,FSET,UNPROT) ... INITIAL='________'`. With `FSET` the MDT is on and the field is transmitted even when untouched, so an operator who types only a user id sends `'________'`, which is neither `SPACES` nor `LOW-VALUES`; the `WHEN PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES` branch (123-127) is bypassed and the underscores are upper-cased and compared as the password at line 223 (-> `'Wrong Password. Try again ...'`). The branch is reachable only if the operator explicitly erases the field (ERASE EOF), and a password shorter than 8 characters typed over the template leaves residual underscores in the compared value.
- Impact: misleading message for an empty password; short passwords fail unless all eight template characters are overtyped.
- Remediation hint: drop `INITIAL='________'` on `PASSWD` (or clear `PASSWDO` before every send) and keep the field `FSET` only if needed.
- Confidence: ◐ (BMS semantics inferred from the map definition; real-terminal behaviour not observed)
- Source: excavation marker (analysis.md:44,168) + manual (D1 hunt)

## A-036 - Inbound commarea declared but never consumed; uninitialised commarea returned on first entry; user id written to the commarea before authentication (A-AUT-08)
- Alias: A-AUT-08
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:64-67] [app/cbl/COSGN00C.cbl:80-83] [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COSGN00C.cbl:132-134] [app/cpy/COCOM01Y.cpy:19-44]
- What: `LK-COMMAREA ... DEPENDING ON EIBCALEN` is declared and never referenced in the PROCEDURE DIVISION; `EIBCALEN` serves only as a first-entry flag. `CARDDEMO-COMMAREA` (no `VALUE` clauses, never `INITIALIZE`d) is handed to `RETURN TRANSID COMMAREA(...)` on every leg, including the first one where nothing has been stored into it. `CDEMO-USER-ID` is assigned at line 134 (before the READ) and again at line 226 (after success), so on a failed attempt the returned commarea carries the unauthenticated user id.
- Impact: harmless today because COSGN00C itself ignores what comes back, but the round-tripped commarea is undefined on leg 1 and carries an unverified identity on failure paths; any future reader of the inbound commarea inherits both.
- Remediation hint: `INITIALIZE CARDDEMO-COMMAREA` on `EIBCALEN = 0`; move the `CDEMO-USER-ID` assignment out of line 134 (keep only line 226); remove or use `LK-COMMAREA`.
- Confidence: ●
- Source: excavation markers (analysis.md:25,45,167,170) + manual

## A-037 - Typed password re-transmitted to the terminal on every failed attempt (A-AUT-09)
- Alias: A-AUT-09
- Severity: MEDIUM
- Class: S1 Plaintext secrets
- Unit: authentication-and-session
- Location: [app/cpy-bms/COSGN00.CPY:78] [app/cpy-bms/COSGN00.CPY:146] [app/cbl/COSGN00C.cbl:151-157] [app/cbl/COSGN00C.cbl:241-246]
- What: the symbolic map is `MODE=INOUT`, so `PASSWDO PIC X(8)` (line 146) overlays `PASSWDI PIC X(8)` (line 78). After a failed compare the program re-sends `SEND MAP ... FROM(COSGN0AO)` without clearing the field; the bytes just received in `PASSWDI` therefore go back to the terminal in the (dark) `PASSWD` field.
- Impact: the clear password travels twice on the terminal link (and appears in any trace of the SEND), not only once on the RECEIVE. Combined with `CONFDATA(NO)` on `CC00` (see A-AUT-10) it is capturable.
- Remediation hint: `MOVE LOW-VALUES TO PASSWDO OF COSGN0AO` (or `SPACES`) before every `SEND-SIGNON-SCREEN` on a failure path.
- Confidence: ◐ (overlay and absence of a clear read in source; actual transmission depends on BMS suppressing only `LOW-VALUES` fields, which is standard but not verified on a terminal)
- Source: excavation marker (analysis.md:52,169)

## A-038 - Sign-on transaction not marked confidential; EDF enabled on the login program (A-AUT-10)
- Alias: A-AUT-10
- Severity: MEDIUM
- Class: S1 Plaintext secrets
- Unit: authentication-and-session
- Location: [app/csd/CARDDEMO.CSD:252] [app/csd/CARDDEMO.CSD:383-384] [app/cbl/COSGN00C.cbl:110-115]
- What: `DEFINE TRANSACTION(CC00)` carries `DUMP(YES) TRACE(YES) CONFDATA(NO)`; `DEFINE PROGRAM(COSGN00C)` carries `CEDF(YES)`. The user id and clear password received by `RECEIVE MAP` at lines 110-115 are therefore eligible for CICS trace entries and transaction dumps, and an EDF session on `CC00` can display the received map.
- Impact: passwords can leak into diagnostics that are routinely shared with support.
- Remediation hint: `CONFDATA(YES)` on `CC00` (and confirm the SIT `CONFDATA=HIDETC`), `CEDF(NO)` on `COSGN00C` outside development.
- Confidence: ◐ (CSD attributes read; effective behaviour depends on the region SIT, outside this unit)
- Source: excavation marker (analysis.md:16,175)

## A-039 - No brute-force protection and no authentication audit trail (A-AUT-11)
- Alias: A-AUT-11
- Severity: MEDIUM
- Class: S2 Authorization gaps
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:209-257] [app/cpy/CSUSR01Y.cpy:17-23]
- What: the sign-on performs a non-`UPDATE` `READ` and a compare; there is no failed-attempt counter, no lockout, no last-logon stamp, and no audit write of any kind (no `WRITE`, `REWRITE`, `WRITEQ`, `SYNCPOINT` or journal call in the program). `SEC-USER-DATA` has no field to carry such state (23 bytes of `SEC-USR-FILLER`). Distinct messages `'User not found. Try again ...'` (249) and `'Wrong Password. Try again ...'` (242) additionally let a caller enumerate valid ids.
- Impact: unlimited online guessing against 8-character upper-case passwords with an oracle for valid user ids, and no trace of who signed on or tried to.
- Remediation hint: single generic failure message; attempt counter/lockout (in the record or via the ESM); journal or TD-queue audit of attempts.
- Confidence: ●
- Source: excavation markers (analysis.md:65,70,163,164) + manual

## A-040 - Credentials capped at 8 upper-case characters (A-AUT-12)
- Alias: A-AUT-12
- Severity: LOW
- Class: D4 Hardcoded limits
- Unit: authentication-and-session
- Location: [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180] [app/cbl/COSGN00C.cbl:45-46] [app/cpy/CSUSR01Y.cpy:18-21]
- What: `USERID`/`PASSWD` map fields are `LENGTH=8`, working storage is `PIC X(08)`, the record is `PIC X(08)`, and both values are upper-cased. Nothing overflows (the map truncates), but the limit is fixed in four places and bounds the password space.
- Impact: passwords cannot exceed 8 characters or be case-sensitive; any move to enterprise identity (longer RACF ids, passphrases) requires touching the map, the program and the record layout together.
- Remediation hint: if the target keeps its own credential store, widen to a passphrase field (or a hash) and drop the case-folding; otherwise delegate to the ESM and remove the local limit.
- Confidence: ●
- Source: manual (D4 hunt) + excavation question (questions.md, 8-character identity model)

## A-041 - Invalid-key path re-sends an uncleared symbolic map without cursor mark (A-AUT-13)
- Alias: A-AUT-13
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:80-83] [app/cbl/COSGN00C.cbl:91-94] [app/cbl/COSGN00C.cbl:151-157] [app/csd/CARDDEMO.CSD:380]
- What: `MOVE LOW-VALUES TO COSGN0AO` and `MOVE -1 TO USERIDL` run only under `EIBCALEN = 0`. The `WHEN OTHER` AID branch (91-94) performs `SEND-SIGNON-SCREEN` with no clear, no `RECEIVE`, and no `-1`, then `SEND MAP ... FROM(COSGN0AO) ERASE CURSOR`. `COSGN0AI` has no `VALUE` clauses and `CC00` is `STORAGECLEAR(NO)`.
- Impact: inconsistent initialisation between the two paths that send the same map; whether residual task storage is ever transmitted in `USERIDO`/`PASSWDO` depends on compiler options not present under `app/`.
- Remediation hint: hoist the `LOW-VALUES` clear and the cursor mark into `SEND-SIGNON-SCREEN`.
- Confidence: ◐
- Source: excavation marker (analysis.md:34,176)

### Excavation markers folded - authentication-and-session
All 30 `▲ anomaly-candidate:` markers of retrospec/units/authentication-and-session/{analysis,data-dictionary,questions}.md were folded; the fragment carries the mapping in each finding's Source line as analysis.md / data-dictionary.md line numbers (analysis.md:62,45,161,162 -> A-AUT-01; data-dictionary.md:56, analysis.md:132,133,171,172 -> A-AUT-02; analysis.md:77,174,177 -> A-AUT-03; analysis.md:67,165 -> A-AUT-04; analysis.md:39,166,173 -> A-AUT-05; analysis.md:44,168 -> A-AUT-07; analysis.md:25,45,167,170 -> A-AUT-08; analysis.md:52,169 -> A-AUT-09; analysis.md:16,175 -> A-AUT-10; analysis.md:65,70,163,164 -> A-AUT-11; analysis.md:34,176 -> A-AUT-13; questions.md 8-character identity model -> A-AUT-12). A-AUT-06 is a manual finding with no marker.

---

## Cross-unit view

Dedup rule applied: same anchor + same class = one finding; otherwise both are kept and cross-linked. No two findings across the three fragments share an anchor, so nothing was merged at this step; the recurrences below are the same defect pattern at different sites.

| Recurring defect | Findings | Note |
|---|---|---|
| read-ADD-REWRITE on the shared account KSDS (`DISP=SHR`, `SHAREOPTIONS(2 3)`) with no program-level serialization | A-004 (A-INT-04), A-015 (A-TRP-03) | Both batch units write `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`; A-015 adds TCATBALF, which is outside the CICS close chain. |
| Abend via `CEE3ABD` without CLOSE, no checkpoint/restart, non-idempotent rerun (re-adds amounts) | A-011 (A-INT-11, D9), A-014 (A-TRP-02, D2) | Same operational hole in CBACT04C and CBTRN02C, judged under different classes by the respective fragments; kept separate. |
| Always-true outer `IF END-OF-FILE = 'N'` inside `PERFORM UNTIL END-OF-FILE = 'Y'` | A-002 (A-INT-02), A-027 (A-TRP-15) | Same construct in CBACT04C, CBTRN02C and CBTRN01C. In CBACT04C its dead ELSE carries the EOF flush (root cause of A-001); in the posting programs it is harmless. |
| Loop-tail handling around the EOF iteration | A-001 (A-INT-01), A-024 (A-TRP-12) | Opposite manifestations: last group never flushed vs. body run once more on the stale last record. |
| Dead `MOVE 8 TO APPL-RESULT` sentinel and duplicate unreferenced `FD-ACCT-DATA` | A-010 (A-INT-10), A-026 (A-TRP-14) | Shared program template across the batch programs. |
| Copy-paste I/O diagnostics naming or testing the wrong file | A-010 (d) (A-INT-10), A-025 (A-TRP-13) | `'ERROR OPENING DALY REJECTS FILE'` in CBACT04C; wrong status/message on CLOSE in CBTRN02C and CBTRN01C. |
| Numeric accumulators / counters with no `ON SIZE ERROR` | A-006 (A-INT-06), A-019 (A-TRP-07), A-020 (A-TRP-08) | Silent left truncation on overflow; A-019 also has a target narrower than its operands. |
| External input used unvalidated in arithmetic or a persisted key | A-012 (A-INT-12), A-028 (A-TRP-16) | JCL PARM in CBACT04C; DALYTRAN fields in CBTRN02C. Neither is an injection vector (no dynamic SQL/command). |
| Data-flow chain across units: unknown type/category codes -> junk TCATBAL rows -> DEFAULT re-pricing or abend | A-022 (A-TRP-10) -> A-007 (A-INT-07), A-009 (A-INT-09) | transaction-posting mints the rows that interest-calculation cannot price. |
| `TRAN-ID` uniqueness: producer and consumer | A-005 (A-INT-05), A-006 (A-INT-06) -> A-014 (A-TRP-02) | CBACT04C can emit colliding ids; CBTRN02C discovers the duplicate key last, after balances were updated. |
| S2 recorded as a gap (○) in both batch units | interest-calculation S2, transaction-posting S2 | Who may submit INTCALC / POSTTRAN is governed outside the repo (RACF, scheduler); see Coverage. |

Contrast worth noting (not a recurrence): on lookup misses CBACT04C fails loud (`INVALID KEY` -> DISPLAY -> abend, A-009 is the one designed fallback) whereas CBTRN02C swallows non-key I/O errors (A-013, A-017).

---

## Dismissed candidates

Kept verbatim from the fragments; these rows are what make the "91 candidates judged" figure auditable.

### interest-calculation (21 judged: 2 confirmed -> A-006, A-011; 19 dismissed)
| Class | Anchor | Snippet (short) | Reason dismissed |
|---|---|---|---|
| D4 | [app/cbl/CBACT04C.cbl:64] [app/cbl/CBACT04C.cbl:66] [app/cbl/CBACT04C.cbl:72] [app/cbl/CBACT04C.cbl:73] [app/cbl/CBACT04C.cbl:81] [app/cbl/CBACT04C.cbl:86] (6 rows) | `FD-TRANCAT-ACCT-ID PIC 9(11)`, `FD-TRANCAT-CD PIC 9(04)`, `FD-XREF-CUST-NUM PIC 9(09)`, `FD-XREF-ACCT-ID PIC 9(11)`, `FD-DIS-TRAN-CAT-CD PIC 9(04)`, `FD-ACCT-ID PIC 9(11)` | FD record-layout key fields mirroring the VSAM cluster definitions (KEYS(16 0) etc.); fixed-width record formats, not bounds that anything can exceed at runtime. |
| D4 | [app/cpy/CVTRA01Y.cpy:6] [app/cpy/CVTRA01Y.cpy:8] [app/cpy/CVTRA02Y.cpy:8] (3 rows) | `TRANCAT-ACCT-ID PIC 9(11)`, `TRANCAT-CD PIC 9(04)`, `DIS-TRAN-CAT-CD PIC 9(04)` | Copybook key fields of 50-byte VSAM records; same as above. |
| D4 | [app/cbl/CBACT04C.cbl:125] | `TWO-BYTES-BINARY PIC 9(4) BINARY` | Redefinition trick to render the second file-status byte as a number in 9910-DISPLAY-IO-STATUS; a halfword, not a limit. |
| D4 | [app/cbl/CBACT04C.cbl:164] | `DB2-MIL PIC 9(002)` | Two-digit hundredths from CURRENT-DATE positions 15-16, padded with `'0000'`; format field, not a limit. |
| D4 | [app/cbl/CBACT04C.cbl:172] | `WS-RECORD-COUNT PIC 9(09) VALUE 0` | Counter is never read (A-INT-10); a wrap at 10^9 records has no observable effect. |
| D5 | [app/cbl/CBACT04C.cbl:142] [app/cbl/CBACT04C.cbl:152] [app/cbl/CBACT04C.cbl:615] (3 rows) | `COB-YYYY PIC X(04)`, `DB2-YYYY PIC X(004)`, `MOVE COB-YYYY TO DB2-YYYY` | Regex hit on `YY`; both fields are 4-digit years copied verbatim from CURRENT-DATE; no 2-digit year, no century window, no date arithmetic. (Manual D5 finding A-INT-08 is a different issue.) |
| D9 | [app/cbl/CBACT04C.cbl:236] [app/cbl/CBACT04C.cbl:254] [app/cbl/CBACT04C.cbl:272] (3 rows) | `OPEN INPUT TCATBAL-FILE`, `OPEN INPUT XREF-FILE`, `OPEN INPUT DISCGRP-FILE` | Read-only files, each closed at 224-226 on the only normal exit; the abend exit leaves no state at risk. |
| D9 | [app/cbl/CBACT04C.cbl:309] | `OPEN OUTPUT TRANSACT-FILE` | Closed at 228 on the normal exit; on abend the JCL `DISP=(NEW,CATLG,DELETE)` [app/jcl/INTCALC.jcl:37] deletes the partial generation, so nothing leaks. |

### transaction-posting (32 judged: 0 confirmed; 32 dismissed)
| Class | Anchor | Snippet (short) | Reason dismissed |
|---|---|---|---|
| D4 | [app/cbl/CBTRN01C.cbl:73] [app/cbl/CBTRN01C.cbl:88] [app/cbl/CBTRN02C.cbl:88] [app/cbl/CBTRN02C.cbl:94] [app/cbl/CBTRN02C.cbl:96] | `FD-CUST-ID PIC 9(09)`, `FD-ACCT-ID PIC 9(11)` (x2), `FD-TRANCAT-ACCT-ID PIC 9(11)`, `FD-TRANCAT-CD PIC 9(04)` | 5 candidates: FILE SECTION key declarations that mirror the copybook keys exactly (ACCT-ID 9(11) CVACT01Y:5, TRANCAT-CD 9(04) CVTRA01Y:8, CUST-ID 9(09)); record-layout widths, not bounding limits. |
| D4 | [app/cpy/CVTRA05Y.cpy:7] [app/cpy/CVTRA05Y.cpy:11] [app/cpy/CVTRA06Y.cpy:7] [app/cpy/CVTRA06Y.cpy:11] | `TRAN-CAT-CD PIC 9(04)`, `TRAN-MERCHANT-ID PIC 9(09)`, `DALYTRAN-CAT-CD`, `DALYTRAN-MERCHANT-ID` | 4 candidates: fixed-width record fields of the 350-byte layouts, moved verbatim (425-436); no arithmetic or loop bound on them. |
| D4 | [app/cbl/CBTRN01C.cbl:133] [app/cbl/CBTRN02C.cbl:134] | `TWO-BYTES-BINARY PIC 9(4) BINARY` | 2 candidates: 2-byte work field used only to render one status byte as a number in the IO-STATUS display routine (714-727); cannot overflow. |
| D4 | [app/cbl/CBTRN01C.cbl:150-151] | `WS-XREF-READ-STATUS / WS-ACCT-READ-STATUS PIC 9(04)` | 2 candidates: flags holding 0 or 4 only (writers 170, 174, 233, 247). |
| D4 | [app/cbl/CBTRN02C.cbl:173] | `DB2-MIL PIC 9(002)` | 1 candidate: receives the 2-digit hundredths from FUNCTION CURRENT-DATE (700); exact width. |
| D4 | [app/cbl/CBTRN02C.cbl:181] | `WS-VALIDATION-FAIL-REASON PIC 9(04)` | 1 candidate: values written are 0/100/101/102/103/109; ample. |
| D4 | [app/cbl/CBTRN02C.cbl:185-186] | `WS-TRANSACTION-COUNT / WS-REJECT-COUNT PIC 9(09)` | 2 candidates: run counters for a daily file; 999,999,999 records per run is not a realistic bound and overflow would only affect the two DISPLAY lines (227-228) and the RC=4 test (>0 still true). |
| D5 | [app/cbl/CBTRN02C.cbl:151] [app/cbl/CBTRN02C.cbl:161] [app/cbl/CBTRN02C.cbl:694] | `COB-YYYY PIC X(04)`, `DB2-YYYY PIC X(004)`, `MOVE COB-YYYY TO DB2-YYYY` | 3 candidates: regex hit on "YY" inside 4-digit year fields; the timestamp path is full-century (FUNCTION CURRENT-DATE -> YYYY), no pivot, no 2-digit year. The real D5 issue in this unit is the string compare at 414 (A-TRP-09), which the scanner did not flag. |
| D9 | [app/cbl/CBTRN01C.cbl:254] [app/cbl/CBTRN01C.cbl:273] [app/cbl/CBTRN01C.cbl:291] [app/cbl/CBTRN01C.cbl:309] [app/cbl/CBTRN01C.cbl:327] [app/cbl/CBTRN01C.cbl:345] | six `OPEN INPUT ...` in CBTRN01C | 6 candidates: each OPEN has its CLOSE paragraph performed on the single normal path (188-193); the only earlier exits are the deliberate `Z-ABEND-PROGRAM` (CEE3ABD) calls, where z/OS end-of-task closes the DCBs. Not a leak. Three of these files are opened and never read - reported as D3 (A-TRP-11), not D9. |
| D9 | [app/cbl/CBTRN02C.cbl:238] [app/cbl/CBTRN02C.cbl:256] [app/cbl/CBTRN02C.cbl:275] [app/cbl/CBTRN02C.cbl:293] [app/cbl/CBTRN02C.cbl:311] [app/cbl/CBTRN02C.cbl:329] | `OPEN INPUT DALYTRAN`, `OPEN OUTPUT TRANSACT`, `OPEN INPUT XREF`, `OPEN OUTPUT DALYREJS`, `OPEN I-O ACCOUNT`, `OPEN I-O TCATBAL` | 6 candidates: all six closed at 221-226 on the single normal path; early exits are only `9999-ABEND-PROGRAM` (CEE3ABD U0999) which is the intended failure mode and lets the OS close the files. The `OPEN OUTPUT` mode on TRANSACT is a real problem but of class D8, reported as A-TRP-04. |

### authentication-and-session (38 judged: 2 confirmed -> A-029, A-033; 36 dismissed)
| Class | Anchor | Snippet (short) | Reason dismissed |
|---|---|---|---|
| D4 | [app/cbl/COSGN00C.cbl:67] | `OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN.` | Standard CICS variable-length commarea idiom; 32767 is the CICS commarea maximum, not an application limit. |
| D4 | [app/cpy/COCOM01Y.cpy:29] [app/cpy/COCOM01Y.cpy:33] [app/cpy/COCOM01Y.cpy:38] [app/cpy/COCOM01Y.cpy:41] | `CDEMO-PGM-CONTEXT PIC 9(01)`, `CDEMO-CUST-ID PIC 9(09)`, `CDEMO-ACCT-ID PIC 9(11)`, `CDEMO-CARD-NUM PIC 9(16)` (4 candidates) | Record-layout widths of commarea fields owned by other units; nothing in this unit writes or bounds them (COSGN00C only stores `ZEROS` into `CDEMO-PGM-CONTEXT`, line 228). |
| D4 | [app/cpy/CSDAT01Y.cpy:20-55] | 22 `PIC 9(02)`/`9(04)`/`9(06)`/`9(08)` date-time sub-fields (22 candidates) | Fixed-width components of `FUNCTION CURRENT-DATE` (YYYYMMDDhhmmsscc) and their display redefinitions; declarative widths, not loop/amount limits. |
| D5 | [app/bms/COSGN00.bms:51] | `INITIAL='mm/dd/yy'` | Placeholder text of a display-only header field, overwritten by `CURDATEO` at line 190 of COSGN00C. |
| D5 | [app/cbl/COSGN00C.cbl:188] | `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` | Truncation of a 4-digit `CURRENT-DATE` year for screen display only; no date arithmetic, comparison or persistence uses the 2-digit value. |
| D5 | [app/cbl/COSGN00C.cbl:190] | `MOVE WS-CURDATE-MM-DD-YY TO CURDATEO` | Same display path; `CURDATEO` is `ASKIP` output, never read back. |
| D5 | [app/cpy/CSDAT01Y.cpy:30] [app/cpy/CSDAT01Y.cpy:35] | `WS-CURDATE-MM-DD-YY`, `WS-CURDATE-YY PIC 9(02)` | Display-format group fed only from the 4-digit source above. |
| D5 | [app/cpy/CSDAT01Y.cpy:43] | `WS-TIMESTAMP-DT-YYYY PIC 9(04)` | Four-digit year field; pattern matched on `yyyy` substring; unused in this program. |
| D7 | [app/cbl/COSGN00C.cbl:91] | `WHEN OTHER` (EIBAID) | Not silent: sets `CCDA-MSG-INVALID-KEY` and re-sends the map; the dead flag write on this path is covered by A-AUT-06. |
| D7 | [app/cbl/COSGN00C.cbl:128] | `WHEN OTHER CONTINUE` (input check) | This is the success pass-through of an `EVALUATE TRUE` validation chain, not a swallowed value. |
| S1 | [app/bms/COSGN00.bms:174] | `INITIAL='Password    :'` | Screen label text, not a credential. |

Candidates judged: 38 (D4 27, D5 6, D7 3, S1 2). Confirmed: 2 (D7 line 252 -> A-AUT-05; S1 line 223 -> A-AUT-01). Dismissed: 36.

---

## Coverage

### (a) Per class, all three in-scope units summed

Mode = `coverage` in `retrospec/ledger/anomaly-candidates.json` (scanned / manual; D2 and D9 are `scanned` with a `graph_query`) plus what the fragments actually ran (every class was also hunted manually in every unit).

| Class | Mode | Candidates judged | Confirmed from candidates | Dismissed | Manually found | Verdict |
|---|---|---|---|---|---|---|
| D1 Unreachable / dead paths | manual (writers of every discriminating variable traced in all 3 units) | 0 | 0 | 0 | 3 | A-002 (A-INT-02) ●, A-027 (A-TRP-15) ●, A-035 (A-AUT-07) ◐ |
| D2 Non-atomic counters & IDs | scanned + graph (scanner: 0 hits in scope - its 2 D2 hits are in `statements`, out of scope; graph query run via substrate lens in all 3 units) + manual | 0 | 0 | 0 | 4 | A-004 (A-INT-04) ◐, A-005 (A-INT-05) ◐, A-014 (A-TRP-02) ●, A-015 (A-TRP-03) ◐; authentication-and-session: none found ● (only I/O is a non-UPDATE `READ` [app/cbl/COSGN00C.cbl:211-219]; no counter field in `COCOM01Y`/`CSUSR01Y`; lens `neighbors`/`impact` on `COSGN00C` and the `USRSEC` file node show no shared writer) |
| D3 Stub bodies | scanned (0 hits anywhere) + manual (paragraph name vs body) | 0 | 0 | 0 | 3 | A-003 (A-INT-03) ●, A-022 (A-TRP-10) ●, A-023 (A-TRP-11) ●; authentication-and-session: none found ● (all six paragraphs do the work their names promise [app/cbl/COSGN00C.cbl:73-257]) |
| D4 Hardcoded limits | scanned (`PIC 9(n)` / limit regex) + manual (arithmetic target widths, `ON SIZE ERROR`, BMS `LENGTH=`) | 57 | 1 | 56 | 4 | A-006 (A-INT-06) ●, A-007 (A-INT-07) ●/◐, A-019 (A-TRP-07) ●, A-020 (A-TRP-08) ◐, A-040 (A-AUT-12) ● |
| D5 Date & century handling | scanned (`YY`/century regex) + manual (CURRENT-DATE mapping, string date compares, PARM date) | 12 | 0 | 12 | 2 | A-008 (A-INT-08) ◐, A-021 (A-TRP-09) ●; authentication-and-session: none found ● (2-digit year is display-only, sourced from a 4-digit `CURRENT-DATE` [app/cbl/COSGN00C.cbl:179-190]) |
| D6 Loop-tail / last-record loss | manual (every `PERFORM UNTIL` loop read for EOF guard placement and pending work at exit) | 0 | 0 | 0 | 2 | A-001 (A-INT-01) ●, A-024 (A-TRP-12) ● (CBTRN01C); CBTRN02C: none found ●; authentication-and-session: none found ● (no `PERFORM UNTIL/VARYING`, no browse, no aggregation anywhere in the program [app/cbl/COSGN00C.cbl:72-257]) |
| D7 Silent fallbacks | scanned (`WHEN OTHER` regex: 3 hits, all in COSGN00C) + manual (every file-status / `INVALID KEY` / `RESP` test inspected) | 3 | 1 | 2 | 4 | A-009 (A-INT-09) ●, A-013 (A-TRP-01) ●, A-017 (A-TRP-05) ●, A-032 (A-AUT-04) ●, A-033 (A-AUT-05) ● |
| D8 Dead or contradictory logic | manual (flags set but never read, dead stores, duplicate data-names, diagnostics vs tested status, OPEN mode vs comment) | 0 | 0 | 0 | 8 | A-010 (A-INT-10) ●, A-016 (A-TRP-04) ●, A-018 (A-TRP-06) ●, A-025 (A-TRP-13) ●, A-026 (A-TRP-14) ●, A-034 (A-AUT-06) ●, A-036 (A-AUT-08) ●, A-041 (A-AUT-13) ◐ |
| D9 Resource leaks / unclosed handles | scanned (`OPEN` regex) + graph (lens `neighbors` on File nodes; no queue/browse nodes) + manual (CLOSE paragraphs vs `CEE3ABD` exits) | 17 | 1 | 16 | 0 | A-011 (A-INT-11) ◐; transaction-posting: none found ● (all OPENs paired with CLOSE on the normal path; only exits are deliberate CEE3ABD abends); authentication-and-session: none found ● (no `STARTBR`/`WRITEQ`/`READQ`; the single `READ` is against a CICS-managed file; lens shows no queue or browse nodes on `COSGN00C`) |
| S1 Plaintext secrets | scanned (`password|passwd|pwd|secret|...` regex) + grep `PASSWORD|PASSWD|PWD|SECRET|USER=` over each unit's files + manual (clear compare, in-stream JCL, catalog flags, CSD `CONFDATA`/`CEDF`) | 2 | 1 | 1 | 3 | A-029 (A-AUT-01) ●, A-030 (A-AUT-02) ●, A-037 (A-AUT-09) ◐, A-038 (A-AUT-10) ◐; interest-calculation: none found ● (grep over the six unit files: no hit; JCL carries only dataset names and `NOTIFY=&SYSUID`); transaction-posting: none found ● (grep over the 9 unit files) |
| S2 Authorization gaps | manual (role/identity checks, `PROCEDURE DIVISION USING`, XCTL proof-of-sign-on, CSD `RESSEC`/`CMDSEC`, CA7 owner, RACF) | 0 | 0 | 0 | 2 | A-031 (A-AUT-03) ●, A-039 (A-AUT-11) ●; interest-calculation: none found ○ (batch program with no caller identity or role test anywhere in 1-652; who may submit INTCALC and REWRITE the account master is governed outside the repo - JCL submission rights / RACF dataset profiles / scheduler - none of which is present; a gap, not a defect); transaction-posting: none found ○ (batch job; governance = CA7 trigger chain CLOSEFIL -> CBPAUP0J -> POSTTRAN [app/scheduler/CardDemo.ca7:70] with `OWNER= *NONE*` [app/scheduler/CardDemo.ca7:89]; RACF dataset/job-class profiles are not in the repository; who may submit POSTTRAN outside the scheduler chain cannot be determined from the source) |
| S3 Injection & unvalidated input | scanned (SQL/command concat regex: 0 hits in scope) + manual (`NUMERIC`/format tests on external input, `RIDFLD`, dynamic names) | 0 | 0 | 0 | 2 | A-012 (A-INT-12) ●, A-028 (A-TRP-16) ◐; authentication-and-session: none found ● (terminal input is used only as a fixed 8-byte `RIDFLD` key after `UPPER-CASE` [app/cbl/COSGN00C.cbl:132-136] [app/cbl/COSGN00C.cbl:211-219]; XCTL targets and `DATASET` name are literals [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:232] [app/cbl/COSGN00C.cbl:237]; no SQL, no dynamic command) |
| **Total** | | **91** | **4** | **87** | **37** | **41 findings** |

The two S2 `○` cells are gaps (governance outside the repository), not clean bills.

### (b) Per unit x class matrix

| Unit | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | D9 | S1 | S2 | S3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| interest-calculation | A-002 ● | A-004 ◐, A-005 ◐ | A-003 ● | A-006 ●, A-007 ●/◐ | A-008 ◐ | A-001 ● | A-009 ● | A-010 ● | A-011 ◐ | none found ● | none found ○ | A-012 ● |
| transaction-posting | A-027 ● | A-014 ●, A-015 ◐ | A-022 ●, A-023 ● | A-019 ●, A-020 ◐ | A-021 ● | A-024 ● (CBTRN01C); CBTRN02C none found ● | A-013 ●, A-017 ● | A-016 ●, A-018 ●, A-025 ●, A-026 ● | none found ● | none found ● | none found ○ | A-028 ◐ |
| authentication-and-session | A-035 ◐ | none found ● | none found ● | A-040 ● | none found ● | none found ● | A-032 ●, A-033 ● | A-034 ●, A-036 ●, A-041 ◐ | none found ● | A-029 ●, A-030 ●, A-037 ◐, A-038 ◐ | A-031 ●, A-039 ● | none found ● |

### Candidates not judged

- 704 scanner candidates in the 12 declared out-of-scope units (`retrospec/ledger/judge-plan.json`: 14 packets - `user-administration.j1` 60, `menu-navigation.j1` 22, `card-management.j1`+`.j2` 15+50, `account-management.j1`+`.j2` 69+48, `transaction-inquiry.j1` 49, `bill-payment.j1` 16, `customer-data-management.j1` 62, `transaction-type-reference.j1` 58, `authorization-processing.j1` 124, `statements.j1` 30, `reporting.j1` 74, `batch-orchestration.j1` 27) were not judged because those units are out of scope by declaration (`analysis.scope_units`). This includes the only 2 D2 scanner hits in the whole universe (`statements`).
- 560 candidates in `_unassigned.j1` (files attributed to no unit: app/catlg/LISTCAT.txt, app/cbl/CSUTLDTC.cbl, app/app-vsam-mq/cbl/*, app/app-transaction-type-db2/cpy/*, app/cpy/CSSTRPFY.cpy, app/cpy/CSUTLDPY.cpy, app/app-transaction-type-db2/jcl/TRANEXTR.jcl) were not judged; `_unassigned` is not one of the 15 units.
- Total: 1264 of 1355 candidates not judged; 91 judged.

### Graph queries run (D2 / D9)

- Catalog queries (`anomaly-candidates.json`): D2 `functions that read then write the same shared counter/id field without locking`; D9 `files/cursors/queues opened on a path that can return or exit before the matching close`. The catalog marks their graph coverage `pending (host runs the substrate lens)`; the fragments discharged them per unit with the substrate lens:
  - interest-calculation: `parse.sh lens find CBACT04C`, `lens neighbors app/cbl/CBACT04C.cbl::CBACT04C`, `lens impact app/cbl/CBACT04C.cbl::CBACT04C` (impact radius INTCALC.jcl STEP15 only). D2: graph returned no hit; A-004/A-005 found by reading READ/ADD/REWRITE and the `TRAN-ID` STRING. D9: 5 OPEN candidates judged, 1 confirmed (A-011).
  - transaction-posting: `lens find CBTRN02C` (125 nodes), `lens neighbors app/cbl/CBTRN02C.cbl::CBTRN02C` (129 declares edges: 6 File nodes, 25 paragraphs), `lens impact` (POSTTRAN.jcl STEP15 only dependent). D2: lens neighbors on ACCOUNT-FILE, TCATBAL-FILE, TRANSACT-FILE File nodes, 0 scanner hits, A-014/A-015 by manual read of 2700/2800/2900. D9: 12 OPEN candidates, all with CLOSE paragraphs, none confirmed.
  - authentication-and-session: `lens find COSGN00C`, `lens find USRSEC`, `lens neighbors app/cbl/COSGN00C.cbl::COSGN00C`, `lens impact app/cbl/COSGN00C.cbl::COSGN00C`, `lens neighbors app/csd/CARDDEMO.CSD::USRSEC`, `lens neighbors app/cbl/COSGN00C.cbl::WS-USRSEC-FILE`. D2 and D9: no shared writer, no queue or browse nodes; none found ●.

---

## Merge record

Fragments merged (one per in-scope unit, produced by the per-unit judge packets):
- retrospec/ledger/anomaly-judgments/interest-calculation.md (A-INT-01..12 -> A-001..A-012)
- retrospec/ledger/anomaly-judgments/transaction-posting.md (A-TRP-01..16 -> A-013..A-028)
- retrospec/ledger/anomaly-judgments/authentication-and-session.md (A-AUT-01..13 -> A-029..A-041)

No finding was re-graded, merged away, dropped or added at merge. Severity, class, confidence glyph, anchors, `What`/`Impact`/`Remediation hint` text and Source lines are the fragments' own; the only additions are the global `A-NNN` ids, the `Alias:` lines, the `See also:` cross-links, and the two tables above. Three fragment anchors written as comma lists (`CBACT04C.cbl:394-395,495`; `COSGN00C.cbl:132-136,211-219`; `COSGN00C.cbl:39,232,237`) were split into standard single-span anchors after re-opening the files and confirming the cited lines; no line number was changed.
