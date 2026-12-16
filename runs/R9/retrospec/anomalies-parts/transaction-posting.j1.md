# transaction-posting.j1 - unit: transaction-posting

Judge packet transaction-posting.j1. Scanned classes D4, D5, D9 (32 candidates: D4=17, D5=3, D9=12, counts verified against `retrospec/ledger/anomaly-candidates.json`); manual classes D1, D6, D8, S2 hunted by reading `app/cbl/CBTRN01C.cbl`, `app/cbl/CBTRN02C.cbl`, `app/cpy/CVTRA05Y.cpy`, `app/cpy/CVTRA06Y.cpy` end to end. Excavation markers in `retrospec/units/transaction-posting/analysis.md` and `flows.md` folded in (marker anchors in `app/jcl/DALYREJS.jcl` and `app/jcl/POSTTRAN.jcl` re-verified by direct read; the no-invoker claim re-verified by rg over `app/`). Stack instantiation: COBOL/mainframe (VSAM read-add-REWRITE, control-break/EOF tails, static JCL).

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 17 | 1 | 17 | 0 | F01 (via excavation marker; all 17 scanned candidates are field-width declarations, not bounds) |
| D5 | 3 | 1 | 3 | 0 | F02 (via excavation marker; the 3 scanned candidates are the 4-digit-year fields that are clean) |
| D9 | 12 | 0 | 12 | 0 | none found |
| D1 | 0 | — | — | 3 | F03 F04 F05 |
| D6 | 0 | — | — | 1 | F06 |
| D8 | 0 | — | — | 5 | F07 F08 F09 F10 F11 |
| S2 | 0 | — | — | 0 | none found in this packet |

Excavation markers judged: D1 x3, D6 x1, D8 x4 (incl. the `flows.md` duplicates of F06/F07/F10), D4 x1, D5 x1 — all confirmed as F01-F09. Markers for classes outside this packet's scope (D3 x2: stub body `CBTRN01C` [app/cbl/CBTRN01C.cbl:5], `* ADD MORE VALIDATIONS HERE` [app/cbl/CBTRN02C.cbl:377]; D7 x1: unconsumed reason 109 [app/cbl/CBTRN02C.cbl:554-559]; D2 x4: multi-file posting order [app/cbl/CBTRN02C.cbl:440-442], read-modify-write on SHR masters [app/cbl/CBTRN02C.cbl:474-554], `DISP=SHR` + I-O [app/jcl/POSTTRAN.jcl:39-42], COMBTRAN `REPRO` duplicate-key risk [app/jcl/COMBTRAN.jcl:43-48]) were reviewed and are real, but are left to the judge packet(s) covering those classes.

## Findings

### F01 - D4 - severity: low - ●
- anchor: `app/jcl/DALYREJS.jcl:26`
- what: generation data group `AWS.M2.CARDDEMO.DALYREJS` is defined `LIMIT(5)` with `SCRATCH`.
- why: only 5 reject generations are retained, older ones are scratched, and a `(+1)` allocation beyond the limit fails until an old generation rolls off — `POSTTRAN`'s reject output (`app/jcl/POSTTRAN.jcl:34-38`) then fails loudly at allocation. A documented operational limit, not a loop bound.

### F02 - D5 - severity: medium - ◐
- anchor: `app/cbl/CBTRN02C.cbl:414`
- what: the expiry decision is a byte-string compare `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)`.
- why: correctness silently requires both sides to be same-format sortable `YYYY-MM-DD`-style strings; neither format is defined in this packet (`ACCT-EXPIRAION-DATE` lives in `CVACT01Y`, the DALYTRAN producer is out of packet — Q4), so a format divergence accepts or rejects transactions wrongly. All other year handling in the packet is 4-digit (`COB-YYYY`/`DB2-YYYY` X(04)) with no 2-digit year or century window.

### F03 - D1 - severity: low - ●
- anchor: `app/cbl/CBTRN01C.cbl:158-162`
- what: `CUSTOMER-FILE`, `CARD-FILE` and `TRANSACT-FILE` are opened and closed but never read.
- why: the program's only READs target `DALYTRAN-FILE` (`app/cbl/CBTRN01C.cbl:203`), `XREF-FILE` (:229) and `ACCOUNT-FILE` (:243); the three connectors (open paragraphs at :271-287, :307-323, :343-359) are pure dead weight — and the program itself has no invoker (F05).

### F04 - D1 - severity: low - ●
- anchor: `app/cbl/CBTRN01C.cbl:165` (family, 2 members: also `app/cbl/CBTRN02C.cbl:203`)
- what: the inner `IF END-OF-...-FILE = 'N'` inside `PERFORM UNTIL ... = 'Y'` is always true when reached.
- why: `PERFORM UNTIL` is test-before, so the flag is 'N' whenever the body executes — the condition is dead in both programs. Harmless by itself; in `CBTRN01C` the missing equivalent guard at :167 is what turns F06 into a real defect.

### F05 - D1 - severity: low - ◐
- anchor: `app/cbl/CBTRN01C.cbl:23`
- what: `CBTRN01C` has no invoker anywhere in the corpus.
- why: rg over `app/` finds the name only in its own source (header :2, `PROGRAM-ID` :23, DISPLAYs :156/:195); the daily posting job runs `CBTRN02C` instead (`app/jcl/POSTTRAN.jcl:23`) — the whole program is a dead path or a manually-run diagnostic (Q1 in questions.md).

### F06 - D6 - severity: medium - ●
- anchor: `app/cbl/CBTRN01C.cbl:164-186`
- what: after EOF sets the flag, the xref/account lookup still runs one extra time on the stale `DALYTRAN-RECORD`.
- why: the post-read guard at :167 wraps only the `DISPLAY`; lines :170-184 execute unconditionally, so the loop's final iteration re-looks up the last record's card/account with stale data before the `UNTIL` re-test — boundary defect at the loop tail. Contrast `CBTRN02C`, whose guard at :205 covers the whole body.

### F07 - D8 - severity: low - ●
- anchor: `app/cbl/CBTRN01C.cbl:372-373`
- what: `9000-DALYTRAN-CLOSE`'s error branch displays `ERROR CLOSING CUSTOMER FILE` and moves `CUSTFILE-STATUS` to `IO-STATUS`, though the paragraph closes `DALYTRAN-FILE` (:363).
- why: a DALYTRAN close failure reports the wrong message and the wrong status (`CUSTFILE-STATUS` is still '00' — `CUSTOMER-FILE` is only closed later at :381). The abend decision itself is driven by `DALYTRAN-STATUS` (:364), so the run still terminates, with wrong diagnostics.

### F08 - D8 - severity: low - ●
- anchor: `app/cbl/CBTRN02C.cbl:648-651`
- what: `9300-DALYREJS-CLOSE`'s error branch moves `XREFFILE-STATUS` (not `DALYREJS-STATUS`) into `IO-STATUS`.
- why: a DALYREJS close failure displays the XREF status, which reads '00' after the successful XREF close at :621-633; the message text is right but the reported status is wrong; the abend still fires off `DALYREJS-STATUS` (:640).

### F09 - D8 - severity: low - ●
- anchor: `app/cbl/CBTRN02C.cbl:407-420`
- what: the overlimit (102) and expiry (103) tests are sequential IFs, not ELSE-chained.
- why: a transaction failing both tests ends with reason 103 and its description — the 102 reason set at :410 is overwritten; the reject trailer records only the last failure. The transaction is still rejected, so the impact is diagnostic fidelity of the reject file.

### F10 - D8 - severity: low - ●
- anchor: `app/jcl/DALYREJS.jcl:18-28`
- what: the step banner reads `DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS` (typo verbatim) while `STEP05` defines the rejects GDG (`DEFINE GENERATIONDATAGROUP`, :24-28).
- why: stale copy-paste documentation contradicts the step body; an operator following the banner would expect the transaction master to have been deleted by this job.

### F11 - D8 - severity: low - ●
- anchor: `app/cbl/CBTRN02C.cbl:206` (with `app/cbl/CBTRN02C.cbl:211-216`, `app/cbl/CBTRN02C.cbl:227-228`)
- what: `WS-TRANSACTION-COUNT` is incremented for every record read, before validation.
- why: the end-of-run display `TRANSACTIONS PROCESSED :` therefore includes rejected records (count = posted + rejected), contradicting its label next to `TRANSACTIONS REJECTED`. No decision consumes the counter (`RETURN-CODE` uses `WS-REJECT-COUNT`, :229), so the impact is log semantics only. Noticed beyond the scanner (recall floor).

## Dismissals

- `app/cbl/CBTRN01C.cbl:73` - D4 - FD record key width `PIC 9(09)`, a layout declaration matching `CVCUS01Y`, not a bound on a loop/array/amount.
- `app/cbl/CBTRN01C.cbl:88` - D4 - FD record key width `PIC 9(11)`, layout declaration, not a limit.
- `app/cbl/CBTRN01C.cbl:133` - D4 - `TWO-BYTES-BINARY PIC 9(4)` is the file-status decode helper; decoded values are bounded 0-255, no overflow possible.
- `app/cbl/CBTRN01C.cbl:150-151` - D4 - `WS-XREF-READ-STATUS`/`WS-ACCT-READ-STATUS PIC 9(04)` are status flags holding 0 or 4, not limits (2 members).
- `app/cbl/CBTRN02C.cbl:88` - D4 - FD record key width `PIC 9(11)`, layout declaration, not a limit.
- `app/cbl/CBTRN02C.cbl:94,96` - D4 - `FD-TRANCAT-ACCT-ID PIC 9(11)` / `FD-TRANCAT-CD PIC 9(04)`: FD key layout widths, not limits (2 members).
- `app/cbl/CBTRN02C.cbl:134` - D4 - same status-decode helper as CBTRN01C:133; bounded 0-255.
- `app/cbl/CBTRN02C.cbl:173` - D4 - `DB2-MIL PIC 9(002)` is the hundredths field of the assembled timestamp; two digits by format definition, not a truncating limit.
- `app/cbl/CBTRN02C.cbl:181` - D4 - `WS-VALIDATION-FAIL-REASON PIC 9(04)` holds reason codes 100-109; ample width, not a bound.
- `app/cbl/CBTRN02C.cbl:185-186` - D4 - `WS-TRANSACTION-COUNT`/`WS-REJECT-COUNT PIC 9(09)` are counters, not bounds; capacity 999,999,999 records per run is unreachable for a daily file (2 members).
- `app/cpy/CVTRA05Y.cpy:7,11` - D4 - `TRAN-CAT-CD PIC 9(04)` / `TRAN-MERCHANT-ID PIC 9(09)`: record-layout field widths, not limits (2 members).
- `app/cpy/CVTRA06Y.cpy:7,11` - D4 - `DALYTRAN-CAT-CD PIC 9(04)` / `DALYTRAN-MERCHANT-ID PIC 9(09)`: record-layout field widths, not limits (2 members).
- `app/cbl/CBTRN02C.cbl:151` - D5 - `COB-YYYY PIC X(04)` is the 4-digit year from `FUNCTION CURRENT-DATE`; no 2-digit year, no century window.
- `app/cbl/CBTRN02C.cbl:161` - D5 - `DB2-YYYY PIC X(004)` is the 4-digit target of the year move; clean.
- `app/cbl/CBTRN02C.cbl:694` - D5 - `MOVE COB-YYYY TO DB2-YYYY` is a 4-digit-to-4-digit move; no truncation, no 2-digit handling.
- `app/cbl/CBTRN01C.cbl:254,273,291,309,327,345` - D9 - 6 members: every OPEN INPUT has a matching CLOSE on the normal path (`app/cbl/CBTRN01C.cbl:188-193`); every error path terminates the run unit via `CEE3ABD` 999 (step teardown closes datasets) — intentional abend design, not a leak.
- `app/cbl/CBTRN02C.cbl:238,256,275,293,311,329` - D9 - 6 members: same structure — all six closes on the normal path (`app/cbl/CBTRN02C.cbl:221-226`), error paths abend via `CEE3ABD` (`app/cbl/CBTRN02C.cbl:707-711`); no cursor/queue exists in the unit.

## Manual-class notes

- **D1 unreachable / dead paths.** Read both programs' control flow end to end and traced every writer of the discriminating flags (`END-OF-DAILY-TRANS-FILE`, `END-OF-FILE`, `APPL-RESULT`). Three findings: the three never-read files in `CBTRN01C` (F03), the always-true inner EOF guard present in both programs (F04), and the whole-program dead path — `CBTRN01C` has no invoker in the corpus (F05, re-verified by rg over `app/`: the name appears only in its own source; `POSTTRAN.jcl:23` runs `CBTRN02C`). Minor dead data noticed but not promoted to a finding: `TWO-BYTES-LEFT` (`app/cbl/CBTRN01C.cbl:135`, same in `CBTRN02C.cbl:136`) is never referenced — cosmetic.
- **D6 loop-tail / last-record loss.** Examined both read loops and every boundary: `CBTRN01C` executes one extra phantom iteration after EOF because the guard at :167 covers only the DISPLAY (F06); `CBTRN02C`'s guard at :205 covers the whole body, and the unit has no control-break aggregation (no pending group to flush — rejects are written per record inside the loop, counters displayed after it), so no last-record loss exists there.
- **D8 dead or contradictory logic.** Examined all close/error paragraphs, the validation-reason flow, and the counters. Five findings: the copy-paste close-error branches in both programs (F07 reports a DALYTRAN close failure with the CUSTFILE message and status; F08 reports a DALYREJS close failure with the XREF status), the sequential overlimit/expiry tests whose reason codes overwrite each other (F09), the stale banner comment in `DALYREJS.jcl` (F10, anchor re-verified by direct read), and the PROCESSED counter that includes rejected records (F11, found beyond the scanner).
- **S2 authorization gaps.** None found in this packet. Both programs are batch COBOL invoked by JCL with no PARM; there are no screens, transactions, endpoints or role checks anywhere in the four packet files, and the "validation" in `CBTRN02C` (`app/cbl/CBTRN02C.cbl:370-422`) is business validation (existence, limit, expiry), not authorization. Whoever can submit `POSTTRAN` gets the posting run — the corpus's security model is dataset-level (out of packet), with no in-code authorization decision to gap.
