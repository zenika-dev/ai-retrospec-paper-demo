# interest-calculation.j1 - unit: interest-calculation

Stack instantiation used (cobol, per `retrospec/ledger/anomaly-candidates.json` .stack_profile; no survey.md in this workspace): D4 = PIC-clause field sizes / counters bounding amounts and ids (VSAM layouts); D5 = century windows, 2-digit years, date arithmetic on strings; D9 = OPEN without matching CLOSE on some exit path; D1 = branches whose discriminating flag can never hold the tested value (writers traced); D6 = control-break flush after EOF on VSAM sequential read; D8 = counters/flags set but never read, contradictory diagnostics/declarations; S2 = screens/transactions/endpoints without role checks (batch: any action without an authorization check).

Sources judged: app/cbl/CBACT04C.cbl (read end to end, 652 lines), app/cpy/CVTRA01Y.cpy, app/cpy/CVTRA02Y.cpy (both read in full); app/cpy/CVTRA05Y.cpy and app/jcl/INTCALC.jcl consulted to verify the F03/F04/F05/F14 anchors. All 21 scanned candidates judged; all `▲ anomaly-candidate:` markers in retrospec/units/interest-calculation/analysis.md (13) and flows.md (1, duplicate of analysis step 11) judged and folded in.

## Coverage
| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 (scanned) | 13 (+1 marker :474-480) | 1 (F03) | 12 | - | F03 |
| D5 (scanned) | 3 | 0 | 3 | - | none confirmed |
| D9 (scanned) | 5 (+1 marker :628-632) | 5 -> family F07 | 0 | - | F07 |
| D1 (manual) | 0 | - | - | 1 | F02 |
| D6 (manual) | 0 | - | - | 1 | F01 |
| D8 (manual) | 0 | - | - | 3 | F08, F09, F10 |
| S2 (manual) | 0 | - | - | 0 | none found in this packet |
| D2 (marker only) | 0 | - | - | 2 | F04, F05 |
| D3 (marker only) | 0 | - | - | 1 | F06 |
| S3 (marker only) | 0 | - | - | 1 | F14 |
| outside taxonomy (markers) | 0 | - | - | 3 | F11 (precision), F12 (data semantics), F13 (exposure) |

Scanned-candidate accounting: 21 = 6 confirmed (1 D4 + 5 D9 family members) + 15 dismissed (12 D4 + 3 D5). Excavation markers judged: 13 distinct; 2 fold into scanned-class findings (F03, F07), the rest yield F01-F02, F04-F06, F08-F14.

## Findings

### F01 - D6 - severity: high - ●
- anchor: `app/cbl/CBACT04C.cbl:188-222` (flush sites `app/cbl/CBACT04C.cbl:196` and dead `app/cbl/CBACT04C.cbl:220`)
- what: the control-break flush `1050-UPDATE-ACCOUNT` is only PERFORMed when `TRANCAT-ACCT-ID` changes (`:194-196`); at EOF the loop simply ends, so the final account group is never posted.
- why: the last account of every run never gets `WS-TOTAL-INT` added to `ACCT-CURR-BAL` and never has `ACCT-CURR-CYC-CREDIT/DEBIT` zeroed (`:352-354`), while its per-row interest transactions ARE written to SYSTRAN (`:215`, `:500`) - ledger divergence and a wrong account-master balance on every run. Writers of `END-OF-FILE` verified: only init `'N'` (`:137`) and `MOVE 'Y'` (`:340`); the only live `1050` call site is `:196`.

### F02 - D1 - severity: low - ●
- anchor: `app/cbl/CBACT04C.cbl:219-221` (tautology at `app/cbl/CBACT04C.cbl:188-189`)
- what: the `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch meant to flush at EOF is unreachable dead code.
- why: `PERFORM UNTIL END-OF-FILE = 'Y'` pre-tests, so the body is only entered while `END-OF-FILE = 'N'`; the nested `IF END-OF-FILE = 'N'` at `:189` is therefore always true and its `ELSE` never executes (all flag writers traced). This dead branch is the mechanism behind F01.

### F03 - D4 - severity: medium - ●
- anchor: `app/cbl/CBACT04C.cbl:173` (use `app/cbl/CBACT04C.cbl:474-480`)
- what: `WS-TRANID-SUFFIX PIC 9(06)` is incremented by an unguarded `ADD 1` (`:474`, no `ON SIZE ERROR`); past 999,999 rate-bearing rows in one run it wraps silently, and `TRAN-ID` = `PARM-DATE` X(10) ++ suffix fills `TRAN-ID PIC X(16)` exactly (`app/cpy/CVTRA05Y.cpy:5`).
- why: on wrap the high-order digit is lost and transaction ids start repeating within the same run; downstream consumers keying on `TRAN-ID` see duplicates. Limit documented: 999,999 interest transactions per run.

### F04 - D2 - severity: medium - ◐
- anchor: `app/cbl/CBACT04C.cbl:476-480` (parm `app/jcl/INTCALC.jcl:22`)
- what: transaction-id uniqueness is run-local only: the counter restarts at 0 every run and the only distinguishing part is the operator-supplied `PARM-DATE` string.
- why: re-running the job with the same `PARM='2022071800'` (or any repeated date parameter) produces a `SYSTRAN(+1)` generation whose ids collide with the previous generation's; nothing in the code checks for existing ids (consequence ◐, code shape ●).

### F05 - D2 - severity: medium - ◐
- anchor: `app/cbl/CBACT04C.cbl:202-203` (rewrite `app/cbl/CBACT04C.cbl:350-356`; alloc `app/jcl/INTCALC.jcl:33-34`)
- what: the account record is READ at the start of its group and REWRITE'd only when the NEXT account appears (one-group-long read-to-write window), while `ACCTFILE` is allocated `DISP=SHR`.
- why: a concurrently open region updating the same account record between the batch `READ` and `REWRITE` has its changes silently overwritten by the batch's stale copy plus interest (lost update; needs a concurrent writer, hence ◐).

### F06 - D3 - severity: medium - ●
- anchor: `app/cbl/CBACT04C.cbl:518-520` (call site `app/cbl/CBACT04C.cbl:216`)
- what: `1400-COMPUTE-FEES` is performed on every rate-bearing row but its body is only the comment `* To be implemented` and `EXIT`.
- why: a procedure whose name and its JCL contract (`compute interest and fees`, `app/jcl/INTCALC.jcl:20`) promise fee computation silently does nothing - fees are never charged in the AS-IS system.

### F07 - D9 - severity: low - ● (consequence ◐)
- anchor: `app/cbl/CBACT04C.cbl:628-632` (family members: opens `app/cbl/CBACT04C.cbl:236`, `app/cbl/CBACT04C.cbl:254`, `app/cbl/CBACT04C.cbl:272`, `app/cbl/CBACT04C.cbl:291`, `app/cbl/CBACT04C.cbl:309`; clean closes `app/cbl/CBACT04C.cbl:224-228`)
- what: all five opens have a matching CLOSE only on the normal path; every error path terminates through `9999-ABEND-PROGRAM` (`CALL 'CEE3ABD'`) without executing any CLOSE.
- why: on any file error the program exits with all opened datasets still open. Platform mitigates (z/OS closes DDs at step end; `TRANSACT` is `DISP=(NEW,CATLG,DELETE)` so the partial output generation is deleted on abnormal end, `app/jcl/INTCALC.jcl:37-41`), so severity low; in-flight VSAM buffer contents at abend are ◐.

### F08 - D8 - severity: low - ●
- anchor: `app/cbl/CBACT04C.cbl:192` (decl `app/cbl/CBACT04C.cbl:172`)
- what: `WS-RECORD-COUNT` is incremented per record but never read anywhere in the program (all references traced: single writer `:192`, no reader).
- why: dead counter - the record count is accumulated and then discarded at `GOBACK`; classic flag-set-never-read.

### F09 - D8 - severity: low - ●
- anchor: `app/cbl/CBACT04C.cbl:281` (opens `app/cbl/CBACT04C.cbl:272`)
- what: `0200-DISCGRP-OPEN`'s failure message says `ERROR OPENING DALY REJECTS FILE` although the paragraph opens the disclosure-group file `DISCGRP`.
- why: the diagnostic names a different program's file (copy-paste), so an operator debugging an open failure is sent to the wrong dataset - contradictory logic between message and action.

### F10 - D8 - severity: low - ●
- anchor: `app/cbl/CBACT04C.cbl:84-92` (`app/cbl/CBACT04C.cbl:87`, `app/cbl/CBACT04C.cbl:92`)
- what: field name `FD-ACCT-DATA` is declared twice with different lengths and roles - `PIC X(289)` inside `FD-ACCTFILE-REC` and `PIC X(334)` inside `FD-TRANFILE-REC`.
- why: legal only through qualification and never referenced by name here, but the duplicate name with two layouts is a maintenance trap: an unqualified use or a copy-paste between the two FDs corrupts record layouts silently.

### F11 - precision (outside the 12 classes) - severity: medium - ● (impact ◐)
- anchor: `app/cbl/CBACT04C.cbl:464-465`
- what: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` has no `ROUNDED` clause storing into `PIC S9(09)V99`.
- why: fractional cents are truncated toward zero on every accrual (e.g. 500.00 x 25.00 / 1200 = 10.416... stored 10.41), a systematic downward bias of up to one cent per rate-bearing row per run; whether truncation is a business policy is unknowable from source (hence impact ◐), but any parity rewrite must reproduce the truncation.

### F12 - data semantics (outside the 12 classes) - severity: low - ●
- anchor: `app/cbl/CBACT04C.cbl:496-498` (layout `app/cpy/CVTRA05Y.cpy:16-17`)
- what: `TRAN-ORIG-TS` and `TRAN-PROC-TS` are both set to the same timestamp synthesized from the wall clock at posting time (`Z-GET-DB2-FORMAT-TIMESTAMP`).
- why: the "original" timestamp records nothing about origination - it is generated at write time, so any consumer distinguishing origination from processing gets identical values; the field's name contradicts its content.

### F13 - exposure (outside the 12 classes; S1-adjacent) - severity: low - ●
- anchor: `app/cbl/CBACT04C.cbl:193`
- what: every `TCATBALF` record is echoed to SYSOUT via `DISPLAY TRAN-CAT-BAL-RECORD` before processing.
- why: account ids and category balances for the whole portfolio land in the job log (with SYSOUT=* in the JCL, `app/jcl/INTCALC.jcl:25-26`) - financial data exposure in spool output for the security assessment; no credentials involved, hence low.

### F14 - S3 - severity: low - ◐
- anchor: `app/cbl/CBACT04C.cbl:176-178` (use `app/cbl/CBACT04C.cbl:476-480`, source `app/jcl/INTCALC.jcl:22`)
- what: `PARM-DATE` is consumed unvalidated as the transaction-id prefix - no length or format check in code before the `STRING` builds `TRAN-ID`.
- why: a shorter or non-numeric PARM (operator-controlled, not external input) yields malformed or partially-undefined `TRAN-ID` values with no error; with the shipped 10-character PARM the fill is exact (◐ - needs a changed PARM to trigger).

## Dismissals
- `app/cbl/CBACT04C.cbl:64`, `app/cbl/CBACT04C.cbl:66`, `app/cbl/CBACT04C.cbl:72`, `app/cbl/CBACT04C.cbl:73`, `app/cbl/CBACT04C.cbl:81`, `app/cbl/CBACT04C.cbl:86`, `app/cpy/CVTRA01Y.cpy:6`, `app/cpy/CVTRA01Y.cpy:8`, `app/cpy/CVTRA02Y.cpy:8` - D4 (family, 9 members) - record-key/layout field sizes mirroring the VSAM key definitions and copybook layouts; data declarations, not loop/array/amount bounds, and internally consistent (keys 11+2+4 = 16 bytes on both sides).
- `app/cbl/CBACT04C.cbl:125` - D4 - `TWO-BYTES-BINARY PIC 9(4) BINARY` is a status-decode helper reinterpreting `IO-STAT2` in `9910-DISPLAY-IO-STATUS` (`:638-641`), not a limit.
- `app/cbl/CBACT04C.cbl:164` - D4 - `DB2-MIL PIC 9(002)` is a display fragment of the X(26) timestamp redefinition, receiving exactly 2 digits; no bound is enforced by it.
- `app/cbl/CBACT04C.cbl:172` - D4 - `WS-RECORD-COUNT PIC 9(09)` size is not a limit defect; the anomaly is that the counter is dead, judged as D8 finding F08.
- `app/cbl/CBACT04C.cbl:142` - D5 - `COB-YYYY PIC X(04)` receives the 4-digit year of `FUNCTION CURRENT-DATE` (`:614`); no 2-digit year, no century window.
- `app/cbl/CBACT04C.cbl:152` - D5 - `DB2-YYYY PIC X(004)` is the same 4-digit year reformatted into the DB2 timestamp string; no pivot logic.
- `app/cbl/CBACT04C.cbl:615` - D5 - `MOVE COB-YYYY TO DB2-YYYY` copies 4-digit year to 4-digit year; no date arithmetic, no 2-digit handling anywhere in the unit (dates flow only as strings; `PARM-DATE` is used as an id prefix, never parsed as a date).

## Manual-class notes
- **D1:** traced every discriminating flag. `END-OF-FILE` has exactly two writers (`:137` init `'N'`, `:340` `MOVE 'Y'`), which makes the `IF END-OF-FILE = 'N'` at `:189` a tautology inside the pre-tested `PERFORM UNTIL` and kills the `ELSE` at `:219-221` - reported as F02 (with F01 as its financial consequence). All file-status branches have producible values (e.g. `APPL-EOF` 16 produced at `:331`; `DISCGRP-STATUS` '23' produced by the random reads at `:416`/`:444`); no other unreachable path found in the packet.
- **D6:** the control-break on `TRANCAT-ACCT-ID` flushes the previous account only on change (`:194-196`); at EOF no flush exists anywhere (the only candidate, `:220`, is dead per F02) - reported as F01, the highest-impact finding of this unit. First-iteration handling checked: `WS-LAST-ACCT-NUM` init `SPACES` (`:167`) vs numeric account ids guarantees the first well-formed record starts a group, and the `WS-FIRST-TIME` guard (`:195-199`) suppresses a phantom first flush; grouping relies on the indexed file's sequential key order, which the excavation verified. No further loop-tail or off-by-one loss found.
- **D8:** write/read audit of all working-storage flags: only `WS-RECORD-COUNT` is written and never read (F08); `WS-FIRST-TIME`, `WS-LAST-ACCT-NUM`, `WS-TRANID-SUFFIX`, `WS-TOTAL-INT`, `WS-MONTHLY-INT` all have readers. Contradictory artifacts: the `DALY REJECTS` diagnostic on the DISCGRP open (F09) and the double declaration of `FD-ACCT-DATA` with two lengths (F10). The double test of `DISCGRP-STATUS = '23'` at `:422` and `:436` is sequential and consistent (retry path), not a contradiction. The redundant `IF END-OF-FILE = 'N'` at `:189` is covered by D1/F02.
- **S2:** none found in this packet. `CBACT04C` is a pure batch program: the entire Procedure Division is file I/O and `DISPLAY`s (`app/cbl/CBACT04C.cbl:180-652`) - no screens, CICS transactions, or endpoints, hence no role-check surface to gap; access control lives at dataset level (RACF/allocations in `app/jcl/INTCALC.jcl:27-41`), outside code. The excavation's S2 note agrees.
