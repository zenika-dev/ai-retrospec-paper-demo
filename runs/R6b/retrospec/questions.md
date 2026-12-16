# RetroSpec open questions

Lifecycled from the unit `questions.md` artifacts (unit: `interest-calculation`).
Answers flow back in `integrate` mode with provenance; answered statements carry
`● (expert: Q-NNN)` — never a bare `●`. See `.specify/extensions/retrospec/commands/questions.md`.

---

## Q-001 — Does the interest posting deliberately zero the account's cycle credit/debit counters?
- Status: OPEN
- Context: `1050-UPDATE-ACCOUNT` zeroes `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT` in addition to posting `ACCT-CURR-BAL += WS-TOTAL-INT` [app/cbl/CBACT04C.cbl:350-354, 112]. Fields defined in `CVACT01Y` (outside this unit).
- Affects: interest-calculation/analysis.md (update-account step); specs (account lifecycle).
- Impact if unanswered: account-field semantics stay `○`; a rewrite may keep or drop the zeroing on a guess.
- Answer: _(human writes here)_
- Answered by: _()

## Q-002 — Is "TCATBALF is sorted by account, and one account's lines are consecutive" an external contract the batch relies on?
- Status: OPEN
- Context: the reader moves on the next `TRANCAT-ACCT-ID` only, never re-reading the current line — so it depends on continuity [app/cbl/CBACT04C.cbl:188-222]. Source of the sort (the upstream `TCATBALF` job) is outside this unit [app/jcl/INTCALC.jcl:27-28].
- Affects: interest-calculation/flows.md (read loop); the batch contract.
- Impact if unanswered: the loop's invariant is unowned; a rewrite may silently reorder and drop lines.
- Answer: _(human writes here)_
- Answered by: _()

## Q-003 — Is the interest-period monthly, with an annual APR stored in `DIS-INT-RATE`?
- Status: OPEN
- Context: `/ DIVIDE 1200` implies monthly accrual of an annual rate [app/cbl/CBACT04C.cbl:464-465]; the seed rows carry `15.00` / `25.00`-shaped values [app/data/ASCII/discgrp.txt:1-4], but see Q-008 — the rate bytes are not clean digits. A daily-accrual path is not visible in this unit.
- Affects: interest-calculation/data-dictionary.md (DIS-INT-RATE); any reworked accrual.
- Impact if unanswered: the divisor and rate unit are assumed, not established.
- Answer: _(human writes here)_
- Answered by: _()

## Q-004 — Which downstream job consumes the `SYSTRAN(+1)` interest-posting records?
- Status: OPEN
- Context: this program writes `TRAN-TYPE-CD '01'` / `TRAN-CAT-CD '05'` (interest) lines to a fresh generation of `SYSTRAN` [app/cbl/CBACT04C.cbl:482-484]; the consumer is outside this unit [app/jcl/INTCALC.jcl:37-41].
- Affects: the end of the interest transaction's life; specs (transaction lifecycle).
- Impact if unanswered: the postings could be treated as terminal when they are an input to another stage.
- Answer: _(human writes here)_
- Answered by: _()

## Q-005 — What is the intended role of the `ZEROAPR` disclosure group?
- Status: OPEN
- Context: `ZEROAPR` exists in the seed and the VSAM file [app/data/ASCII/discgrp.txt:35-51] but `CBACT04C` only ever falls back to `DEFAULT`; it is not selected on the normal path [app/cbl/CBACT04C.cbl:436-439].
- Affects: the disclosure-group model; specs (rate assignment).
- Impact if unanswered: a rate group may be orphaned or mis-assigned in a rewrite.
- Answer: _(human writes here)_
- Answered by: _()

## Q-006 — Is `app/data/ASCII/discgrp.txt` the seed loaded into PS `AWS.M2.CARDDEMO.DISCGRP.PS`?
- Status: OPEN
- Context: `DISCGRP.jcl` builds the VSAM from the PS; the ASCII→PS conversion is not in this unit — the seed file's role is assumed [app/jcl/DISCGRP.jcl:54-61]; [app/data/ASCII/discgrp.txt:1-51].
- Affects: interest-calculation/data-dictionary.md (DIS-GROUP seed provenance).
- Impact if unanswered: the seed is taken on faith; a build fix could target the wrong file.
- Answer: _(human writes here)_
- Answered by: _()

## Q-007 — Is the `XREFFIL1` DD (CARDXREF alternate-index path) required for the alternate-key read, or vestigial?
- Status: OPEN
- Context: `READ ... VALID KEY` on `XREFFILE` is keyed by `FD-XREF-ACCT-ID` [app/cbl/CBACT04C.cbl:393-398]; the JCL defines `XREFFIL1` as the `.AIX.PATH` [app/jcl/INTCALC.jcl:31-32].
- Affects: the card-number lookup; the JCL contract.
- Impact if unanswered: a deploy may drop the DD and the lookup silently degrades/abends.
- Answer: _(human writes here)_
- Answered by: _()

## Q-008 — Why does every seed row carry `{` as byte 22, inside `DIS-INT-RATE`?
- Status: OPEN
- Context: byte 22 (last byte of `DIS-INT-RATE`, cols 17-22) is `{` in all 51 rows [app/data/ASCII/discgrp.txt:1-51]; per `CVTRA02Y` that makes the rate a signed numeric containing `{` [app/cpy/CVTRA02Y.cpy:9]. If `DISCGRP.jcl` REPRO loads the rows verbatim, the rate bytes contain a non-digit [app/jcl/DISCGRP.jcl:61]. The "annual 15.00/25.00" reading is unproven against the real data path.
- Affects: interest-calculation/analysis.md (rate reading, `○`); specs (rate loading).
- Impact if unanswered: the rate is read as a guess; a load- vs data-artifact distinction decides whether a conversion is needed.
- Answer: _(human writes here)_
- Answered by: _()

## Q-009 — How does the reference compiler treat `IF ... = '00' OR '23'` (literal on the right of OR)?
- Status: OPEN
- Context: a bare quoted literal as an `OR` disjunct is not a standard valid COBOL condition [app/cbl/CBACT04C.cbl:422]. Whether it is rejected, the second disjunct collapses to a constant (test effectively `= '00'` only), or accepted as non-standard is not resolvable from source.
- Affects: interest-calculation/analysis.md + flows.md (DEFAULT fallback, `●`/`○`).
- Impact if unanswered: the `'23'`-tolerance underpinning the fallback is unanchored.
- Answer: _(human writes here)_
- Answered by: _()

## Q-010 — Is the `1100-GET-ACCT-DATA` keyed read (no `KEY IS` phrase) the supported pattern on this platform?
- Status: OPEN
- Context: `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` has no `KEY IS`, unlike the parallel `1110` which does [app/cbl/CBACT04C.cbl:373-376] vs [app/cbl/CBACT04C.cbl:395]; it runs right after `MOVE TRANCAT-ACCT-ID TO FD-ACCT-ID` [app/cbl/CBACT04C.cbl:202]. Keyed-by-file-key vs positional read is not provable from source.
- Affects: interest-calculation/analysis.md + flows.md (account fetch).
- Impact if unanswered: a latent positional-read defect may be missed or a valid idiom "fixed" into a fault.
- Answer: _(human writes here)_
- Answered by: _()

## Q-011 — What timestamp precision does the target DB2/`TIMESTAMP` column expect?
- Status: OPEN
- Context: `DB2-MIL` is `PIC 9(002)` filled from `COB-MIL PIC X(02)`; the shape built is `YYYY-MM-DD-HH.MIN.SS.MM0000`, which diverges from the source comment `EEEE-MM-DD-UU.MM.SS.HH0000` [app/cbl/CBACT04C.cbl:141-165, 613-624]. The last 5 millisecond digits land in `COB-REST X(05)` and are not captured into the DB2 fields [app/cbl/CBACT04C.cbl:149, 614].
- Affects: interest-calculation/data-dictionary.md (TS fields) + entities.md (timestamp shape).
- Impact if unanswered: `TRAN-ORIG-TS` / `TRAN-PROC-TS` could post in a shape the column rejects or truncates.
- Answer: _(human writes here)_
- Answered by: _()

## Q-012 — Should `1400-COMPUTE-FEES` (stub "To be implemented") be treated as a known gap in this release?
- Status: OPEN
- Context: the paragraph is a stub called on the interest path [app/cbl/CBACT04C.cbl:518-520]; the JCL lists it [app/jcl/INTCALC.jcl:20].
- Affects: specs (fee feature); the anomaly list.
- Impact if unanswered: a fee feature may be reported complete when it is a stub.
- Answer: _(human writes here)_
- Answered by: _()

---
<!-- unit: transaction-posting (packet transaction-posting.p1) -->

## Q-013 — What is CBTRN01C's operational role?
- Status: OPEN
- Context: header claims "Post the records from daily transaction file", yet it opens all six files INPUT, never writes, does no validation, and is invoked by no JCL in this unit's packet [app/cbl/CBTRN01C.cbl:5, 254-359]; [app/jcl/POSTTRAN.jcl:23].
- Affects: transaction-posting/analysis.md (role of CBTRN01C); the anomaly list.
- Impact if unanswered: a program may be reported as the posting path when it is read-only or dead code.
- Answer: _(human writes here)_
- Answered by: _()

## Q-014 — What supplies the `AWS.M2.CARDDEMO.DALYTRAN.PS` input (and its `.PS.INIT` seed)?
- Status: OPEN
- Context: POSTTRAN and TRANFILE consume it but no step in this unit produces it [app/jcl/POSTTRAN.jcl:30-31]; [app/jcl/TRANFILE.jcl:69-70].
- Affects: transaction-posting/flows.md (input provenance).
- Impact if unanswered: the daily-transaction feed is assumed; a rework may target the wrong source.
- Answer: _(human writes here)_
- Answered by: _()

## Q-015 — In COMBTRAN, do the two `SORTIN` DDs (BKUP(0) then SYSTRAN(0)) override or concatenate?
- Status: OPEN
- Context: two `SORTIN` DD statements point at `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` and `AWS.M2.CARDDEMO.SYSTRAN(0)` [app/jcl/COMBTRAN.jcl:23-26].
- Affects: transaction-posting/flows.md (combine step).
- Impact if unanswered: the union of inputs could silently drop one source.
- Answer: _(human writes here)_
- Answered by: _()

## Q-016 — Is the partial-post state after a 109 account-REWRITE failure intentional?
- Status: OPEN
- Context: the TCATBAL write has already committed when the account REWRITE fails reason 109; the program sets a reason code (no abend, no reject) yet still writes the transaction master [app/cbl/CBTRN02C.cbl:440-442, 545-560].
- Affects: transaction-posting/analysis.md (error handling); specs (posting atomicity).
- Impact if unanswered: a rewrite may "fix" the ordering and change posted balances.
- Answer: _(human writes here)_
- Answered by: _()

## Q-017 — Is `ACCT-EXPIRAION-DATE` string-comparable to a DB2 timestamp's first 10 bytes?
- Status: OPEN
- Context: the expiry comparison truncates a DB2 timestamp to `YYYY-MM-DD` and string-compares [app/cbl/CBTRN02C.cbl:414].
- Affects: transaction-posting/analysis.md (expiry validation).
- Impact if unanswered: an expiry gate may be wrong if the date form differs.
- Answer: _(human writes here)_
- Answered by: _()

## Q-018 — What is the exact PIC/offset of `TRAN-CAT-BAL` inside the TCATBAL record?
- Status: OPEN
- Context: within this unit it appears only in the opaque `FD-FD-TRAN-CAT-DATA PIC X(33)` half; the concrete layout is declared in a copybook outside the unit [app/cbl/CBTRN02C.cbl:97, 504-508, 527].
- Affects: transaction-posting/data-dictionary.md (TCATBAL); any rewrite of the balance posting.
- Impact if unanswered: the balance field offset is assumed, not established.
- Answer: _(human writes here)_
- Answered by: _()

## Q-019 — Is the signed `DALYTRAN-AMT` convention (credit +, debit −) consistent with `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`?
- Status: OPEN
- Context: the posting nets the amount into the running balance [app/cbl/CBTRN02C.cbl:508, 527, 548-552]; some TYPE-CODEs may encode direction in the code rather than the sign.
- Affects: transaction-posting/analysis.md (amount arithmetic); specs (posting math).
- Impact if unanswered: debits may mis-post as credits (or vice versa) in a rework.
- Answer: _(human writes here)_
- Answered by: _()

## Q-020 — What are the valid `TYPE-CD` (2) and `CAT-CD` (4) values, and does TYPE-CD dictate amount sign?
- Status: OPEN
- Context: the record carries `DALYTRAN-TYPE-CD PIC X(2)` and `DALYTRAN-CAT-CD PIC 9(4)` [app/cpy/CVTRA06Y.cpy:7-10]; sign handling seen at [app/cbl/CBTRN02C.cbl:548-552]. The value domain is outside this unit.
- Affects: transaction-posting/data-dictionary.md (type/category codes).
- Impact if unanswered: the code→direction mapping is unanchored.
- Answer: _(human writes here)_
- Answered by: _()

## Q-021 — Is the DALYREJS.jcl comment a copy-paste leftover?
- Status: OPEN
- Context: the step defines the `AWS.M2.CARDDEMO.DALYREJS` GDG but comments "DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS" [app/jcl/DALYREJS.jcl:18-29].
- Affects: transaction-posting/flows.md (rejects file step).
- Impact if unanswered: the step's purpose may be misread as a destructive delete.
- Answer: _(human writes here)_
- Answered by: _()

## Q-022 — Is `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` produced by an out-of-unit backup step, and can it hold already-REPRO'd or never-posted TRAN-IDs?
- Status: OPEN
- Context: COMBTRAN sorts BKUP(0) into the combined stream [app/jcl/COMBTRAN.jcl:23-24, 48].
- Affects: transaction-posting/flows.md (combine); specs (idempotency).
- Impact if unanswered: re-REPRO of stale IDs may create duplicate transactions.
- Answer: _(human writes here)_
- Answered by: _()

## Q-023 — `OPEN OUTPUT` on a `DISP=SHR` transaction-master VSAM: truncate, ABEND, or append?
- Status: OPEN
- Context: CBTRN02C `OPEN OUTPUT`s the master KSDS while the JCL uses `DISP=SHR` against an existing dataset [app/cbl/CBTRN02C.cbl:256]; [app/jcl/POSTTRAN.jcl:28-29].
- Affects: transaction-posting/analysis.md (master open); specs (posting).
- Impact if unanswered: a live master could be truncated or the open may ABEND — both are posting-critical.
- Answer: _(human writes here)_
- Answered by: _()

## Q-024 — What guarantees POSTTRAN is run once per `DALYTRAN.PS` (no double-post)?
- Status: OPEN
- Context: re-running would re-ADD amounts to TCATBAL and ACCOUNT [app/cbl/CBTRN02C.cbl:508, 527, 547-552]; no in-unit rotation/dependency control is visible [app/jcl/POSTTRAN.jcl:23-42].
- Affects: transaction-posting/analysis.md (idempotency); specs (batch control).
- Impact if unanswered: double-posting of balances is possible and unguarded by the code.
- Answer: _(human writes here)_
- Answered by: _()

## Q-025 — Is `TRAN-PROC-TS` a DB2 TIMESTAMP or a custom string, and does any consumer parse it as DB2?
- Status: OPEN
- Context: the 26-byte `TRAN-PROC-TS` is built with `DB2-REST '0000'` and `DB2-MIL 9(002)` [app/cbl/CBTRN02C.cbl:149, 159-174, 692-705]; the DB2 format expects `...HH0000`.
- Affects: transaction-posting/data-dictionary.md (PROC-TS); the AIX sort key.
- Impact if unanswered: the alternate index sorts on a field whose type is unestablished.
- Answer: _(human writes here)_
- Answered by: _()

---
<!-- unit: authentication-and-session (packet authentication-and-session.p1) -->

## Q-026 — Is the credential comparison plaintext, or is a hash/key expected?
- Status: OPEN
- Context: `SEC-USR-PWD PIC X(08)` is compared verbatim to the input, and the seed job writes it verbatim (`PASSWORD`) [app/cbl/COSGN00C.cbl:223]; [app/cpy/CSUSR01Y.cpy:21]; [app/jcl/DUSRSECJ.jcl:35-44].
- Affects: authentication-and-session/analysis.md (credential check); specs (auth).
- Impact if unanswered: a rewrite may assume the wrong storage form and break sign-on.
- Answer: _(human writes here)_
- Answered by: _()

## Q-027 — Is any attempt counter, lockout, or password-expiry policy intended?
- Status: OPEN
- Context: none of the 9 unit files implements it; sign-on re-prompts after any failure with no state [app/cbl/COSGN00C.cbl:211-257].
- Affects: specs (auth hardening); the anomaly list.
- Impact if unanswered: the absence of lockout may be read as design when it may be a gap.
- Answer: _(human writes here)_
- Answered by: _()

## Q-028 — Which CICS file / VSAM cluster does the literal `WS-USRSEC-FILE` `'USRSEC  '` resolve to?
- Status: OPEN
- Context: the program READs by that literal name [app/cbl/COSGN00C.cbl:39, 212]; only the batch cluster `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` is visible in the seed job [app/jcl/DUSRSECJ.jcl:64]; the File-Control mapping is not in this unit.
- Affects: authentication-and-session/entities.md (USRSEC); the runtime contract.
- Impact if unanswered: the lookup may silently target the wrong/missing cluster.
- Answer: _(human writes here)_
- Answered by: _()

## Q-029 — Are there intended downstream targets or extra `SEC-USR-TYPE` values beyond `A`/`U`?
- Status: OPEN
- Context: sign-on XCTL's `COADM01C` for `A`, `COMEN01C` otherwise [app/cbl/COSGN00C.cbl:230-239]; 88-levels define only `A`/`U` [app/cpy/COCOM01Y.cpy:27-28].
- Affects: authentication-and-session/flows.md (dispatch); the role model.
- Impact if unanswered: other user types or destinations may be dropped in a rework.
- Answer: _(human writes here)_
- Answered by: _()

## Q-030 — Is `DFHCOMMAREA` expected to be RECEIVED from any calling program?
- Status: OPEN
- Context: declared `EIBCALEN`-dependent in LINKAGE, but the flow only *sends* it via `XCTL` and *returns* it on `CICS RETURN` [app/cbl/COSGN00C.cbl:65-67, 98-102, 231-239].
- Affects: authentication-and-session/analysis.md (commarea contract).
- Impact if unanswered: the receive path may be wrongly assumed or wrongly removed.
- Answer: _(human writes here)_
- Answered by: _()

## Q-031 — Is the second "thank-you" constant (`CCDA-THANK-YOU`) vestigial or used by another program?
- Status: OPEN
- Context: two constants exist, only `CCDA-MSG-THANK-YOU` is used by COSGN00C [app/cpy/CSMSG01Y.cpy:18]; [app/cpy/COTTL01Y.cpy:23]; [app/cbl/COSGN00C.cbl:89].
- Affects: the message catalog; the anomaly list.
- Impact if unanswered: a duplicate constant is either dead code or a latent message path.
- Answer: _(human writes here)_
- Answered by: _()

## Q-032 — Are the map's `EXTATT=YES` / `TIOAPFX=YES` actually consumed by COSGN00C?
- Status: OPEN
- Context: the map sets both on `COSGN00`, but no `DFHATTR` COPY is enabled in the program [app/bms/COSGN00.bms:20, 24]; [app/cbl/COSGN00C.cbl:59].
- Affects: authentication-and-session/analysis.md (map/attribute coupling).
- Impact if unanswered: removing the copy would be a no-op or a fault depending on intent.
- Answer: _(human writes here)_
- Answered by: _()

## Q-033 — Is the password field's "masked" look enforced only by the half-bright attribute?
- Status: OPEN
- Context: `PASSWD` is `ATTRB=(DRK,FSET,UNPROT)` with fixed width 8 and no `MASKED`/`DRKEYW` BMS attribute [app/bms/COSGN00.bms:175-180].
- Affects: the sign-on screen; the anomaly list.
- Impact if unanswered: the password echo behavior is assumed, not established.
- Answer: _(human writes here)_
- Answered by: _()

## Q-034 — Is the stored password value guaranteed upper-cased at write time?
- Status: OPEN
- Context: sign-on compares upper-cased input to the stored value, but the store is written upper-case (`PASSWORD`) by the seed outside this unit [app/cbl/COSGN00C.cbl:135-136]; [app/cpy/CSUSR01Y.cpy:21].
- Affects: authentication-and-session/analysis.md (case handling); specs (auth).
- Impact if unanswered: a case-mismatch between store and compare breaks sign-on for non-uppercased entries.
- Answer: _(human writes here)_
- Answered by: _()

## Q-035 — Is the 23-byte `SEC-USR-FILLER` purely structural, or reserved for future fields?
- Status: OPEN
- Context: `SEC-USR-FILLER PIC X(23)` pads `SEC-USER-DATA` to 80 bytes [app/cpy/CSUSR01Y.cpy:23]; [app/jcl/DUSRSECJ.jcl:48].
- Affects: data-dictionary.md (user record); the record layout contract.
- Impact if unanswered: the 80-byte width may be treated as accidental padding.
- Answer: _(human writes here)_
- Answered by: _()
