# reporting.j1 - unit: reporting

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 11 | 1 | 10 | 0 | F01 (JOB-LINES 1000-line submit bound) |
| D5 | 50 | 3 | 47 | 1 | F02 (3-member family: 2-digit year header); scanner-missed F03 (no start<=end check) |
| D7 | 7 | 0 | 7 | 0 | none confirmed — every WHEN OTHER leads to explicit error handling or abend, none silent |
| D9 | 6 | 0 | 6 | 1 | F04 (scanner-missed: TDQ deck truncated on mid-deck write failure); all six OPEN candidates closed/abended properly |
| D1 | 0 | — | — | 1 | F08 |
| D6 | 0 | — | — | 3 | F05, F06, F07 |
| D8 | 0 | — | — | 3 | F09, F10, F11 |
| S2 | 0 | — | — | 1 | F12 |

Scanned-class instantiation used (stack: cobol, jcl, sql): D4 = magic bounds on loops/OCCURS/array amounts + DCB LRECLs; D5 = century windows, 2-digit years, string date arithmetic on YYYY-MM-DD; D7 = WHEN OTHER / swallowed statuses; D9 = files/queues left unclosed on exit paths. All 74 candidates judged; 4 candidate-confirmed, 70 dismissed, 10 manual/scanner-missed findings. Manual hunt read `app/cbl/CBTRN03C.cbl` (649 lines) and `app/cbl/CORPT00C.cbl` (649 lines) end to end, plus `app/bms/CORPT00.bms`, `app/cpy-bms/CORPT00.CPY`, `app/cpy/CVTRA04Y.cpy`, `app/cpy/CVTRA07Y.cpy`, `app/jcl/DEFGDGD.jcl`, and — for pipeline context only — the unit's `app/proc/TRANREPT.prc`, `app/cpy/CVTRA05Y.cpy`, `app/cpy/CVTRA03Y.cpy`, `app/cpy/CSDAT01Y.cpy`, `app/cpy/COCOM01Y.cpy`, `app/cpy/CVTRA02Y.cpy`. No `▲ partial read`.

## Findings

### F01 - D4 - severity: low - ●
- anchor: `app/cbl/CORPT00C.cbl:126-127` (loop bound `app/cbl/CORPT00C.cbl:498`)
- what: the JCL deck submitted to the internal reader is bounded by the hardcoded `JOB-LINES OCCURS 1000 TIMES` / `PERFORM VARYING WS-IDX ... UNTIL WS-IDX > 1000`; only 17 deck lines exist in JOB-DATA-1, and loop termination relies solely on the `'/*EOF'` sentinel at element 17.
- why: latent bound — if JOB-DATA-1 ever grew past 1000 lines the loop would silently truncate the submitted JCL (job never runs); conversely, if the `'/*EOF'` sentinel were lost, elements 18-1000 are uninitialized storage that would be written to the reader. No overflow today (17 << 1000).

### F02 - D5 - severity: low - ●
- anchor: `app/cbl/CORPT00C.cbl:618-622` (map placeholder `app/bms/CORPT00.bms:51`)
- what: the screen date header is displayed as MM/DD/YY with a 2-digit year — `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` then `MOVE WS-CURDATE-MM-DD-YY TO CURDATEO`; map INITIAL='mm/dd/yy'.
- why: century is dropped from the display (ambiguous after 2100 / before 1900); display-only — all report date math in this program uses 4-digit years, so no computation is affected. Family: candidates `app/bms/CORPT00.bms:51`, `app/cbl/CORPT00C.cbl:620`, `app/cbl/CORPT00C.cbl:622`.

### F03 - D5 - severity: medium - ●
- anchor: `app/cbl/CORPT00C.cbl:381-436` (submission `app/cbl/CORPT00C.cbl:429-436`)
- what: the custom date range is validated field by field (presence, numeric, month 1-12, day <=31, calendar validity via CSUTLDTC at 392-426) but `WS-START-DATE <= WS-END-DATE` is never checked before the job is submitted.
- why: an inverted range passes all validation; the batch pipeline's SORT INCLUDE (`TRAN-PROC-DT,GE,start,AND,...,LE,end`, `app/proc/TRANREPT.prc` STEP05R) then matches nothing and CBTRN03C produces an empty report silently — a wrong-looking result with no error surfaced to the user. Scanner missed it (no per-line candidate covers the ordering check).

### F04 - D9 - severity: medium - ●
- anchor: `app/cbl/CORPT00C.cbl:498-535` (write loop `498-508`, error branch `525-535`)
- what: on a `WRITEQ TD` failure mid-deck, the error branch sets `ERR-FLG-ON` and performs `SEND-TRNRPT-SCREEN` (which ends the task via `EXEC CICS RETURN`); the submit loop stops before the `'/*EOF'` deck terminator (element 17) is ever written to the JOBS extrapartition TDQ.
- why: the queue retains a partial JCL deck with no end-of-data marker; a subsequent submission appends to the same queue, concatenating two decks into one invalid job (append-concatenation consequence inferred ◐; the truncation itself is read directly).

### F05 - D6 - severity: high - ●
- anchor: `app/cbl/CBTRN03C.cbl:173-178` (jump target after period `app/cbl/CBTRN03C.cbl:206-208`)
- what: the date-range filter `IF TRAN-PROC-TS(1:10) >= WS-START-DATE AND TRAN-PROC-TS(1:10) <= WS-END-DATE CONTINUE ELSE NEXT SENTENCE` — with no period until `END-PERFORM.` at line 206, `NEXT SENTENCE` transfers control past the whole loop to the close routines at 208, instead of skipping the record.
- why: the first transaction dated outside the DATEPARM range terminates the entire run: all subsequent transactions are lost and no page/account/grand totals are written. Dormant only because TRANREPT.prc STEP05R SORT pre-filters dates (INCLUDE COND on TRAN-PROC-DT,305,10,CH) before CBTRN03C reads TRANFILE; any divergence between the SORT SYMNAMES dates and the DATEPARM stream (e.g. manual runs of the proc with its hardcoded `C'2022-01-01'`/`C'2022-07-06'` dates, or a stale DATEPARM dataset) silently truncates the report.

### F06 - D6 - severity: high - ●
- anchor: `app/cbl/CBTRN03C.cbl:181-188` (EOF branch `app/cbl/CBTRN03C.cbl:197-204`, flush routine `app/cbl/CBTRN03C.cbl:306-316`)
- what: `1120-WRITE-ACCOUNT-TOTALS` is performed only on `TRAN-CARD-NUM` change; the EOF branch writes page totals and grand totals but never flushes the pending `WS-ACCOUNT-TOTAL` for the final card.
- why: the last card's "Account Total" line is missing from every report run. The card-number control break is otherwise valid because TRANREPT.prc sorts the input by TRAN-CARD-NUM (STEP05R `SORT FIELDS=(TRAN-CARD-NUM,A)`) — only the final-group flush is missing.

### F07 - D6 - severity: high - ●
- anchor: `app/cbl/CBTRN03C.cbl:197-204` (first, correct ADD `app/cbl/CBTRN03C.cbl:287-288`)
- what: at EOF the ELSE branch executes `ADD TRAN-AMT TO WS-PAGE-TOTAL WS-ACCOUNT-TOTAL` while `TRAN-RECORD` still holds the last successfully read record (READ at EOF does not modify it), whose amount was already added in `1100-WRITE-TRANSACTION-REPORT`.
- why: the final page total and the grand total are overstated by exactly the last transaction's amount on every run with at least one transaction; `WS-ACCOUNT-TOTAL` is also inflated but never written (F06).

### F08 - D1 - severity: low - ●
- anchor: `app/cbl/CORPT00C.cbl:305-379` (normalizing writers `app/cbl/CORPT00C.cbl:305-327`)
- what: the `IS NOT NUMERIC` disjuncts of the six date validations (`app/cbl/CORPT00C.cbl:329`, `338`, `347`, `355`, `364`, `373`) are unreachable: the map fields were just overwritten with digit images by the `FUNCTION NUMVAL-C` normalization and `MOVE WS-NUM-99/WS-NUM-9999` back at 307, 311, 315, 319, 323, 327.
- why: dead defensive branches (every writer verified — those moves are the only writers between receive and check); the month/day bound comparisons (`> '12'`, `> '31'`) in the same IFs remain live.

### F09 - D8 - severity: low - ●
- anchor: `app/cbl/CORPT00C.cbl:40,44-46,56,77-78`
- what: `WS-TRANSACT-FILE`, `WS-TRANSACT-EOF` (with 88 `TRANSACT-EOF`), `WS-REC-COUNT`, `WS-TRAN-AMT` and `WS-TRAN-DATE` are declared in working storage and never referenced anywhere in the program.
- why: copy-paste leftovers from the COTRN00C-style transaction screens; flags/fields with no reader — dead working-storage.

### F10 - D8 - severity: low - ●
- anchor: `app/cpy/CVTRA07Y.cpy:4-13` (written at `app/cbl/CBTRN03C.cbl:325-326`)
- what: the report name header is hardcoded `'DALYREPT'` / `'Daily Transaction Report'` and is emitted identically for the Monthly, Yearly and Custom ranges; only the `Date Range:` line (`REPT-START-DATE`/`REPT-END-DATE`, `app/cbl/CBTRN03C.cbl:277-278`) is dynamic.
- why: every report produced by this pipeline is titled "Daily" regardless of the range printed below it — the title contradicts the report's own content (output-only defect).

### F11 - D8 - severity: low - ●
- anchor: `app/cbl/CBTRN03C.cbl:170-171`
- what: the guard `IF END-OF-FILE = 'N'` at the top of the loop body is always true — the enclosing `PERFORM UNTIL END-OF-FILE = 'Y'` already guarantees it on every entry into the body (`END-OF-FILE` only takes values 'N'/'Y').
- why: redundant invariant re-check with no ELSE; harmless, but it misleads a parity read of the loop structure.

### F12 - S2 - severity: medium - ●
- anchor: `app/cbl/CORPT00C.cbl:172-197` (submission path `app/cbl/CORPT00C.cbl:462-510`)
- what: submitting a bulk transaction-report job (STEP05R SORT + STEP10R CBTRN03C, written to the JOBS extrapartition TDQ for the internal reader) is guarded only by the on-screen `CONFIRM` Y/N; the program never reads `CDEMO-USER-ID`/`CDEMO-USER-TYPE` from `CARDDEMO-COMMAREA` (verified: no reference in the program).
- why: any signed-in user reaching tran CR00 can print the date-ranged transactions of all accounts — the report is not account- or user-scoped, and no role check is applied in this program even though the admin/user discriminator (`CDEMO-USRTYP-ADMIN 'A'` / `CDEMO-USRTYP-USER 'U'`) exists in the commarea layout `app/cpy/COCOM01Y.cpy`. Whether a role check exists elsewhere in the application cannot be determined from this packet's files (○ for that part); within this program the absence is total.

## Dismissals

- `app/jcl/DEFGDGD.jcl:42` - D4 - LRECL=60 matches the 60-byte TRANTYPE record layout (`app/cpy/CVTRA03Y.cpy`: 2+50+8=60) that CBTRN03C reads; dataset definition, no overflow.
- `app/jcl/DEFGDGD.jcl:65` - D4 - LRECL=60 matches the 60-byte TRANCATG record layout (`app/cpy/CVTRA04Y.cpy`: 2+4+50+4=60); no overflow.
- `app/jcl/DEFGDGD.jcl:88` - D4 - LRECL=50 matches the 50-byte disclosure-group layout (RECLN=50, `app/cpy/CVTRA02Y.cpy`: 10+2+4+4+2+28=50); no overflow.
- `app/cbl/CORPT00C.cbl:157` - D4 - standard CICS variable-length commarea idiom (`OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`); 32767 is the architectural maximum, not a loop bound.
- `app/cbl/CBTRN03C.cbl:81` - D4 - `FD-TRAN-CAT-CD PIC 9(04)` mirrors `TRAN-CAT-CD` in `app/cpy/CVTRA05Y.cpy:7`; field size, not a bounding limit.
- `app/cbl/CBTRN03C.cbl:129` - D4 - 9-digit line counter declaration; no realistic overflow for this report volume.
- `app/cbl/CBTRN03C.cbl:131` - D4 - `WS-PAGE-SIZE VALUE 20` is a named pagination parameter used only in the MOD check at 282; changing it cannot overflow anything.
- `app/cbl/CBTRN03C.cbl:142` - D4 - `TWO-BYTES-BINARY` is a file-status display conversion helper (637-639), not a bound.
- `app/cpy/CVTRA04Y.cpy:7` - D4 - record-layout field size (`TRAN-CAT-CD PIC 9(04)`), consistent with CVTRA05Y and the FD in CBTRN03C.
- `app/cpy/CVTRA07Y.cpy:24` - D4 - report-line field `TRAN-REPORT-CAT-CD PIC 9(04)` matches the source field size; no truncation (detail line totals 115 bytes, fits FD X(133)).
- `app/bms/CORPT00.bms:149` - D5 - SDTYYYY input field definition (LENGTH=4, NUM attrb); the year is keyed 4-digit and validated/normalized at runtime (`app/cbl/CORPT00C.cbl:313-315`, `347-353`).
- `app/bms/CORPT00.bms:160` - D5 - static on-screen label '(MM/DD/YYYY)' showing the expected input format; not a date computation.
- `app/bms/CORPT00.bms:188` - D5 - EDTYYYY input field definition; same treatment as SDTYYYY.
- `app/bms/CORPT00.bms:199` - D5 - static format label; same as :160.
- `app/cbl/CORPT00C.cbl:61` - D5 - `WS-START-DATE-YYYY PIC X(04)` is the 4-digit ISO year segment declaration; no 2-digit storage.
- `app/cbl/CORPT00C.cbl:67` - D5 - same for `WS-END-DATE-YYYY`.
- `app/cbl/CORPT00C.cbl:72` - D5 - `WS-DATE-FORMAT 'YYYY-MM-DD'` is a format identifier passed to CSUTLDTC, not date data.
- `app/cbl/CORPT00C.cbl:217` - D5 - monthly start date = current 4-digit year/month with day '01'; correct assembly.
- `app/cbl/CORPT00C.cbl:232` - D5 - monthly end-date derivation verified correct including December rollover (223-234: day=1, month+1 with year rollover at 225-228, minus one day via INTEGER-OF-DATE/DATE-OF-INTEGER over the redefining `WS-CURDATE-N`, `app/cpy/CSDAT01Y.cpy`).
- `app/cbl/CORPT00C.cbl:243` - D5 - yearly start = Jan 01 of the current 4-digit year; correct.
- `app/cbl/CORPT00C.cbl:244` - D5 - yearly end-year move; correct (end = Dec 31 same year, 250-251).
- `app/cbl/CORPT00C.cbl:273` - D5 - presence check: empty start year rejected with message + resend (task ends via CICS RETURN inside SEND-TRNRPT-SCREEN).
- `app/cbl/CORPT00C.cbl:278` - D5 - cursor positioning after the empty-year rejection; UI plumbing.
- `app/cbl/CORPT00C.cbl:294` - D5 - same presence check for end year.
- `app/cbl/CORPT00C.cbl:299` - D5 - cursor positioning; UI plumbing.
- `app/cbl/CORPT00C.cbl:314` - D5 - NUMVAL-C normalization of the 4-digit start year; digits preserved.
- `app/cbl/CORPT00C.cbl:315` - D5 - normalized year moved back to the map field; 4 digits, no century truncation.
- `app/cbl/CORPT00C.cbl:326` - D5 - NUMVAL-C of end year; same as :314.
- `app/cbl/CORPT00C.cbl:327` - D5 - same as :315.
- `app/cbl/CORPT00C.cbl:347` - D5 - `IS NOT NUMERIC` test on start year is a dead disjunct after the normalization moves — recorded as D1 finding F08; no independent D5 defect on this line.
- `app/cbl/CORPT00C.cbl:351` - D5 - cursor positioning on year-validation failure.
- `app/cbl/CORPT00C.cbl:373` - D5 - same dead disjunct as :347 (see F08).
- `app/cbl/CORPT00C.cbl:377` - D5 - cursor positioning.
- `app/cbl/CORPT00C.cbl:381` - D5 - 4-digit start-year move into `WS-START-DATE`; correct assembly (the range-ordering gap is F03).
- `app/cbl/CORPT00C.cbl:384` - D5 - same for end year.
- `app/cbl/CORPT00C.cbl:641` - D5 - INITIALIZE-ALL-FIELDS reset of SDTYYYYI; screen clear.
- `app/cbl/CORPT00C.cbl:644` - D5 - INITIALIZE reset of EDTYYYYI.
- `app/cpy-bms/CORPT00.CPY:85-90` - D5 - family (5 members: 85, 86, 87, 88, 90): generated BMS symbol-area declarations (length/flag/attribute/input) for the 4-digit SDTYYYY field; no date handling occurs in declarations.
- `app/cpy-bms/CORPT00.CPY:103-108` - D5 - family (5 members: 103, 104, 105, 106, 108): same generated declarations for EDTYYYY.
- `app/cpy-bms/CORPT00.CPY:190-194` - D5 - family (5 members: 190, 191, 192, 193, 194): generated output attribute bytes for SDTYYYY.
- `app/cpy-bms/CORPT00.CPY:208-212` - D5 - family (5 members: 208, 209, 210, 211, 212): generated output attribute bytes for EDTYYYY.
- `app/cbl/CBTRN03C.cbl:227` - D7 - WHEN OTHER maps an unexpected DATEPARM status to APPL-RESULT=12, which abends the program (238-242); loud, not silent.
- `app/cbl/CBTRN03C.cbl:256` - D7 - same pattern for TRANFILE read errors (abends at 266-270).
- `app/cbl/CORPT00C.cbl:190` - D7 - unexpected AID key produces an error message and resends the screen (191-194); handled.
- `app/cbl/CORPT00C.cbl:301` - D7 - WHEN OTHER CONTINUE is the all-fields-present fall-through; the empty-field branches end the task via CICS RETURN inside SEND-TRNRPT-SCREEN, so no bad data proceeds.
- `app/cbl/CORPT00C.cbl:437` - D7 - no report type selected → error message + resend (438-442); handled.
- `app/cbl/CORPT00C.cbl:484` - D7 - invalid confirm value → error message + resend (485-493); handled.
- `app/cbl/CORPT00C.cbl:528` - D7 - TDQ write failure is surfaced (DISPLAY of RESP/REAS + on-screen error) and halts the submit loop via ERR-FLG-ON; not silent — the residual deck-truncation impact is recorded as D9 finding F04.
- `app/cbl/CBTRN03C.cbl:378` - D9 - TRANSACT-FILE is closed explicitly on the normal path (`app/cbl/CBTRN03C.cbl:208` → 9000-TRANFILE-CLOSE at 514-530); every error path abends via CEE3ABD (626-630), after which the OS closes datasets at step end.
- `app/cbl/CBTRN03C.cbl:396` - D9 - REPORT-FILE closed at 209 (9100-REPTFILE-CLOSE, 532-548); error paths abend.
- `app/cbl/CBTRN03C.cbl:414` - D9 - XREF-FILE closed at 210 (9200-CARDXREF-CLOSE, 551-567).
- `app/cbl/CBTRN03C.cbl:432` - D9 - TRANTYPE-FILE closed at 211 (9300, 569-585).
- `app/cbl/CBTRN03C.cbl:450` - D9 - TRANCATG-FILE closed at 212 (9400, 587-603).
- `app/cbl/CBTRN03C.cbl:468` - D9 - DATE-PARMS-FILE closed at 213 (9500, 605-621).

## Manual-class notes

**D1 (unreachable / dead paths):** Verified all writers of the discriminating fields in the packet. Found the post-normalization `IS NOT NUMERIC` validation disjuncts dead (F08). The `NEXT SENTENCE` branch at `app/cbl/CBTRN03C.cbl:176-177` is unreachable only under the standard TRANREPT.prc pipeline (the STEP05R SORT INCLUDE pre-filters dates, so the ELSE never fires there), but it is reachable on any DATEPARM/SORT divergence and is classified as D6 finding F05. The `IF IO-STATUS NOT NUMERIC OR IO-STAT1 = '9'` test at `app/cbl/CBTRN03C.cbl:634` is the deliberate VSAM status display idiom, not dead code.

**D6 (loop-tail / last-record loss):** This is where the packet's real defects live. The control-break/aggregation loop `app/cbl/CBTRN03C.cbl:170-206` was traced end to end, including the EOF tail: the loop tail is broken three ways — the date filter's `NEXT SENTENCE` exits the whole run at the first out-of-range record (F05), the final card's account total is never flushed after EOF (F06), and the EOF branch double-adds the last transaction's amount into page/grand totals (F07). The card-number control break itself is sound because the unit's pipeline sorts by TRAN-CARD-NUM (`app/proc/TRANREPT.prc` STEP05R); note the program itself does not sort, so account totals fragment if TRANFILE is ever fed unsorted (not the case in this pipeline).

**D8 (dead or contradictory logic):** Found dead working-storage never referenced in the program (F09), a hardcoded 'Daily Transaction Report' title that contradicts the monthly/yearly/custom content it heads (F10), and a redundant always-true loop guard (F11). No duplicate-condition-with-different-outcome pairs found. The scanner-missed NEXT SENTENTEL filter inversion is recorded under D6 (F05) as its consequences are loop-tail losses.

**S2 (authorization gaps):** The online entry point CORPT00C (tran CR00) performs a bulk action — submitting the transaction-report batch job over all accounts — gated only by the CONFIRM Y/N prompt; it never reads the user identity or role fields available in CARDDEMO-COMMAREA (F12). CBTRN03C is batch (runs under the JES job; no authorization concept applies). No other action in this packet's files performs authorization-relevant decisions.
