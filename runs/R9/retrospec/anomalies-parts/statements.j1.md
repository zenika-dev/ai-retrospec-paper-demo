# statements.j1 - unit: statements

Judge packet for the Lens 1 anomaly hunt, unit `statements` (CBSTM03A statement batch + CBSTM03B file subroutine + COSTM01/CUSTREC copybooks + CREASTMT JCL). Stack instantiation: cobol/jcl/sql per `retrospec/ledger/anomaly-candidates.json` `.stack_profile` (no survey.md in this workspace). All five packet files read end to end; `CVACT01Y.cpy`, `CVACT03Y.cpy`, `CVTRA05Y.cpy` read additionally because CBSTM03A COPYs the first two and the JCL SORT rebuilds the third's layout. No unit analysis exists for `statements` (Protocol A scope); findings are from sources only.

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D1 | 0 | 0 | 0 | 1 | F09 |
| D2 | 2 | 0 | 2 | 0 | none found |
| D4 | 16 | 4 | 12 | 3 | F01, F02, F03, F04, F05 |
| D5 | 1 | 1 | 0 | 0 | F06 |
| D6 | 0 | 0 | 0 | 0 | none found in this packet |
| D7 | 6 | 1 | 5 | 1 | F07, F08 |
| D8 | 0 | 0 | 0 | 2 | F10, F11 |
| D9 | 5 | 0 | 5 | 0 | none found |
| S2 | 0 | 0 | 0 | 0 | none found in this packet |

All 30 candidates judged (6 confirmed, 24 dismissed). Scanner-missed anomalies reported under their scanned class: F03, F04, F05 (D4) and F08 (D7).

## Findings

### F01 - D4 - severity: high - ●
- anchor: `app/cbl/CBSTM03A.CBL:226-233` (bounds), `app/cbl/CBSTM03A.CBL:818-829` (unguarded increments)
- what: the in-memory statement table is fixed at `WS-CARD-TBL OCCURS 51 TIMES` × `WS-TRAN-TBL OCCURS 10 TIMES`, but `TR-CNT` (line 820) and `CR-CNT` (line 823) are incremented with no bound check before the subscripted MOVEs at 827-829.
- why: more than 51 distinct card numbers, or more than 10 transactions on one card, drives the subscript past the OCCURS — silent overwrite of adjacent table storage (NOSSRANGE, e.g. the 11th transaction of card N corrupts card N+1's slot and thus other customers' statement rows) or a subscript abend (SSRANGE); either way the batch output is wrong or lost.

### F02 - D4 - severity: medium - ●
- anchor: `app/cbl/CBSTM03A.CBL:113` (with `app/cbl/CBSTM03A.CBL:484`, `app/cpy/CVACT01Y.cpy:7`)
- what: statement balance field `ST-CURR-BAL PIC 9(9).99-` receives `ACCT-CURR-BAL PIC S9(10)V99` via `MOVE ACCT-CURR-BAL TO ST-CURR-BAL`.
- why: the decimal-aligned MOVE drops the source's 10th integer digit — any balance ≥ $1,000,000,000 prints with its leading digit truncated (1234567890.12 shows as 234567890.12), a wrong balance on the printed statement.

### F03 - D4 - severity: medium - ◐
- anchor: `app/cbl/CBSTM03A.CBL:65` (with `app/cbl/CBSTM03A.CBL:429`)
- what: `WS-TOTAL-AMT PIC S9(9)V99` accumulates `ADD TRNX-AMT TO WS-TOTAL-AMT` over up to 51×10 transactions of up to S9(9)V99 each, with no `ON SIZE ERROR`.
- why: the aggregate can exceed the 999,999,999.99 field capacity; a size error on ADD without ON SIZE ERROR leaves an undefined value in the field, so the statement's "Total EXP" line can be silently wrong.

### F04 - D4 - severity: low - ●
- anchor: `app/jcl/CREASTMT.JCL:54` (with `app/cpy/CVTRA05Y.cpy:16-17`, `app/cpy/COSTM01.CPY:34-35`)
- what: the SORT control statement builds `OUTREC FIELDS=(1:263,16,17:1,262,279:279,50)` — 16+262+50 = 328 bytes — into an LRECL=350 output; the copy from input position 279 takes 50 bytes, covering `TRAN-ORIG-TS` (26) but only the first 24 of 26 bytes of `TRAN-PROC-TS`.
- why: the last 2 bytes of the processing timestamp are never copied; positions 329-350 of every TRXFL record are blank pad, so `TRNX-PROC-TS` in the statement subsystem's copy is permanently 2 bytes short — deterministic (per-record) data loss, though the field is stored in the table but never printed by this unit.

### F05 - D4 - severity: low - ●
- anchor: `app/cbl/CBSTM03A.CBL:677` (with `app/cbl/CBSTM03A.CBL:135`, `app/cbl/CBSTM03A.CBL:91`, `app/cbl/CBSTM03A.CBL:462-469`, `app/cbl/CBSTM03A.CBL:220`, `app/cbl/CBSTM03A.CBL:560`)
- what: three statement display fields are smaller than their sources: `MOVE TRNX-DESC` X(100) `TO ST-TRANDT` X(49); the name STRING builds up to 25+1+25+1+25+1 = 78 chars into `ST-NAME` X(75) with no `ON OVERFLOW`; `MOVE ST-NAME` X(75) `TO L23-NAME` X(50).
- why: long transaction descriptions are cut at 49 chars on both text and HTML statements, full-length customer names lose their tail at 75, and the HTML name is cut again at 50 — deterministic display truncation to reproduce in a bug-for-bug rewrite.

### F06 - D5 - severity: low - ●
- anchor: `app/cpy/CUSTREC.cpy:19`
- what: `CUST-DOB-YYYYMMDD PIC X(10)` — the name declares the 8-character `YYYYMMDD` format but the storage is 10 bytes.
- why: declared format and storage disagree (either 2 unspecified trailing bytes, or the real format is the 10-char `YYYY-MM-DD`); no date logic in this unit consumes the field (CBSTM03A uses only name/address/FICO from CUSTREC), so the impact here is a latent data-contract hazard, not a live date bug.

### F07 - D7 - severity: medium - ●
- anchor: `app/cbl/CBSTM03B.CBL:127-128`
- what: `EVALUATE LK-M03B-DD ... WHEN OTHER GO TO 9999-GOBACK` returns to the caller without setting `LK-M03B-RC`.
- why: every call site zeroes `WS-M03B-RC` before the CALL (11 sites, e.g. `app/cbl/CBSTM03A.CBL:349`, `:375`, `:399`), so an unrecognized DD name comes back as '00' = success with an untouched (space-filled) data area — a swallowed failure reported as success; latent today because CBSTM03A only passes the four handled names.

### F08 - D7 - severity: medium - ●
- anchor: `app/cbl/CBSTM03B.CBL:133-155` (same pattern at `:157-179`, `:181-204`, `:206-229`)
- what: each file's operation dispatch tests only OPEN/READ/CLOSE (TRNX, XREF) or OPEN/READ-K/CLOSE (CUST, ACCT); any other operation (e.g. READ-K on TRNXFILE, or the declared WRITE/REWRITE) matches no IF and falls through to the 1x00-EXIT paragraph.
- why: `1900-EXIT` then moves the file status of the *previous* operation into `LK-M03B-RC` — a READ-K on TRNXFILE after a successful open returns '00' with untouched (spaces) data: an unperformed operation silently reports a stale success status; latent for the current caller but a live contract hole in this reusable file-access subroutine.

### F09 - D1 - severity: low - ●
- anchor: `app/cbl/CBSTM03A.CBL:313-314`
- what: the `EVALUATE WS-FL-DD ... WHEN OTHER GO TO 9999-GOBACK` branch is unreachable.
- why: every writer of `WS-FL-DD` produces a handled value — 'TRNXFILE' (`:67` initial VALUE), 'READTRNX' (`:760`), 'CUSTFILE' (`:779`), 'ACCTFILE' (`:797`), 'XREFFILE' (`:851`) — so the silent-exit-on-unknown branch is dead code.

### F10 - D8 - severity: medium - ●
- anchor: `app/cbl/CBSTM03A.CBL:748-754` (with `app/cbl/CBSTM03A.CBL:837-847`)
- what: the same TRNXFILE read is interpreted two contradictory ways: the first read after OPEN abends on status '10' and continues on '04' (`IF WS-M03B-RC = '00' OR '04'`), while the loop read abends on '04' (`WHEN OTHER`) and treats '10' as normal EOF (`WHEN '10' GO TO 8599-EXIT`).
- why: an empty transaction file abends the whole job as "ERROR READING TRNXFILE" instead of producing statements with no transactions, and an invalid-length record is silently accepted in position 1 but abends later positions — duplicate conditions with different outcomes on identical statuses.

### F11 - D8 - severity: low - ●
- anchor: `app/cbl/CBSTM03A.CBL:78-79` (with `app/cbl/CBSTM03B.CBL:107-108`)
- what: condition names `M03B-WRITE VALUE 'W'` and `M03B-REWRITE VALUE 'Z'` are declared in both programs but are never SET by any caller and have no branch in CBSTM03B's dispatch.
- why: dead contract declarations — operation flags with no producer and no handler; combined with the fallthrough of F08 they are a promised-but-absent capability, not a live defect.

## Dismissals

- `app/cbl/CBSTM03A.CBL:76` - D2 - level-88 condition name for the operation code ('R'), not a counter/ID; the program contains no read-increment-write sequence (all four files are opened INPUT, no WRITE/REWRITE executed; CR-CNT/TR-CNT are batch-local loop counters).
- `app/cbl/CBSTM03B.CBL:105` - D2 - same: declaration of the `M03B-READ` condition name on the linkage field, not a shared counter; no ID generation or counter file exists in this unit.
- `app/jcl/CREASTMT.JCL:50` - D4 - record-format constant: LRECL=350 matches `TRAN-RECORD` RECLN 350 (`app/cpy/CVTRA05Y.cpy:2`) and the KSDS `RECORDSIZE(350 350)` (`:32`); not a loop/array bound — the step's real defect is the OUTREC arithmetic reported as F04.
- `app/jcl/CREASTMT.JCL:69` - D4 - DCB on an IEFBR14 delete-only DD (STEP030 HTMLFILE, `DISP=(MOD,DELETE,DELETE)`); no data flows through it, format constant only.
- `app/jcl/CREASTMT.JCL:73` - D4 - same: DCB on the delete-only STMTFILE DD of STEP030; no read or write of data.
- `app/jcl/CREASTMT.JCL:89` - D4 - LRECL=80 matches `FD-STMTFILE-REC PIC X(80)` (`app/cbl/CBSTM03A.CBL:45`); consistent format constant, not a bound.
- `app/jcl/CREASTMT.JCL:94` - D4 - LRECL=100 matches `FD-HTMLFILE-REC PIC X(100)` (`app/cbl/CBSTM03A.CBL:47`); consistent format constant, not a bound.
- `app/cbl/CBSTM03A.CBL:240` - D4 - `ALIGN-PSA` is a never-referenced LINKAGE declaration (PSA-addressing exercise), not a bound on any loop, array or amount; cosmetic dead item, noted under D8.
- `app/cbl/CBSTM03B.CBL:77` - D4 - `FD-ACCT-ID PIC 9(11)` matches `XREF-ACCT-ID PIC 9(11)` (`app/cpy/CVACT03Y.cpy:7`) and the 11-byte key length passed from the caller; record layout, not a limit.
- `app/cpy/COSTM01.CPY:26` - D4 - `TRNX-CAT-CD PIC 9(04)` mirrors `TRAN-CAT-CD` (`app/cpy/CVTRA05Y.cpy:7`); record layout field with no bounding role.
- `app/cpy/COSTM01.CPY:30` - D4 - `TRNX-MERCHANT-ID PIC 9(09)` mirrors `TRAN-MERCHANT-ID` (`app/cpy/CVTRA05Y.cpy:11`); layout field, not a bound.
- `app/cpy/CUSTREC.cpy:5` - D4 - `CUST-ID PIC 9(09)` matches `FD-CUST-ID PIC X(09)` (`app/cbl/CBSTM03B.CBL:72`) and `XREF-CUST-ID PIC 9(09)`; layout field, not a bound.
- `app/cpy/CUSTREC.cpy:17` - D4 - `CUST-SSN PIC 9(09)` is PII record-layout storage; not a loop, array or amount bound.
- `app/cpy/CUSTREC.cpy:22` - D4 - `CUST-FICO-CREDIT-SCORE PIC 9(03)` covers the FICO range (max 999 > 850); layout field, no overflow.
- `app/cbl/CBSTM03A.CBL:313` - D7 - the WHEN OTHER exits (`GO TO 9999-GOBACK`) rather than swallowing the value and continuing; it is also unreachable (F09) — reported as a D1 dead path instead.
- `app/cbl/CBSTM03A.CBL:358` - D7 - WHEN OTHER displays the return code and performs `9999-ABEND-PROGRAM` (CEE3ABD, `:921-923`): explicit error handling, not a silent fallback.
- `app/cbl/CBSTM03A.CBL:382` - D7 - same explicit display-and-abend pattern for CUSTFILE keyed reads.
- `app/cbl/CBSTM03A.CBL:406` - D7 - same explicit display-and-abend pattern for ACCTFILE keyed reads.
- `app/cbl/CBSTM03A.CBL:843` - D7 - same explicit display-and-abend pattern for the TRNXFILE loop read.
- `app/cbl/CBSTM03A.CBL:293` - D9 - normal path CLOSEs both output files at `:339`; the other exits are the intentional CEE3ABD abend (run dies) or GOBACK (implicit close/flush at run-unit end) — no normal-exit path leaves the files open.
- `app/cbl/CBSTM03B.CBL:136` - D9 - TRNX-FILE is closed on the only normal path via `9100-TRNXFILE-CLOSE` (`app/cbl/CBSTM03A.CBL:331`, `:856-870`); all error paths abend the run unit.
- `app/cbl/CBSTM03B.CBL:160` - D9 - XREF-FILE closed via `9200-XREFFILE-CLOSE` (`app/cbl/CBSTM03A.CBL:333`, `:873-887`); same abend-on-error pattern.
- `app/cbl/CBSTM03B.CBL:184` - D9 - CUST-FILE closed via `9300-CUSTFILE-CLOSE` (`app/cbl/CBSTM03A.CBL:335`, `:889-903`); same pattern.
- `app/cbl/CBSTM03B.CBL:209` - D9 - ACCT-FILE closed via `9400-ACCTFILE-CLOSE` (`app/cbl/CBSTM03A.CBL:337`, `:905-919`); same pattern.

## Manual-class notes

**D1 (unreachable/dead paths):** enumerated every writer of the state variable `WS-FL-DD` (`:67`, `:760`, `:779`, `:797`, `:851`) against the `EVALUATE` at `:298-314`; all values are handled, making the WHEN OTHER silent exit dead → F09. CBSTM03B's mirror WHEN OTHER (`app/cbl/CBSTM03B.CBL:127`) is likewise unreachable from its only caller (four DD names ever passed) and is reported as the latent silent fallback F07. The bare `EXIT` statements following unconditional `GO TO`s (`app/cbl/CBSTM03A.CBL:762`, `:781`, `:799`, `:816`, `:853`) are conventional paragraph terminators, not treated as findings.

**D6 (loop-tail / last-record loss):** this is the control-break/aggregation core of the unit, so it was checked clause by clause: transactions are grouped by card in `8500-READTRNX-READ`, and the final card group **is** flushed at EOF — `8599-EXIT` performs `MOVE TR-CNT TO WS-TRCT (CR-CNT)` at `app/cbl/CBSTM03A.CBL:850`; the first record is pre-read exactly once (`:744-756`) and stored on the first loop pass, so no first/last record is dropped; the mainline xref loop guards the EOF tail record before any use of it (`:317-320`, stale move at `:364` is inert), and each statement's totals/trailer lines are written unconditionally after the search loop (`:433-454`). None found in this packet; the table-capacity defect F01 is a bound issue, not a tail-loss issue.

**D8 (dead or contradictory logic):** two findings — the contradictory TRNXFILE status handling (F10: '10'/'04' interpreted differently at first read vs loop read) and the dead M03B-WRITE/M03B-REWRITE contract (F11). Cosmetic dead items examined and noted but not numbered: `ALIGN-PSA` (`app/cbl/CBSTM03A.CBL:240`) is declared in LINKAGE and never referenced in the PROCEDURE DIVISION; the `RECORD KEY IS FD-TRNXS-ID` clause on TRNX-FILE's `ACCESS MODE SEQUENTIAL` SELECT (`app/cbl/CBSTM03B.CBL:31-35`) is inert for sequential access; the two-hop `WS-TOTAL-AMT` → `WS-TRN-AMT` → `ST-TOTAL-TRAMT` move (`:433-434`) is redundant but not contradictory.

**S2 (authorization gaps):** none found in this packet. Both programs are pure batch (no CICS, no terminal interaction, no transaction codes), so there is no screen/transaction/endpoint reachable without a role check — no authorization decision exists in the code to be missing, and the batch runs under the job submitter's authority. The outputs do carry customer PII (name, address, current balance, FICO score — sourced via `app/cpy/CUSTREC.cpy` and `app/cpy/CVACT01Y.cpy`, written into `AWS.M2.CARDDEMO.STATEMNT.PS/.HTML` per `app/jcl/CREASTMT.JCL:87-96`), but protection of those datasets is dataset-level (external to this code) and no in-code check is bypassable here.
