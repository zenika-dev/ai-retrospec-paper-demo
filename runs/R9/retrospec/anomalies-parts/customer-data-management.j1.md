# customer-data-management.j1 - unit: customer-data-management

Stack profile: cobol, jcl, sql. Classes instantiated for COBOL/mainframe: D4 = PIC sizes/OCCURS bounds vs record layouts and counter capacities; D5 = century windows, 2-digit years, date-string arithmetic; D7 = WHEN OTHER/empty error handling/ignored file statuses; D9 = files open on paths that exit without CLOSE. Sources: app/cbl/CBCUS01C.cbl, app/cbl/CBEXPORT.cbl, app/cbl/CBIMPORT.cbl, app/cpy/CVCUS01Y.cpy, app/cpy/CVEXPORT.cpy; record-length/type judgments cross-checked against app/cpy/CVACT01Y.cpy, CVACT02Y.cpy, CVACT03Y.cpy, CVTRA05Y.cpy (referenced by the export/import FDs).

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 41 | 1 | 40 | 0 | F04 |
| D5 | 6 | 0 | 6 | 0 | none found in this packet |
| D7 | 1 | 2 | 1 | 0 | F02, F05 (both scanner-missed) |
| D9 | 14 | 0 | 14 | 0 | none found in this packet |
| D1 | 0 | 0 | 0 | 0 | none found in this packet |
| D6 | 0 | 0 | 0 | 0 | none found in this packet |
| D8 | 0 | 0 | 0 | 5 | F01, F03, F06, F07, F08 |
| S2 | 0 | 0 | 0 | 0 | none found in this packet |

62 candidates judged, none dropped. All 8 findings describe AS-IS behavior for bug-for-bug parity and the security assessment.

## Findings

### F01 - D8 - severity: medium - ●
- anchor: `app/cbl/CBIMPORT.cbl:449-452` (also `app/cbl/CBIMPORT.cbl:31`, `app/cbl/CBIMPORT.cbl:167-171`)
- what: 3000-VALIDATE-IMPORT performs no validation at all — it unconditionally DISPLAYs "CBIMPORT: Import validation completed" and "CBIMPORT: No validation errors detected" and nothing else.
- why: contradicts the program header "Validate data integrity using checksums" (CBIMPORT.cbl:31) and the 0000-MAIN call site, which presents validation as a real step; imported records reach the target files unvalidated while the run claims none were detected. (D3-shaped stub, filed under D8 as a contradiction because D3 is outside this packet's classes.)

### F02 - D7 - severity: medium - ●
- anchor: `app/cbl/CBIMPORT.cbl:439-446`
- what: in 2750-WRITE-ERROR, a failed WRITE of an error record is only DISPLAYed — no abend, no skip — and WS-ERROR-RECORDS-WRITTEN is incremented regardless of the write outcome.
- why: on an ERROR-OUTPUT write failure (e.g. full dataset) the run continues silently and the final "Errors Written: " count (CBIMPORT.cbl:476) reports error records that were never persisted; the error-report integrity is broken exactly when errors matter most.

### F03 - D8 - severity: medium - ◐
- anchor: `app/cbl/CBEXPORT.cbl:65-69` (family: `app/cbl/CBIMPORT.cbl:37-41`; key defined in WS via `app/cbl/CBEXPORT.cbl:96` / `app/cbl/CBIMPORT.cbl:113`; FD records `app/cbl/CBEXPORT.cbl:89-92` / `app/cbl/CBIMPORT.cbl:76-79`)
- what: both SELECTs declare ORGANIZATION INDEXED with RECORD KEY IS EXPORT-SEQUENCE-NUM, but that item is defined only in working storage (COPY CVEXPORT) and is not a field of the FD records, which are plain PIC X(500).
- why: the 4-byte COMP key reaches the 500-byte record only because WRITE ... FROM / READ ... INTO copy the WS layout, placing the key at bytes 28-31; the key position is layout coincidence rather than declaration, and a rewrite must preserve that byte placement to match the existing KSDS.

### F04 - D4 - severity: medium - ●
- anchor: `app/cbl/CBIMPORT.cbl:157` (MOVE at `app/cbl/CBIMPORT.cbl:431`)
- what: MOVE EXPORT-SEQUENCE-NUM (PIC 9(9) COMP) TO ERR-SEQUENCE (PIC 9(07)) silently truncates high-order digits once the export sequence number exceeds 9,999,999.
- why: error records for unknown record types then cite a wrong/ambiguous sequence number; the counter WS-SEQUENCE-COUNTER is PIC 9(09) and increments across all five record types of one export run (app/cbl/CBEXPORT.cbl:123,276), so 8-digit sequences are reachable on large migrations.

### F05 - D7 - severity: medium - ◐
- anchor: `app/cbl/CBEXPORT.cbl:579` (family: `app/cbl/CBIMPORT.cbl:484`; correct usage contrast: `app/cbl/CBCUS01C.cbl:154-158`)
- what: both programs' abend routines invoke the abend service as a bare `CALL 'CEE3ABD'.` with no USING arguments.
- why: CEE3ABD expects an abend code and a timing option; called without its argument list the resulting user abend code is undefined — the failure path of both programs is broken relative to CBCUS01C, which passes ABCODE and TIMING correctly.

### F06 - D8 - severity: low - ●
- anchor: `app/cbl/CBCUS01C.cbl:74-81` (duplicate DISPLAY at `app/cbl/CBCUS01C.cbl:92-96`)
- what: every customer record is DISPLAYed twice per run — once inside 1000-CUSTFILE-GET-NEXT on a successful READ (line 96) and again by the main loop (line 78).
- why: duplicated output logic; additionally the loop guard `IF END-OF-FILE = 'N'` (line 75) is always true inside `PERFORM UNTIL END-OF-FILE = 'Y'` (the flag only ever holds 'N'/'Y'), a redundant condition wrapped around the duplication.

### F07 - D8 - severity: low - ●
- anchor: `app/cbl/CBEXPORT.cbl:132-135` (population at `app/cbl/CBEXPORT.cbl:176`; use at `app/cbl/CBEXPORT.cbl:190-194`)
- what: WS-CURR-HUNDREDTH is populated by ACCEPT ... FROM TIME but never read; the formatted timestamp hardcodes the hundredths as '.00'.
- why: flag-set-but-never-read; the "26-character timestamp" built at line 191 actually holds 22 characters plus 4 STRING pad spaces in EXPORT-TIMESTAMP PIC X(26) (and in every exported record, e.g. CBEXPORT.cbl:275).

### F08 - D8 - severity: low - ◐
- anchor: `app/cbl/CBCUS01C.cbl:161-173`
- what: in Z-DISPLAY-IO-STATUS the '9x' branch moves the status character IO-STAT2 into the right byte of TWO-BYTES-BINARY, so IO-STATUS-0403 receives the EBCDIC code point (0xFn = 240+n) instead of the digit n.
- why: a VSAM file status '9n' is displayed as "FILE STATUS IS: NNNN9(240+n)" (e.g. status '95' shows as '9245'), so the diagnostic misreports the VSAM reason code; a rewrite must reproduce this AS-IS output for parity.

## Dismissals

D4 (40 members of 41 candidates; F04 confirms the remainder):
- `app/cpy/CVEXPORT.cpy:29` - D4 - OCCURS 3 TIMES mirrors CVCUS01Y's three address lines (CUST-ADDR-LINE-1..3); mapping moves exactly lines 1-3 (app/cbl/CBEXPORT.cbl:286-288, app/cbl/CBIMPORT.cbl:297-299); no producer of a 4th line exists.
- `app/cpy/CVEXPORT.cpy:34` - D4 - OCCURS 2 TIMES mirrors the two source phone fields CUST-PHONE-NUM-1/2; mapping is 1:1 (app/cbl/CBEXPORT.cbl:292-293).
- `app/cbl/CBCUS01C.cbl:39` - D4 - FD-CUST-ID PIC 9(09) matches CVCUS01Y CUST-ID PIC 9(09); record layout size, not a bounding limit.
- `app/cbl/CBCUS01C.cbl:53` - D4 - TWO-BYTES-BINARY PIC 9(4) BINARY is a 2-byte scratch for decoding a status byte in Z-DISPLAY-IO-STATUS (lines 165-167), not a loop/array bound (its diagnostic quirk is reported as F08).
- `app/cbl/CBEXPORT.cbl:123` - D4 - WS-SEQUENCE-COUNTER 9(09) is a counter size, not a bound; wrap requires >999,999,999 export records in one run and would then surface as a duplicate-key WRITE failure, not silent loss.
- `app/cbl/CBEXPORT.cbl:128-135` - D4 - family, 7 members (lines 128, 129, 130, 132, 133, 134, 135): date/time scratch fields sized exactly to ACCEPT FROM DATE YYYYMMDD / TIME; no limit enforced (unused HUNDREDTH reported as F07).
- `app/cbl/CBEXPORT.cbl:139-144` - D4 - family, 6 members: per-type and total statistics counters 9(09), incremented once per record and only displayed (lines 563-573); not bounding limits.
- `app/cbl/CBIMPORT.cbl:140-147` - D4 - family, 8 members: same display-only import statistics counters 9(09) (displayed at lines 465-478).
- `app/cpy/CVCUS01Y.cpy:5` - D4 - CUST-ID 9(09): entity field size, identical on both sides of the export/import mapping (EXP-CUST-ID), value-preserving MOVEs.
- `app/cpy/CVCUS01Y.cpy:17` - D4 - CUST-SSN 9(09): entity field size, mapped to EXP-CUST-SSN 9(09); no truncation.
- `app/cpy/CVCUS01Y.cpy:22` - D4 - CUST-FICO-CREDIT-SCORE 9(03): entity field size, mapped to EXP-CUST-FICO 9(03) COMP-3 (2 bytes hold 3 digits); no truncation.
- `app/cpy/CVEXPORT.cpy:16` - D4 - EXPORT-SEQUENCE-NUM 9(9) COMP (4-byte binary, fullword capacity 2,147,483,647 > 999,999,999): key size consistent with WS-SEQUENCE-COUNTER 9(09).
- `app/cpy/CVEXPORT.cpy:25` - D4 - EXP-CUST-ID 9(09) COMP: binary fullword holds the full 9-digit source value; MOVE is value-preserving.
- `app/cpy/CVEXPORT.cpy:36` - D4 - EXP-CUST-SSN 9(09): same size and usage as CUST-SSN; verbatim value.
- `app/cpy/CVEXPORT.cpy:41` - D4 - EXP-CUST-FICO 9(03) COMP-3 (2 bytes = 3 digits): matches source 9(03).
- `app/cpy/CVEXPORT.cpy:48` - D4 - EXP-ACCT-ID 9(11): matches ACCT-ID 9(11) (app/cpy/CVACT01Y.cpy:5).
- `app/cpy/CVEXPORT.cpy:68` - D4 - EXP-TRAN-CAT-CD 9(04): matches TRAN-CAT-CD 9(04) (app/cpy/CVTRA05Y.cpy:7).
- `app/cpy/CVEXPORT.cpy:72` - D4 - EXP-TRAN-MERCHANT-ID 9(09) COMP: fullword holds 9 digits; value preserved from TRAN-MERCHANT-ID 9(09).
- `app/cpy/CVEXPORT.cpy:86` - D4 - EXP-XREF-CUST-ID 9(09): matches XREF-CUST-ID 9(09) (app/cpy/CVACT03Y.cpy:6).
- `app/cpy/CVEXPORT.cpy:87` - D4 - EXP-XREF-ACCT-ID 9(11) COMP (8-byte binary, capacity far exceeds 11 digits): value preserved from 9(11).
- `app/cpy/CVEXPORT.cpy:95` - D4 - EXP-CARD-ACCT-ID 9(11) COMP (8-byte binary): value preserved from CARD-ACCT-ID 9(11).
- `app/cpy/CVEXPORT.cpy:96` - D4 - EXP-CARD-CVV-CD 9(03) COMP (2-byte halfword, max 32,767 > 999): value preserved from CARD-CVV-CD 9(03).

D5 (all 6 candidates):
- `app/cbl/CBEXPORT.cbl:175` - D5 - ACCEPT ... FROM DATE YYYYMMDD returns an 8-character 4-digit-year value into the exactly-sized WS-CURRENT-DATE (app/cbl/CBEXPORT.cbl:127-130); no 2-digit-year or century window.
- `app/cbl/CBEXPORT.cbl:178` - D5 - comment line ("Format date as YYYY-MM-DD"), not executable code.
- `app/cbl/CBEXPORT.cbl:296` - D5 - X(10) to X(10) verbatim MOVE of an ISO "YYYY-MM-DD" DOB with 4-digit year; no date arithmetic, no century pivot in this packet.
- `app/cbl/CBIMPORT.cbl:307` - D5 - same verbatim MOVE in the import direction; no date logic applied.
- `app/cpy/CVCUS01Y.cpy:19` - D5 - CUST-DOB-YYYY-MM-DD PIC X(10): 4-digit-year string format, moved verbatim end to end; no 2-digit-year handling exists anywhere in the packet (CBIMPORT's FUNCTION CURRENT-DATE usage at lines 178-188 also slices 4-digit fields at correct offsets).

D7 (the 1 scanned candidate):
- `app/cbl/CBIMPORT.cbl:283` - D7 - WHEN OTHER routes to 2700-PROCESS-UNKNOWN-RECORD (app/cbl/CBIMPORT.cbl:425-434), which writes an error record to ERROR-OUTPUT and counts it in WS-UNKNOWN-RECORD-TYPE-COUNT — the unexpected value is explicitly logged, not swallowed.

D9 (all 14 candidates; every file is closed on the normal path, the only open exit is the deliberate abend where z/OS closes datasets at step termination):
- `app/cbl/CBCUS01C.cbl:120` - D9 - CUSTFILE-FILE closed at app/cbl/CBCUS01C.cbl:138 on the normal path; unclosed exit is the CEE3ABD abend only (lines 154-158).
- `app/cbl/CBEXPORT.cbl:200-228` - D9 - family, 5 members (lines 200, 207, 214, 221, 228): all five input files closed at 6000-FINALIZE (app/cbl/CBEXPORT.cbl:556-560); mid-run failures go through 9999-ABEND-PROGRAM (lines 576-579), which never returns.
- `app/cbl/CBEXPORT.cbl:235` - D9 - EXPORT-OUTPUT closed at app/cbl/CBEXPORT.cbl:561; same abend-only unclosed exit.
- `app/cbl/CBIMPORT.cbl:198-240` - D9 - family, 7 members (lines 198, 205, 212, 219, 226, 233, 240): all seven files closed at 4000-FINALIZE (app/cbl/CBIMPORT.cbl:457-463); abend-only unclosed exit (lines 481-484).

## Manual-class notes

D1 (unreachable/dead paths): walked every paragraph and discriminating condition in the three programs. All branches are producible: file-status IFs ('00'/'10'/ELSE) all reachable, EVALUATE arms in CBIMPORT all producible, every working-storage item has a reader except WS-CURR-HUNDREDTH (reported as F07 under D8) and the always-true guard folded into F06. No unreachable paragraph or dead WHEN branch found in this packet.

D6 (loop-tail / last-record loss): the export/import programs process record files, so I checked each read loop for EOF-tail handling. All loops use prime-read + process-in-loop with no control-break or aggregation state — CBEXPORT's five export loops (e.g. app/cbl/CBEXPORT.cbl:247-252, 316-321, 380-385, 435-440, 500-505) and CBIMPORT's single dispatch loop (app/cbl/CBIMPORT.cbl:250-256) process each record immediately after its successful READ, so at EOF there is no pending unflushed record. CBCUS01C's loop (app/cbl/CBCUS01C.cbl:74-81) has the same structure. No last-record loss or first/last off-by-one found in this packet.

D8 (dead or contradictory logic): findings F01 (validation stub contradicting the program's claimed validation), F03 (RECORD KEY declared outside the FD record), F06 (duplicated DISPLAY + always-true guard), F07 (WS-CURR-HUNDREDTH set but never read; hardcoded '.00'), F08 (status-display branch that shows an EBCDIC code point). Also examined and judged cosmetic, not reported: the constant-producing arithmetic in 9000-CUSTFILE-CLOSE (`ADD 8 TO ZERO` / `SUBTRACT APPL-RESULT FROM APPL-RESULT`, app/cbl/CBCUS01C.cbl:137,140), which is an obfuscated way to write constants 8 and 0 with no dead branch.

S2 (authorization gaps): examined all three programs for in-code authorization or role checks before their file actions — none exists; no program reads a user identity or role, and authorization is entirely external (JCL/dataset-level security), which is the batch norm, so no S2 finding. Note for the security assessment: the export path unconditionally copies SSN (app/cpy/CVCUS01Y.cpy:17 → app/cpy/CVEXPORT.cpy:36 via app/cbl/CBEXPORT.cbl:294), government-issued ID (app/cbl/CBEXPORT.cbl:295) and card CVV (app/cpy/CVACT02Y.cpy:7 → app/cpy/CVEXPORT.cpy:96 via app/cbl/CBEXPORT.cbl:537) into a cleartext 500-byte export record consumed verbatim by CBIMPORT, with no program-level check on either end.
