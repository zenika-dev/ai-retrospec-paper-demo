# _unassigned.j1 - unit: _unassigned

Stack instantiation used (cobol, jcl, sql per `retrospec/ledger/anomaly-candidates.json` .stack_profile; no survey.md in this workspace): D4 = PIC sizes / OCCURS bounds / magic numbers bounding arrays, buffers, counters; D5 = 2-digit years, century windows, date arithmetic on strings; D7 = WHEN OTHER that swallows conditions, ignored return codes; S3 = unvalidated input into SQL/commands/decisions; D1 = branches whose discriminating flag can never hold the tested value; D6 = control-break / drain-loop tail loss after EOF; D8 = flags set never read, contradictory logic or names; S2 = actions and disclosures performed with no authorization check.

Sources judged: all 9 packet files. Read end to end, no sampling: `app/cpy/CSUTLDPY.cpy` (375 lines), `app/cpy/CSSTRPFY.cpy` (85), `app/cbl/CSUTLDTC.cbl` (157), `app/app-vsam-mq/cbl/CODATE01.cbl` (524), `app/app-vsam-mq/cbl/COACCT01.cbl` (620), `app/app-transaction-type-db2/cpy/CSDB2RPY.cpy` (89), `app/app-transaction-type-db2/cpy/CSDB2RWY.cpy` (46), `app/app-transaction-type-db2/jcl/TRANEXTR.jcl` (122). `app/catlg/LISTCAT.txt` judged as one family (479 members, every YYYY-matching line of the dump, rg-verified). No unit analysis exists for `_unassigned` (Protocol A scope); hunt is from sources only. The companion working storage `CSUTLDTR` of `CSUTLDPY.cpy` (referenced at `app/cpy/CSUTLDPY.cpy:5`) is absent from this workspace: the 88/flag definitions are unreadable, and the findings that depend on them carry ◐/○.

## Coverage
| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 (scanned) | 23 | 1 (F01) | 22 | 1 (F13, scanner-miss, ○) | F01, F13 |
| D5 (scanned) | 517 | 0 | 517 | 0 | none confirmed — all families false positives |
| D7 (scanned) | 19 | 0 | 19 | 0 | none confirmed — all explicit error handling |
| S3 (scanned) | 1 | 0 | 1 | 1 (F05, scanner-miss) | F05 |
| D1 (manual) | 0 | - | - | 1 | F02 |
| D6 (manual) | 0 | - | - | 0 | none found in this packet |
| D8 (manual) | 0 | - | - | 8 | F03, F04, F07, F08, F09, F10, F11, F12 |
| S2 (manual) | 0 | - | - | 1 | F06 |

Scanned-candidate accounting: 560 = 1 confirmed + 559 dismissed (D4 23 = 1+22; D5 517 = 0+517; D7 19 = 0+19; S3 1 = 0+1). Scanner-miss findings found by hunting: 2 (F05 in S3, F13 in D4). Manual-class findings: 10.

## Findings

### F01 - D4 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cpy/CSDB2RWY.cpy:34-38` (use `app/app-transaction-type-db2/cpy/CSDB2RPY.cpy:55-61`)
- what: the DSNTIAC formatted-message area is capped at 10 lines x 72 chars — `WS-DSNTIAC-FMTD-TEXT-LINE PIC X(72) OCCURS 10 TIMES`, `WS-DSNTIAC-MESG-LEN VALUE +720` — and 9999-FORMAT-DB2-MESSAGE CALLs DSNTIAC with LRECL=72 into exactly this area.
- why: a SQLCA message formatting to more than 10 lines has nowhere to go and the `WS-RETURN-MSG` text truncates; diagnostic path only, no data or control flow affected.

### F02 - D1 - severity: medium - ◐
- anchor: `app/cpy/CSUTLDPY.cpy:274-278` (setter `app/cpy/CSUTLDPY.cpy:327`, entry `app/cpy/CSUTLDPY.cpy:19`)
- what: under the copybook's documented contract (`app/cpy/CSUTLDPY.cpy:7-9`: PERFORM EDIT-DATE-CCYYMMDD THRU EDIT-DATE-CCYYMMDD-EXIT) the LE-services backstop EDIT-DATE-LE (`:284-316`) and the `SET WS-EDIT-DATE-IS-VALID TO TRUE` at `:327` are unreachable.
- why: entry sets `WS-EDIT-DATE-IS-INVALID` (`:19`); the only writer of `WS-EDIT-DATE-IS-VALID` inside the copybook is `:327`, which lies after EDIT-DATE-LE; the gate `IF WS-EDIT-DATE-IS-VALID` at `:274` can therefore never pass, so the CEEDAYS verification never runs and the valid flag is never set. ◐ not ●: the flag field's 88 layout lives in `CSUTLDTR`, absent from this workspace, and a caller could orchestrate the paragraphs component-wise.

### F03 - D8 - severity: medium - ◐
- anchor: `app/cpy/CSUTLDPY.cpy:315` (contradiction `app/cpy/CSUTLDPY.cpy:323-328`)
- what: the LE-validation failure path `GO TO EDIT-DATE-LE-EXIT` (`:315`) lands in a paragraph whose next sentence after the no-op EXIT is `SET WS-EDIT-DATE-IS-VALID TO TRUE` (`:327`) — a date that just failed CEEDAYS validation (INPUT-ERROR set at `:301`, DAY/MONTH/YEAR flags NOT-OK at `:302-304`) is simultaneously flagged valid.
- why: the comment "If we got here all edits were cleared" (`:326`) is false on the failure GO TO path, which enters at the paragraph head and falls through the EXIT into the SET. Wrong validation result whenever the paragraphs are performed component-wise; whether any caller does so is not determinable here (`CSUTLDTR` and the callers' working storage are absent), and under the whole-range contract the path is dead per F02 — hence ◐, medium.

### F04 - D8 - severity: medium - ●
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:572,594,617-618` and `app/app-vsam-mq/cbl/CODATE01.cbl:476,498,521-522` (victim `app/app-vsam-mq/cbl/COACCT01.cbl:540-548`, `app/app-vsam-mq/cbl/CODATE01.cbl:444-452`)
- what: every MQCLOSE error branch PERFORMs 8000-TERMINATION — but 8000-TERMINATION is the paragraph that PERFORMs the close paragraphs, gated on the `*-QUEUE-OPEN` flags, and those flags are SET TRUE on open (`COACCT01:245,279,314`; `CODATE01:194,228,263`) and never reset to FALSE anywhere (verified: no `SET ... TO FALSE` exists in either program).
- why: on any MQCLOSE failure, 8000-TERMINATION re-enters the still-flagged-open close in an unbounded recursion (5200's branch adds a further 9000-ERROR MQPUT to the error queue that just failed to close) until the CICS task abends. Error path only — the in-flight message is backed out by the abend, so no data loss — but the task never shuts down cleanly.

### F05 - S3 - severity: medium - ●
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:393` (payload path `app/app-vsam-mq/cbl/COACCT01.cbl:373-394`)
- what: the raw MQ message is group-moved into REQUEST-MSG-COPY (`:373`), and its `WS-KEY PIC 9(11)` is used one statement later in the unsigned-numeric comparison `WS-KEY > ZEROES` (`:393`) and then as the VSAM RIDFLD of the ACCTDAT READ (`:394,398`) with no length, format, or numeric validation anywhere between MQGET and use.
- why: any queue requestor can put non-numeric bytes in the key: the numeric comparison raises a data exception abend, and the unvalidated key flows straight into the VSAM read. Because the MQGET runs under MQGMO-SYNCPOINT, the abend backs the message out and the same poison message retriggers the transaction in a loop — one malformed message can wedge the INQA service.

### F06 - S2 - severity: medium - ◐
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:393-456`
- what: the MQ-triggered INQA service returns full account details — status, current balance, credit limit, cash limit, open/expiration/reissue dates, cycle credit/debit balances (`:408-425`) — to any requestor whose message merely has `WS-FUNC = 'INQA'` and a non-zero key; no identity, role, or authorization check exists anywhere in the program.
- why: an endpoint disclosing account data performs no authorization check (this run's excavated authentication unit covers other programs; this one has no security logic at all). Whether the input queue's own permissions constitute a trust boundary is environment configuration, not in the sources → ◐.

### F07 - D8 - severity: low - ●
- anchor: `app/cbl/CSUTLDTC.cbl:62` (use `app/cbl/CSUTLDTC.cbl:129-130`)
- what: the 88-level `FC-INVALID-DATE` is defined on the all-zero feedback token `X'0000000000000000'` — the LE "no condition / success" token — and its EVALUATE branch moves `'Date is valid'`.
- why: the name says the opposite of what the condition means: a maintainer testing `IF FC-INVALID-DATE` to detect a bad date gets a good one. Behavior is correct (severity 0 propagates to RETURN-CODE via `:123,:98`); the defect is the contradictory name.

### F08 - D8 - severity: low - ◐
- anchor: `app/cpy/CSUTLDPY.cpy:152` (siblings `app/cpy/CSUTLDPY.cpy:92`, `app/cpy/CSUTLDPY.cpy:27`)
- what: EDIT-DAY opens with `SET FLG-DAY-ISVALID TO TRUE` before any check, while its siblings EDIT-MONTH and EDIT-YEAR-CCYY open with `SET ...-NOT-OK TO TRUE` — the day flag starts "valid", is reset NOT-OK on each failing branch (`:176,:191`), and re-set valid at `:203`.
- why: inverted entry-state initialization versus the month/year pattern; whether ISVALID and NOT-OK are exclusive 88s on one field (harmless) or independent flags (a blank day would carry both ISVALID and NOT-OK) cannot be determined — `CSUTLDTR` is absent from this workspace → ◐.

### F09 - D8 - severity: low - ●
- anchor: `app/app-vsam-mq/cbl/CODATE01.cbl:110-112` and `app/app-vsam-mq/cbl/COACCT01.cbl:121-128,392` (counters `app/app-vsam-mq/cbl/CODATE01.cbl:54,324`, `app/app-vsam-mq/cbl/COACCT01.cbl:54,375`)
- what: dead-data family, 4 members — (1) in CODATE01 the parsed request fields WS-FUNC/WS-KEY (`:110-111`, filled by the group MOVE at `:322`) are never read after the move; (2) in COACCT01 WS-DATE-TIME is INITIALIZEd (`:392`) but never populated or read (no ASKTIME/FORMATTIME in this program); (3) COACCT01's WS-CARD-RID-CUST-ID / -X (`:123-125`) are never referenced; (4) MQ-MSG-COUNT is incremented in both programs (`:324`, `:375`) but never read.
- why: fields written but never consumed; parity note for the rewrite (droppable without behavior change), and it means CODATE01's reply ignores the request payload entirely.

### F10 - D8 - severity: low - ●
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:592` and `app/app-vsam-mq/cbl/CODATE01.cbl:496`
- what: the 5100-CLOSE-OUTPUT-QUEUE error branch moves INPUT-QUEUE-NAME into MQ-APPL-QUEUE-NAME although the failing object is the reply/output queue (the same paragraph moved REPLY-QUEUE-NAME to MQ-QUEUE two statements earlier, `:575` / `:479`).
- why: the error report on an output-queue close failure names the input queue — misleading diagnostics only; the MQCLOSE itself is unaffected.

### F11 - D8 - severity: low - ●
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:245,279` and `app/app-vsam-mq/cbl/CODATE01.cbl:194,228` (consumers `app/app-vsam-mq/cbl/COACCT01.cbl:540-545`, `app/app-vsam-mq/cbl/CODATE01.cbl:444-449`)
- what: the queue-open flags are cross-wired by name: opening the INPUT queue sets REPLY-QUEUE-OPEN, opening the OUTPUT/reply queue sets RESP-QUEUE-OPEN; at termination `IF REPLY-QUEUE-OPEN` gates closing the INPUT queue and `IF RESP-QUEUE-OPEN` the OUTPUT queue.
- why: the names contradict what the flags represent at every site; usage is internally consistent so behavior is correct, but the naming is the confusion F04's recursion is read through.

### F12 - D8 - severity: low - ●
- anchor: `app/app-transaction-type-db2/jcl/TRANEXTR.jcl:93` (content `app/app-transaction-type-db2/jcl/TRANEXTR.jcl:112-115`)
- what: STEP50's banner comment repeats STEP40's ("EXTRACT DATA FROM TRANSACTION TYPE TABLE") but the step extracts CARDDEMO.TRANSACTION_TYPE_CATEGORY.
- why: comment contradicts content; cosmetic in a frozen batch job, recorded for parity documentation.

### F13 - D4 - severity: low - ○
- anchor: `app/app-transaction-type-db2/cpy/CSDB2RPY.cpy:74-83`
- what: 9999-FORMAT-DB2-MESSAGE STRINGs TRIM(action) + ' SQLCODE:' + WS-DISP-SQLCODE + ' ' + the full 720-byte WS-DSNTIAC-FMTD-TEXT (`:80`, DELIMITED BY SIZE) INTO WS-LONG-MSG with no ON OVERFLOW clause.
- why: the concatenation can reach ~790 bytes, but WS-LONG-MSG is declared outside this packet's files (not in CSDB2RPY/CSDB2RWY), so whether the STRING overflows at runtime cannot be determined from the sources → ○, flagged for the verifier.

## Dismissals
- `app/app-transaction-type-db2/jcl/TRANEXTR.jcl:37` and `:48` - D4 - LRECL=60/BLKSIZE=600 on the two IEBGENER backup DDs matches the fixed CHAR(60) rows the STEP40/50 selects produce; consistent as-is, nothing overflows.
- `app/cbl/CSUTLDTC.cbl:29` and `:37` - D4 - `OCCURS 0 TO 256` is the CEEDAYS vstring ceiling; the linkage params are fixed `PIC X(10)` and Vstring-length is set to their LENGTH OF (`:105-110`), so the cap is never approached.
- `app/cbl/CSUTLDTC.cbl:44` and `:47` - D4 - `REDEFINES PIC 9(4)` display echoes of severity/msg-no; field sizes, not loop or array bounds.
- `app/app-vsam-mq/cbl/COACCT01.cbl:29-30,54,63,65,111,123,126,134` and `app/app-vsam-mq/cbl/CODATE01.cbl:29-30,54,63,65,111` - D4 - family, 15 members - PIC sizes for response-code echoes, message counters and key/reply fields, none bounding a loop or array; MQ reason codes (2xxx) fit `PIC 9(05)`, account ids are 11-digit by record layout. (The dead counter write at `:54` is reported as D8 F09.)
- `app/app-transaction-type-db2/cpy/CSDB2RWY.cpy:46` - D4 - 2-digit display echo of the DSNTIAC return code (0/4/8-style codes fit); field size, not a bound.
- `app/catlg/LISTCAT.txt:6-3936` - D5 - family, 479 members - every hit is the masked catalog name `CATALOG.XXXXXXXX.YYYY` or a `VOLSER------------YYYYxx` volser in a LISTCAT dump; anonymization placeholders in a data file, not date handling. 479 = every YYYY-matching line of the file (rg count verified).
- `app/cpy/CSUTLDPY.cpy:7-352` - D5 - family, 32 members (`:7-11,18,23-31,42,48,58,64-71,79-83,88,225,240,245-251,270,277,291-294,329,343-352`) - the candidates are the date-validator's own tokens: comment/paragraph names, the deliberate 19/20-only century gate (`:66-71`), and the leap rule. The leap logic is the correct full Gregorian rule: century years (`WS-EDIT-DATE-YY-N = 0`) test divisibility by 400 (`:245-248`), all others by 4 (`:251-254`). All years are 4-digit CCYY; no 2-digit-year storage, no century window, no string date arithmetic.
- `app/cpy/CSSTRPFY.cpy:17` and `:80` - D5 - `YYYY-STORE-PFKEY` is a template-placeholder paragraph name (COPY...REPLACING fodder), not a date.
- `app/app-vsam-mq/cbl/COACCT01.cbl:37` and `app/app-vsam-mq/cbl/CODATE01.cbl:37,349,355` - D5 - family, 4 members - WS-MMDDYYYY is a 10-byte field holding 4-digit-year CICS FORMATTIME output (MM-DD-YYYY with DATESEP('-') is exactly 10 chars); no 2-digit year, no window, no date arithmetic.
- `app/app-transaction-type-db2/cpy/CSDB2RPY.cpy:36` - D7 - SQLCODE != 0 sets WS-DB2-ERROR and formats a full DSNTIAC message into WS-RETURN-MSG; explicit handling, nothing swallowed.
- `app/cbl/CSUTLDTC.cbl:147` - D7 - WHEN OTHER maps unknown CEEDAYS tokens to 'Date is invalid' with severity/msg-no propagated to RETURN-CODE (`:98,123-124`); conservative default, not silent.
- `app/app-vsam-mq/cbl/COACCT01.cbl:246,280,315,437,492,529` and `app/app-vsam-mq/cbl/CODATE01.cbl:195,229,264,396,433` - D7 - family, 11 members - every MQOPEN/MQGET/MQPUT WHEN OTHER builds the MQ-ERR-DISPLAY record, reports to the error queue (9000-ERROR) and terminates (8000-TERMINATION); no swallowed conditions, no ignored return codes.
- `app/app-vsam-mq/cbl/COACCT01.cbl:567,589,612` and `app/app-vsam-mq/cbl/CODATE01.cbl:471,493,516` - D7 - family, 6 members - the close-error WHEN OTHERs are not silent (they report and terminate); their real defect is re-entry into 8000-TERMINATION, reported as D8 finding F04.
- `app/app-transaction-type-db2/jcl/TRANEXTR.jcl:106` - S3 - static batch SQL: the `||`/CONCAT operators build the fixed-width output row from table columns of CARDDEMO.TRANSACTION_TYPE_CATEGORY; no external or unvalidated input is interpolated into the SQL text.

## Manual-class notes
- **D1:** one finding, F02 — the CSUTLDPY LE-check chain (`:284-331`) is unreachable under the copybook's own documented whole-range contract. Other dead-path candidates examined and rejected: every paragraph in COACCT01/CODATE01 is reachable from 1000-CONTROL; CSUTLDTC's commented DISPLAY (`:96`) and GOBACK (`:101`) are deliberate dead statements, cosmetic; COACCT01's commented `PERFORM SEND-LONG-TEXT` (`:446`) is commented-out, not a dead path. Written-never-read data is D8 F09.
- **D6:** none found in this packet. Examined the two MQ drain loops (`PERFORM 4000-MAIN-PROCESS UNTIL NO-MORE-MSGS`, COACCT01:215-216, CODATE01:164-165): each message is fully processed and its reply PUT before the loop re-test; NO-MORE-MSGS is set only on the empty MQGET (COACCT01:377-378, CODATE01:326-327) after the last real message was processed; the final reply commits at end-of-task syncpoint after EXEC CICS RETURN (COACCT01:549, CODATE01:453). TRANEXTR.jcl is step-per-step batch with no loop; CSUTLDPY, CSUTLDTC, CSSTRPFY contain no aggregation loops.
- **D8:** findings F03, F04, F07, F08, F09, F10, F11, F12. Examined and not reported: CSSTRPFY's PF13-PF24 -> PFK01-PFK12 mapping (`app/cpy/CSSTRPFY.cpy:54-77`) is a deliberate terminal-compatibility alias (duplicate conditions, identical outcome by design); CSUTLDPY's duplicated comment line (`:14-15`) is a comment typo. One ○ left unreported as a finding: `WS-RETURN-MSG-OFF` (`app/cpy/CSUTLDPY.cpy:34,51,76,98,116,133,158,192,218,233,263,305,360`) gates the building of WS-RETURN-MSG while its name reads as suppression — with CSUTLDTR absent its 88 semantics are unreadable, so intent cannot be judged.
- **S2:** one finding, F06 (COACCT01 account-data disclosure with no authorization check). Examined the rest: CODATE01 replies only the system date/time — no authorization-relevant data or action, no finding; CSSTRPFY only maps attention identifiers into common-area flags (no authorization decision); TRANEXTR.jcl is an operator-initiated batch job with no in-stream security decision; CSUTLDTC/CSUTLDPY are validation utilities with no role model.
