# account-management.j2 - unit: account-management

Stack instantiation used (cobol, jcl, sql): D4 = PIC clause / OCCURS bounds / hardcoded amounts and record-length constants; D9 = COBOL batch files OPEN without matching CLOSE before GOBACK; D1 = guards testing 88-levels whose SET statements are commented out, WHEN branches preempted by an earlier EVALUATE, code after an all-exiting EVALUATE; D6 = control-break / EOF-tail flush (batch copy loops and CICS state machines — no aggregation loops in this unit); D8 = conditions with duplicated operands, failure states produced but never consumed, duplicate/dead declarations; S2 = master-file update/display transactions with no in-program role check (user-type flag set but never read).

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 42 | 3 | 39 | 2 (scanner-missed) | F01, F02 (family of 2), F03, F04 |
| D9 | 6 | 3 | 3 | 0 | F05 (family of 3) |
| D1 | 0 | - | - | 3 | F06, F07, F08 |
| D6 | 0 | - | - | 0 | none found in this packet |
| D8 | 0 | - | - | 6 | F09, F10, F11, F12, F13, F14 |
| S2 | 0 | - | - | 1 | F15 |

Scanned candidates: 48 judged (6 confirmed, 42 dismissed — D4's 3 confirmed candidates anchor F01 and the two members of F02; D9's 3 confirmed candidates collapse into the single family finding F05).

## Findings

### F01 - D4 - severity: low - ●
- anchor: `app/cbl/CBACT01C.cbl:74` (populating code `app/cbl/CBACT01C.cbl:253-261`, per-record reinit `app/cbl/CBACT01C.cbl:169`)
- what: `ARR-ACCT-BAL OCCURS 5 TIMES` reserves five balance/debit pairs in the ARRY-FILE record, but `1400-POPUL-ARRAY-RECORD` only ever writes indices (1), (2), (3); the `INITIALIZE ARR-ARRAY-REC` per record leaves slots 4-5 permanently zero.
- why: documented limit — the array bound is 5 while the effective bound is 3; two always-zero slots are written to every output record (dead capacity). No writer exceeds index 3, so there is no overflow; a rewrite for parity must reproduce the 5-slot layout and the zero tail.

### F02 - D4 - severity: medium - ●
- anchor: `app/cbl/COACTUPC.cbl:856` (guard `app/cbl/COACTUPC.cbl:880`, fixed-length reads `app/cbl/COACTUPC.cbl:888-892`); family member `app/cbl/COACTVWC.cbl:259` (guard `app/cbl/COACTVWC.cbl:282`, reads `app/cbl/COACTVWC.cbl:288-292`)
- what: `DFHCOMMAREA ... OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` declares only the CICS maximum; the entry guard tests solely `IF EIBCALEN IS EQUAL TO 0`, then both programs `MOVE DFHCOMMAREA (1:LENGTH OF CARDDEMO-COMMAREA)` and `(LENGTH OF CARDDEMO-COMMAREA + 1: LENGTH OF WS-THIS-PROGCOMMAREA)` regardless of the actual length received.
- why: any commarea shorter than `LENGTH OF CARDDEMO-COMMAREA + LENGTH OF WS-THIS-PROGCOMMAREA` (but non-zero) makes the reference-modified reads run past the received area — garbage program state or a storage violation; the required minimum length is never enforced. Correctness risk under edge conditions (a truncated commarea).

### F03 - D4 - severity: medium - ● (scanner-missed)
- anchor: `app/cbl/CBACT01C.cbl:236-238` (also `app/cbl/CBACT01C.cbl:256`, `app/cbl/CBACT01C.cbl:258`, `app/cbl/CBACT01C.cbl:259-260`)
- what: hardcoded demo amounts are written into the output files instead of source data: `MOVE 2525.00 TO OUT-ACCT-CURR-CYC-DEBIT` whenever the source debit is zero, and `ARR-ACCT-CURR-CYC-DEBIT(1..3)` / `ARR-ACCT-CURR-BAL(3)` receive the constants 1005.00, 1525.00, -1025.00, -2500.00.
- why: OUTFILE and ARRYFILE record fabricated financial values — for zero-debit accounts the debit becomes 2525.00, and the array record's debit/balance entries are constants unrelated to the account read; a parity rewrite must reproduce these constants verbatim or knowingly change the outputs.

### F04 - D4 - severity: medium - ● (scanner-missed)
- anchor: `app/cbl/COACTUPC.cbl:1605-1611` (edit body `app/cbl/COACTUPC.cbl:2109-2178`)
- what: the zip edit sets `MOVE 5 TO WS-EDIT-ALPHANUM-LENGTH` and validates only `ACUP-NEW-CUST-ADDR-ZIP(1:5)` (numeric, non-zero), while the field is `PIC X(10)` (line 809) and the whole 10 characters are stored unvalidated via `MOVE ACUP-NEW-CUST-ADDR-ZIP TO CUST-UPDATE-ADDR-ZIP` (line 4025).
- why: characters 6-10 of the zip bypass all validation (e.g. `12345-6789` or `12345AB!@#` pass with only the first 5 checked) — the hardcoded 5 is inconsistent with the 10-character field; data-quality/correctness risk under edge input, and the state-zip cross check (line 2537-2538) likewise sees only the first 2 positions.

### F05 - D9 - severity: medium - ●
- anchor: `app/cbl/CBACT01C.cbl:336`, `app/cbl/CBACT01C.cbl:354`, `app/cbl/CBACT01C.cbl:372` (only CLOSE in the program: `app/cbl/CBACT01C.cbl:390`)
- what: OUT-FILE, ARRY-FILE and VBRC-FILE are `OPEN OUTPUT` at 336/354/372 and written throughout the run, but the shutdown path performs only `PERFORM 9000-ACCTFILE-CLOSE` (line 156), which CLOSEs ACCTFILE-FILE alone; GOBACK at line 160 leaves the three output files unclosed.
- why: unclosed QSAM output files depend on the run-unit's implicit close at step end — buffered tail records are at risk (lost on abnormal termination; disposition relies on system close), and no explicit flush/close point exists in the program. Family of 3 candidates confirmed here (336, 354, 372); the input file's OPEN at 319 is properly matched by the CLOSE at 390.

### F06 - D1 - severity: medium - ●
- anchor: `app/cbl/COACTUPC.cbl:3627` (setter commented at `app/cbl/COACTUPC.cbl:3719`), `app/cbl/COACTUPC.cbl:3636` (setter commented at `app/cbl/COACTUPC.cbl:3769`); family members `app/cbl/COACTVWC.cbl:704` (setter commented at `app/cbl/COACTVWC.cbl:792`), `app/cbl/COACTVWC.cbl:713` (setter commented at `app/cbl/COACTVWC.cbl:842`)
- what: the `IF DID-NOT-FIND-ACCT-IN-ACCTDAT` / `IF DID-NOT-FIND-CUST-IN-CUSTDAT` guards in 9000-READ-ACCT can never fire — the only `SET ... TO TRUE` statements for those 88-levels are commented out in both programs (grep-verified: no other writer exists).
- why: dead guards with live consequences: when the account master READ returns NOTFND (or WHEN OTHER), flow falls through to the customer READ and to the store/display step with an ACCOUNT-RECORD that was never refreshed — in COACTUPC 9500-STORE-FETCHED-DATA moves stale/uninitialized account fields into ACUP-OLD-* and in COACTVWC 1200-SETUP-SCREEN-VARS displays them under `IF FOUND-ACCT-IN-MASTER OR FOUND-CUST-IN-MASTER`; the user is shown a previous account's balances/limits (or garbage) for an account that does not exist, plus a misleading lock error if F5 is pressed.

### F07 - D1 - severity: low - ●
- anchor: `app/cbl/COACTUPC.cbl:2625-2632` (preempting branch `app/cbl/COACTUPC.cbl:979`)
- what: `WHEN ACUP-CHANGES-OKAYED-AND-DONE` inside 2000-DECIDE-ACTION's EVALUATE is unreachable: 2000-DECIDE-ACTION only runs via the `WHEN OTHER` of the main EVALUATE (line 996), and the earlier `WHEN ACUP-CHANGES-OKAYED-AND-DONE` (line 979) intercepts that state first.
- why: dead branch — the key-reset body (MOVE ZEROES/LOW-VALUES to CDEMO-ACCT-ID, CDEMO-CARD-NUM, CDEMO-ACCT-STATUS) never executes; that behavior is instead (partially) covered by the 0000-MAIN branch at 981-983. Cosmetic dead code a rewrite must not rely on.

### F08 - D1 - severity: low - ●
- anchor: `app/cbl/COACTVWC.cbl:385-392`
- what: the post-EVALUATE error handler (`IF INPUT-ERROR / MOVE WS-RETURN-MSG TO CCARD-ERROR-MSG / PERFORM 1000-SEND-MAP / GO TO COMMON-RETURN`) is unreachable code — every branch of the preceding EVALUATE (323-383) either XCTLs, `GO TO COMMON-RETURN`, or ends the task inside SEND-PLAIN-TEXT's `EXEC CICS RETURN`.
- why: dead code (the comment "If we had an error ... that slipped through" describes a case that cannot occur); a rewrite can drop it or keep it as unreachable parity text.

### F09 - D8 - severity: medium - ●
- anchor: `app/cbl/COACTUPC.cbl:2234-2244` (bugged conjunct `app/cbl/COACTUPC.cbl:2238-2239`)
- what: the "phone is blank" test in 1260-EDIT-US-PHONE-NUM reads `(NUMA EQUAL SPACES OR NUMA EQUAL LOW-VALUES) AND (NUMB EQUAL SPACES OR NUMB EQUAL LOW-VALUES) AND (NUMA EQUAL SPACES OR NUMC EQUAL LOW-VALUES)` — the third conjunct re-tests NUMA instead of completing the intended all-parts-blank check (NUMC is only tested against LOW-VALUES, never against SPACES).
- why: contradictory/duplicated condition: with area and prefix blank (SPACES) and any line-number content, the whole test is TRUE, so a partially-entered phone (only the 4-digit line number) is silently accepted as "not supplied" and later persisted by the STRING at 4027-4041 as `(   )   -9999`-style garbage; conversely area+prefix LOW-VALUES with line-number SPACES is rejected as an error (NUMC=SPACES fails the LOW-VALUES test) — asymmetric, unintended behavior in both directions.

### F10 - D8 - severity: high - ●
- anchor: `app/cbl/CBACT01C.cbl:236-238` (loop context `app/cbl/CBACT01C.cbl:165-178`)
- what: 1300-POPUL-ACCT-RECORD moves every OUT-ACCT-* field unconditionally except `OUT-ACCT-CURR-CYC-DEBIT`, which is assigned only inside `IF ACCT-CURR-CYC-DEBIT EQUAL TO ZERO` (to the constant 2525.00); the read loop initializes ARR-ARRAY-REC and VBRC-REC1 per record but never OUT-ACCT-REC.
- why: for every account whose source debit is non-zero, OUT-ACCT-CURR-CYC-DEBIT is not refreshed — OUTFILE records carry the previous account's debit value (or 2525.00 from an earlier zero-debit account, or uninitialized content for the first record): systematically wrong financial data in the output file; a bug-for-bug rewrite must reproduce the conditional write exactly as-is.

### F11 - D8 - severity: high - ●
- anchor: `app/cbl/COACTUPC.cbl:3936-3942` (unconsumed state produced here); consuming EVALUATE `app/cbl/COACTUPC.cbl:2606-2615`; success display `app/cbl/COACTUPC.cbl:2968-2969`
- what: 9600-WRITE-PROCESSING sets `COULD-NOT-LOCK-CUST-FOR-UPDATE` (88, line 3939) when the customer READ UPDATE fails, but no statement anywhere evaluates that condition (grep-verified: declaration 519, SET 3939, no consumer); the post-write EVALUATE in 2000-DECIDE-ACTION tests only COULD-NOT-LOCK-ACCT-FOR-UPDATE, LOCKED-BUT-UPDATE-FAILED and DATA-WAS-CHANGED-BEFORE-UPDATE, so the customer-lock failure falls into `WHEN OTHER` → `SET ACUP-CHANGES-OKAYED-AND-DONE`.
- why: state produced but never read: the screen then shows "Changes committed to database" (CONFIRM-UPDATE-SUCCESS, 2968-2969) although nothing was updated — the user is told a failed save succeeded, with the actual failure message overwritten by the success flow; wrong correctness result on a lock-contention edge.

### F12 - D8 - severity: low - ●
- anchor: `app/cbl/COACTUPC.cbl:497-498` and `app/cbl/COACTUPC.cbl:513-514`; `app/cbl/COACTVWC.cbl:53` and `app/cbl/COACTVWC.cbl:57`; `app/cbl/COACTVWC.cbl:408-413`
- what: duplicate declarations: 88-level DID-NOT-FIND-ACCT-IN-CARDXREF is declared twice on WS-RETURN-MSG in COACTUPC with two different values ('...account card xref file' at 497 vs '...cards database' at 513); 88-level INPUT-PENDING is declared on both WS-INPUT-FLAG and WS-PFK-FLAG in COACTVWC (53, 57); paragraph 0000-MAIN-EXIT appears twice in COACTVWC (408-410, 411-413).
- why: all the duplicated 88-names have zero procedure-division references (grep-verified) and the second 0000-MAIN-EXIT copy is unreachable, so they are dead — but the same-name/same-item declarations are at minimum a duplicate-name hazard (ambiguous or rejected by the compiler); a rewrite must decide which declaration survives.

### F13 - D8 - severity: low - ●
- anchor: `app/cbl/COACTUPC.cbl:361-369`
- what: WS-EDIT-DATE-X (X(10)) with its dash-positioned parts REDEFINES (362-367) and a `PIC 9(10)` numeric REDEFINES (368-369) is never referenced in the procedure division (grep-verified: only the declaration exists).
- why: dead working-storage; the numeric view is additionally contradictory (a 'YYYY-MM-DD' string redefined as 9(10) is nonnumeric whenever the dashes are present). No runtime effect — dates flow through WS-EDIT-DATE-CCYYMMDD (CSUTLDWY) instead.

### F14 - D8 - severity: low - ●
- anchor: `app/cbl/COACTVWC.cbl:546-552`
- what: the cursor-position EVALUATE in 1300-SETUP-SCREEN-ATTRS discriminates `WHEN FLG-ACCTFILTER-NOT-OK / WHEN FLG-ACCTFILTER-BLANK → MOVE -1 TO ACCTSIDL` and `WHEN OTHER → MOVE -1 TO ACCTSIDL` — every branch assigns the identical value.
- why: dead discrimination: the condition structure has no effect on the outcome (cursor always lands on the account-id field); cosmetic/contradictory logic that a rewrite may flatten.

### F15 - S2 - severity: high - ◐
- anchor: `app/cbl/COACTUPC.cbl:4065-4071` (account REWRITE), `app/cbl/COACTUPC.cbl:4085-4091` (customer REWRITE), `app/cbl/COACTUPC.cbl:947` (SET CDEMO-USRTYP-USER, never tested); `app/cbl/COACTVWC.cbl:496-522` (PII display incl. SSN/DOB/FICO), `app/cbl/COACTVWC.cbl:344`
- what: transaction CAUP REWRITEs account balances, credit limits and customer SSN/DOB/FICO into the master files, and transaction CAVW displays the same records, with no in-program authorization or role check; the commarea's CDEMO-USRTYP-* ('A'/'U') flags are SET on the XCTL exit path in both programs and never read (grep-verified).
- why: the update/view actions run without any in-program authorization decision — any protection must be external (sign-on program, menu dispatch, or CICS transaction security), which this packet's files cannot confirm; inferred gap (`◐`): if the external layer does not enforce roles on CAUP/CAVW, both master-file updates and PII display are unrestricted.

## Dismissals

- `app/cbl/CBACT01C.cbl:54`, `:58`, `:73`, `:124`, `:127` - D4 - record-layout mirrors of the 11-digit account id (FD key, OUT/ARR/VB records), same width as CVACT01Y ACCT-ID and every consumer in the corpus; no divergent bound.
- `app/cbl/CBACT01C.cbl:107`, `app/cbl/CBACT02C.cbl:53`, `app/cbl/CBACT03C.cbl:53` - D4 - TWO-BYTES-BINARY 9(4) diagnostic decoder for VSAM file-status bytes; maximum encoded value (255) is far below 9999, no overflow path (family of 3).
- `app/cbl/CBACT01C.cbl:122` - D4 - WS-RECD-LEN for the variable-length VBRC file; the only values set (12 at 288, 39 at 303) match VBRC-REC1/REC2 layouts exactly and sit inside the FD's 10-80 bound.
- `app/cbl/COACTUPC.cbl:89`, `:94`, `:99` - D4 - US phone part widths 3/3/4, format-driven and consistent with the map fields and the edit checks; no overflow (family of 3).
- `app/cbl/COACTUPC.cbl:120`, `:126`, `:129`, `:131` - D4 - SSN part widths 3/2/4 and full 9(09), format-driven, consistent with validation and storage fields (family of 4).
- `app/cbl/COACTUPC.cbl:360` - D4 - CUST-ACCT-ID-N 9(11) mirrors the account-id width used everywhere else.
- `app/cbl/COACTUPC.cbl:369` - D4 - the REDEFINES is dead storage (zero procedure references — reported as F13), but the width mirrors the X(10) base field; no bound is exceeded.
- `app/cbl/COACTUPC.cbl:378`, `:381` - D4 - CICS key fields mirroring CVCUS01Y CUST-ID 9(9) and CVACT01Y ACCT-ID 9(11); consistent.
- `app/cbl/COACTUPC.cbl:422` - D4 - ACCT-UPDATE-ID 9(11) mirrors ACCOUNT-RECORD (CVACT01Y); consistent.
- `app/cbl/COACTUPC.cbl:438`, `:450`, `:455` - D4 - CUST-UPDATE-ID/SSN 9(09) and FICO 9(03) mirror CVCUS01Y; FICO's 3 digits accommodate the validated 300-850 range (family of 3).
- `app/cbl/COACTUPC.cbl:673`, `:712`, `:744`, `:756` - D4 - ACUP-OLD commarea mirrors of entity field widths; consistent (family of 4).
- `app/cbl/COACTUPC.cbl:761`, `:800`, `:835`, `:847` - D4 - ACUP-NEW commarea mirrors of entity field widths; FICO 9(03) fits the 300-850 88; consistent (family of 4).
- `app/cbl/COACTVWC.cbl:75`, `:78` - D4 - CICS key fields mirroring customer/account id widths; consistent.
- `app/cpy/CVACT01Y.cpy:5` - D4 - canonical account entity layout (RECLN 300); the 11-digit id is the corpus-wide key width, matched by every file and copybook.
- `app/cpy/CVACT02Y.cpy:6` - D4 - card entity's account id mirrors the account-entity width.
- `app/cpy/CVACT02Y.cpy:7` - D4 - CARD-CVV-CD 9(03): a CVV is 3 digits by definition; matches storage and consumers.
- `app/cpy/CVACT03Y.cpy:6`, `:7` - D4 - xref record mirrors customer id 9(9) and account id 9(11); consistent (family of 2).
- `app/cbl/CBACT01C.cbl:319` - D9 - ACCTFILE-FILE is explicitly closed (`CLOSE ACCTFILE-FILE` at line 390).
- `app/cbl/CBACT02C.cbl:120` - D9 - CARDFILE-FILE is explicitly closed at line 138 (9000-CARDFILE-CLOSE).
- `app/cbl/CBACT03C.cbl:120` - D9 - XREFFILE-FILE is explicitly closed at line 138 (9000-XREFFILE-CLOSE).

## Manual-class notes

D1 (unreachable/dead paths): read the full control flow of both online programs and the three batch loops. Found three: the never-set NOTFND guards in COACTUPC/COACTVWC (F06 — verified by grep that the only SET statements are commented out), the preempted `WHEN ACUP-CHANGES-OKAYED-AND-DONE` branch in COACTUPC's 2000-DECIDE-ACTION (F07 — the state is intercepted by the earlier main-EVALUATE WHEN at 979), and COACTVWC's unreachable post-EVALUATE error handler (F08 — all EVALUATE branches exit the task or GO TO COMMON-RETURN). Also noted, below finding threshold: the inner `IF END-OF-FILE = 'N'` at `app/cbl/CBACT01C.cbl:148` (likewise `app/cbl/CBACT02C.cbl:75`, `app/cbl/CBACT03C.cbl:75`) is always true at that point because the enclosing PERFORM UNTIL already established it — a redundant but harmless re-test of the same flag two statements later, not a misbehaving dead branch.

D6 (loop-tail / last-record loss): none found in this packet. The three batch programs are single-level copy loops — each READ's record is written inline in the same iteration (1350/1450/1550/1575 in CBACT01C; DISPLAY-only in CBACT02C/03C) so no pending group exists at EOF; EOF is handled in-loop via file status '10' and the UNTIL condition, and no control-break, accumulation, or batching state exists to flush. The two online programs are EVALUATE-driven conversational state machines with no aggregation loops at all.

D8 (dead or contradictory logic): six findings. The duplicated-operand phone-blank condition (F09), the conditional-write of OUT-ACCT-CURR-CYC-DEBIT into a never-reinitialized output buffer (F10), the produced-but-never-consumed COULD-NOT-LOCK-CUST-FOR-UPDATE state that routes a customer-lock failure into the success path (F11), duplicate/unreferenced 88-level declarations and a duplicated paragraph (F12), the dead WS-EDIT-DATE-X storage with its contradictory numeric REDEFINES (F13), and COACTVWC's cursor-position EVALUATE whose branches are all identical (F14). Minor pattern noted below threshold: COACTVWC line 625 `SET FLG-ACCTFILTER-ISVALID TO TRUE` is immediately overwritten by 2210-EDIT-ACCOUNT's first statement (`SET FLG-ACCTFILTER-NOT-OK`, line 650) on every path, so the earlier SET is a no-op.

S2 (authorization gaps): one finding (F15). Both packet transactions act on account and customer master data — CAUP REWRITEs balances, limits, SSN, DOB and FICO; CAVW displays them — with no in-program authorization or role check; the only user-type references are `SET CDEMO-USRTYP-USER TO TRUE` on the XCTL exit paths (COACTUPC:947, COACTVWC:344), never tested. Whether an external layer (sign-on transaction, menu dispatch, or CICS transaction security) enforces roles on CAUP/CAVW cannot be determined from this packet's files, so the gap is reported `◐` for the cross-unit security assessment to confirm or close. The batch programs (CBACT01C/02C/03C) are JCL-driven with no interactive principal and no authorization surface — checked, nothing to report.
