# authorization-processing.j1 - unit: authorization-processing
## Coverage
| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D1 | 0 | - | - | 2 | F01, F02 |
| D4 | 61 | 3 | 58 | 1 | F03, F04, F05, F06 |
| D5 | 30 | 8 | 22 | 0 | F07, F08 |
| D6 | 0 | - | - | 1 | F09 |
| D7 | 23 | 0 | 23 | 2 | F10, F11 |
| D8 | 0 | - | - | 11 | F12-F22 |
| D9 | 6 | 0 | 6 | 1 | F23 |
| S1 | 4 | 0 | 4 | 0 | none found in this packet (all 4 dismissed: PASSWD=NO is absence of a password, not a credential) |
| S2 | 0 | - | - | 2 | F24, F25 |

Class instantiation used (stack profile: cobol, jcl, sql): D4 = OCCURS/PIC bounds and magic-value loop limits; D5 = 2-digit years, YYDDD complement encoding, century windows in DB2 TIMESTAMP_FORMAT; D7 = WHEN OTHER branches, ignored file/DL/I/MQ statuses; D9 = file/MQ-handle/PSB lifecycle; S1 = credentials in source or config files.

## Findings

### F01 - D1 - severity: high - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:707-714`
- what: the decline-reason branches WHEN CARD-NOT-ACTIVE ('4200'), ACCOUNT-CLOSED ('4300'), CARD-FRAUD ('5100'), MERCHANT-FRAUD ('5200') can never fire: no code in the unit ever sets those 88 values on WS-DECLINE-REASON-FLG (grep across the unit shows only INSUFFICIENT-FUND is ever SET, at COPAUA0C.cbl:670 and :678).
- why: the authorization decision (6000-MAKE-DECISION, COPAUA0C.cbl:660-683) compares only credit limit vs balance and never examines card/account status or fraud flags - 5600-READ-PROFILE-DATA, the paragraph that would source them, is a `CONTINUE` stub (COPAUA0C.cbl:647-654). Authorizations are approved for inactive/closed/fraud-flagged cards as long as they are under the limit.

### F02 - D1 - severity: high - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:305-314`
- what: the GU-failure abend check (lines 310-313, `IF PAUT-PCB-STATUS NOT EQUAL TO SPACES AND 'II'`) is nested inside `IF PAUT-PCB-STATUS = SPACES` (line 305) - the period at line 314 closes both IFs, so the error branch is unreachable exactly when the parent GU fails.
- why: when the qualified GU for a child's parent root fails (e.g. root missing from the load file), the child record is silently dropped: no ISRT, no abend, no counter - only the decorative DISPLAYs at lines 300/304 print. The load loses records without any signal.

### F03 - D4 - severity: medium - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:436-441`
- what: `CDEMO-CPVS-PAUKEY-PREV-PG` is PIC X(08) OCCURS 20 (COPAUS0C.cbl:120) but `CDEMO-CPVS-PAGE-NUM` has no bound: line 440 writes `CDEMO-CPVS-PAUKEY-PREV-PG(CDEMO-CPVS-PAGE-NUM)` after incrementing the page counter on every forward page (line 437-438), with no `> 20` test anywhere in the program.
- why: past 20 PF8 pages (100 authorizations on one account), the subscript exceeds the array and the MOVE corrupts adjacent commarea storage (CDEMO-CPVS-PAUKEY-LAST, page number, next-page flag, auth keys). COBOL without SSRANGE gives no diagnostic.

### F04 - D4 - severity: low - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:99`
- what: `P-EXPIRY-DAYS PIC 9(02)` bounds the expiry parameter accepted from SYSIN (ACCEPT PRM-INFO at CBPAUP0C.cbl:189) to two digits; the parm layout is 9(02)+FILLER X(01) (line 100).
- why: a SYSIN expiry value of 100 or more days is silently misparsed - the third digit lands in the FILLER and the expiry becomes a truncated 2-digit value (e.g. '100' -> 10 days), so authorizations are deleted sooner than configured.

### F05 - D4 - severity: low - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:58`
- what: `WS-DISPLAY-COUNT PIC 9(03)` receives `PA-APPROVED-AUTH-CNT` / `PA-DECLINED-AUTH-CNT` (S9(04) COMP, four digits) for screen display (COPAUS0C.cbl:788-791).
- why: counts of 1000 or more approved/declined authorizations lose their high-order digits on the summary screen (truncation, not rounding).

### F06 - D4 - severity: low - ●  (scanner missed; candidate was not in the D4 list)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:40`
- what: `WS-REQSTS-PROCESS-LIMIT PIC S9(4) COMP VALUE 500` is a hardcoded cap: the message loop ends after 500 messages per transaction invocation (COPAUA0C.cbl:339-343).
- why: with more than 500 queued authorization requests, the transaction returns after 500 and the remainder wait for the next MQ trigger; the limit is not configurable (all other tuning parms of this module live in SYSIN).

### F07 - D5 - severity: high - ●  (candidates CBPAUP0C.cbl:187, CBPAUP0C.cbl:282, COPAUA0C.cbl:874)
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:280-284`
- what: expiry age is computed as `WS-DAY-DIFF = CURRENT-YYDDD - WS-AUTH-DATE` on raw 5-digit YYDDD values, where WS-AUTH-DATE is the 99999-complement inversion of the stored key (`COMPUTE WS-AUTH-DATE = 99999 - PA-AUTH-DATE-9C`, line 280; encoding `PA-AUTH-DATE-9C = 99999 - WS-YYDDD` at COPAUA0C.cbl:874).
- why: the subtraction is only valid within one calendar year. Across a year boundary an auth from Dec 31 (YYDDD 25365) checked on Jan 2 (26002) yields WS-DAY-DIFF = 637, so every pending authorization older than the first day of January is treated as centuries-old and deleted (`WS-DAY-DIFF >= WS-EXPIRY-DAYS`, line 284) on the first batch run of the new year - premature deletion of fresh pending authorizations.

### F08 - D5 - severity: medium - ◐  (candidates COPAUS2C.cbl:39, :97, :103, :172, :228)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:95-114`
- what: the fraud-record timestamp is built from 2-digit-year parts: WS-AUTH-YY from PA-AUTH-ORIG-DATE(1:2) (line 103), then parsed by DB2 `TIMESTAMP_FORMAT(:AUTH-TS,'YY-MM-DD HH24.MI.SSNNNNNN')` (lines 171-172, 227-228), which applies an implicit DB2 century rule; the fraud report date is accepted as `MMDDYY(WS-CUR-DATE)` with DATESEP (line 97) and persisted as 'MM/DD/YY' into PA-FRAUD-RPT-DATE (line 101) while the DB2 column gets CURRENT DATE (line 194).
- why: fraud records stored in CARDDEMO.AUTHFRDS carry a century-ambiguous timestamp (DB2's YY window decides 19xx vs 20xx) and the IMS segment stores the report date as a 2-digit-year string with slashes - two different date representations for the same event, both century-ambiguous.

### F09 - D6 - severity: medium - ◐
- anchor: `app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:279-283`
- what: the child-unload loop ends only on GNP status 'GE' (line 273-278); a 'GB' falls into the `NOT EQUAL TO SPACES AND 'GE'` branch (line 279) and abends. The identical pattern is in DBUNLDGS.CBL:290-294.
- why: the sibling program CBPAUP0C.cbl:259-265 treats both 'GE' and 'GB' as the normal end of children for the same GNP-on-PAUTDTL1 call - evidence that GB is an anticipated status here. If IMS returns GB when the last root's children are exhausted (end of database), every unload of a database whose final root has children ends in a spurious 9999-ABEND with 4000-FILE-CLOSE skipped; the unload output is complete-but-RC16.

### F10 - D7 - severity: medium - ●  (scanner missed)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:832-845`
- what: the XREF NOTFND branch displays an error and re-sends the screen but sets no error flag and does not stop processing; GATHER-ACCOUNT-DETAILS then continues through GETACCTDATA-BYACCT (reads with the stale XREF-ACCT-ID), GETCUSTDATA-BYCUST, and the customer-name/address STRINGs (COPAUS0C.cbl:757-779). Same shape in the ACCT and CUST NOTFND branches (COPAUS0C.cbl:882-895, :933-946).
- why: after a failed account lookup, CARD-XREF-RECORD / ACCOUNT-RECORD / CUSTOMER-RECORD still hold the previous request's data, so the re-sent screen renders the previous customer's name, address and phone next to the 'not found' message - wrong PII displayed to the viewer.

### F11 - D7 - severity: medium - ◐  (scanner missed)
- anchor: `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:231-237`
- what: the root-file READ error branch (and the child-file twin at PAUDBLOD.CBL:283-289) only DISPLAYs 'ERROR READING ...' - it neither sets the loop's end flag nor abends.
- why: a persistent READ error status (not '00'/'10') leaves the PERFORM UNTIL condition unchanged, so the loop re-READs the same failing record forever: a batch job that hangs on a bad input file instead of failing.

### F12 - D8 - severity: high - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:156`
- what: `IF PA-APPROVED-AUTH-CNT <= 0 AND PA-APPROVED-AUTH-CNT <= 0` tests the same operand twice; PA-DECLINED-AUTH-CNT is never examined.
- why: the second test was plainly meant to be the declined counter. As-is, the summary segment is DLETed (6000-DELETE-AUTH-SUMMARY) whenever the approved count reaches 0 even while non-expired declined authorizations remain under it - the delete then fails (parent with children) and the batch abends, or, when children happen to be gone, drops the summary early.

### F13 - D8 - severity: high - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:441-457`
- what: 5000-PROCESS-AUTH resets only WS-DECLINE-FLG ('A', line 441), WS-XREF-READ-FLG and WS-ACCT-MASTER-READ-FLG (445-446) per message; WS-PAUT-SMRY-SEG-FLG (declared with no VALUE at COPAUA0C.cbl:134) is set only inside 5500-READ-AUTH-SUMMRY (:629/:631), which is skipped when the card is not found in XREF.
- why: within one task (the loop processes up to 500 messages), an unknown-card message that follows a message which found a summary inherits the stale 'Y' flag and the previous account's PENDING-AUTH-SUMMARY: the decision at COPAUA0C.cbl:665-671 then approves or declines the unknown card against another account's credit data and sends that decision in the MQ reply (no DB write occurs - 8000 is skipped). The first message of a task instead depends on uninitialised storage for the same branch.

### F14 - D8 - severity: high - ◐
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:810-822`
- what: PA-CASH-LIMIT is copied from the account record (line 811) but never read by the decision (6000-MAKE-DECISION uses only PA-CREDIT-LIMIT - PA-CREDIT-BALANCE, COPAUA0C.cbl:666-671); on every approved update `MOVE 0 TO PA-CASH-BALANCE` (line 818), and no code in the unit ever adds to PA-CASH-BALANCE (grep: only producers are the zeroing MOVE and the INITIALIZE at :802).
- why: cash-advance limits are never enforced - cash balance is structurally always zero, so the cash limit is display-only data on COPAUS0C (COPAUS0C.cbl:782-783, :794-795) while cash-type authorizations are approved against the general credit limit.

### F15 - D8 - severity: medium - ◐
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:287-293`
- what: the expiry cleanup decrements PA-APPROVED-AUTH-CNT / PA-DECLINED-AUTH-CNT and the amounts in working storage only, and never issues a REPL for the summary segment; PA-CREDIT-BALANCE is not decremented at all.
- why: the decrements exist only for the (typo-broken, F12) delete decision; the persisted summary keeps the counters and credit balance of the deleted expired authorizations, and COPAUA0C.cbl:666-671 keeps computing available amount against phantom holds for as long as the summary survives. Whether the posting/matching flow later repairs the balance is outside this unit's sources.

### F16 - D8 - severity: medium - ◐
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:160-164`
- what: `IF WS-AUTH-SMRY-PROC-CNT > P-CHKP-FREQ` compares a PIC 9(8) counter against P-CHKP-FREQ, which is PIC X(05) (CBPAUP0C.cbl:101) - the relation is evaluated as alphanumeric; the same mismatch is at line 360 (`WS-NO-CHKP >= P-CHKP-DIS-FREQ`).
- why: with the in-code default `MOVE 5 TO P-CHKP-FREQ` (line 202) the field holds '5    ', and '000000NN' > '5    ' is false for every realistic counter value (first byte '0' < '5'), so the periodic checkpoint never fires - only the final CHKP at line 169 runs; a run that abends midway restarts from the previous run's position.

### F17 - D8 - severity: medium - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:436-441`
- what: PROCESS-PF7-KEY decrements CDEMO-CPVS-PAGE-NUM (line 366) and repositions to PREV-PG(N), but PROCESS-PAGE-FORWARD unconditionally re-increments the counter at WS-IDX = 2 (line 437-438) and overwrites PREV-PG(N) with the just-displayed page's first key (line 439-440).
- why: after any PF7, the page counter is one higher than the page shown and the history slot for the forward page is clobbered with the current page's key: subsequent PF7s re-display the same page instead of reaching the 'top of page' guard (line 380-384), and later backward navigation lands on the wrong (older) page. Paging state is only repaired by a fresh ENTER (GATHER-DETAILS resets PAGE-NUM at line 347).

### F18 - D8 - severity: low - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:75-77`
- what: WK-CHKPT-ID-CTR (PIC 9(04) VALUE ZEROES) is never incremented anywhere in the program; every EXEC DLI CHKP (line 355) uses the constant ID 'RMAD' + '0000'.
- why: all checkpoints of a run share the same checkpoint identifier, so a restart cannot select a meaningful position even if the checkpoints fired (they do not - see F16).

### F19 - D8 - severity: low - ◐
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:95`
- what: WS-IMS-PSB-SCHD-FLG is declared PIC X(1) with no VALUE clause; the first `IF IMS-PSB-SCHD` test reads uninitialised storage (COPAUA0C.cbl:943; same declaration pattern at COPAUS0C.cbl:88 and COPAUS1C.cbl:89).
- why: before any SCHEDULE-PSB runs, the TERM/SYNCPOINT gate in the send/terminate paths is decided by whatever the task's storage happens to contain - a stale 'Y' from task-reuse issues a DLI TERM for a PSB that was never scheduled, and fresh storage silently skips the syncpoint.

### F20 - D8 - severity: low - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:801-808`
- what: PA-AUTH-STATUS and PA-ACCOUNT-STATUS (CIPAUSMY.cpy:21-22) are never written by any program in the unit (grep: no reference outside the copybook); the new-summary path uses `INITIALIZE ... REPLACING NUMERIC DATA BY ZERO` (line 802-803), which leaves alphanumeric items unchanged.
- why: summary segments inserted by COPAUA0C persist whatever stale bytes the PENDING-AUTH-SUMMARY buffer held; PA-ACCOUNT-STATUS (OCCURS 5, 10 bytes) is dead data in the database, and the summary screen's 'Acct Status' map field (ACCSTAT, COPAU00.bms:114) is never populated from it.

### F21 - D8 - severity: low - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:52-54`
- what: WS-ERR-FLG with 88s ERR-FLG-ON and ERR-FLG-OF (typo for OFF) and WS-LENGTH (line 34) are declared and never referenced in the procedure division.
- why: dead declarations; the typo'd 88 name shows the block was copied and abandoned rather than verified.

### F22 - D8 - severity: low - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:523`
- what: `DISPLAY 'RPT DT: ' PA-FRAUD-RPT-DATE` executes on every fraud REPL in the production path (UPDATE-AUTH-DETAILS).
- why: a debug statement left in the online program - it writes to the CICS default transient destination on each fraud update and reveals the developer was inspecting exactly the report-date field (which COPAUS2C stamps via the linkage commarea, COPAUS2C.cbl:101).

### F23 - D9 - severity: medium - ◐  (scanner missed)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:389-391`
- what: the request queue is read with `MQGMO-NO-SYNCPOINT + MQGMO-WAIT` (line 389) while the database writes are committed by a CICS SYNCPOINT per message (lines 334-336).
- why: the MQGET removes the request outside any syncpoint: if the transaction abends after the GET but before the reply PUT1 and SYNCPOINT, the IMS writes roll back but the request message is gone - the authorization request is lost with no reply and no trace (at-most-once processing by design).

### F24 - S2 - severity: high - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:176-257`
- what: the CPVS summary screen accepts any numeric account id from any terminal user and displays customer PII (name, address, phone), credit/cash limits, balances and the account's full pending-authorization history; the program contains no role, ownership or sign-on check (no EIBUSER / user-identity reference anywhere in the unit), only the pseudo-conversational commarea reentry test.
- why: account-data access is not authorized in the program: anyone who can start transaction CPVS (or reach COPAUS0C via XCTL) can enumerate any customer's authorization data; any transaction-level security would have to come from external CICS/RACF configuration not present in the sources.

### F25 - S2 - severity: high - ●
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:230-266`
- what: PF5 on the CPVD detail screen (MARK-AUTH-FRAUD) toggles the fraud state of a pending authorization - IMS REPL of the PAUTDTL1 segment (COPAUS1C.cbl:525-528) plus a CARDDEMO.AUTHFRDS insert/update via LINK to COPAUS2C (COPAUS1C.cbl:248-252, COPAUS2C.cbl:141-198) - with no authorization check of any kind.
- why: a state-changing, audit-relevant fraud action is reachable by any terminal user with the same absence of role checks as F24 (COPAUS2C, the linked subprogram, inherits the caller's absent check - it performs the DB2 write for whatever account id arrives in the commarea).

## Dismissals
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:126` - D4 - AUTH-KEYS OCCURS 5 matches the 5 screen rows; every subscript is bounded 1-5 by the loops at :424 and :611.
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:174` - D4 - standard CICS DFHCOMMAREA ODO on EIBCALEN, guarded by the EIBCALEN = 0 test at :190.
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:49-50` - D4 - display-conversion fields for resp/reas codes; no bound role (2 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:67,70` - D4 - key field formats (cust 9(09), acct 9(11)), no bound exercised (2 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:69` - D4 - fixed 10-entry lookup table, sorted as SEARCH ALL requires; unknown codes fall to AT END '9999-ERROR' display (:319-328), a visible not-silent fallback.
- `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:113,119` - D4 - commarea overlay-mirror fields mirroring the CPVS block layout so offsets line up across programs; never subscripted in COPAUS1C (2 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:154` - D4 - CICS commarea ODO idiom.
- `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:50` - D4 - account id field format.
- `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:94-95` - D4 - commarea key formats; offsets verified aligned with COPAUS2C's linkage (11+9+200) (2 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:35` - D4 - 9-digit HHMMSSmmm time format.
- `app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:75-76` - D4 - commarea key formats (2 members).
- `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:43-45` - D4 - date field formats; the YYDDD pair's real defect is the year-boundary arithmetic reported as F07 (3 members).
- `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:49` - D4 - key field format.
- `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:51-52` - D4 - counter declarations; the defective comparison is reported as F16 (2 members).
- `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:77` - D4 - chkpt id counter; never incremented - reported as F18, not a limit overflow.
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:53` - D4 - time field format.
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:55` - D4 - work field of the complement encoding; the encoding is by design (ordering), its misuse is F07.
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:61` - D4 - display-conversion field.
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:74,77` - D4 - key field formats (2 members).
- `app/app-authorization-ims-db2-mq/cpy/CIPAUSMY.cpy:20` - D4 - cust id field format.
- `app/app-authorization-ims-db2-mq/cpy/CIPAUSMY.cpy:22` - D4 - array never written or read in the unit (dead field) - no limit is exercised; reported as F20.
- `app/app-authorization-ims-db2-mq/cpy/CCPAURQY.cpy:26,30` - D4 - request field formats (2 members).
- `app/app-authorization-ims-db2-mq/cpy/CIPAUDTY.cpy:33,38` - D4 - segment field formats (2 members).
- `app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:59-61,65,67,68` - D4 - dead CBPAUP0C-template declarations; no expiry/CHKP/counter logic exists in this program (6 members).
- `app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:94` - D4 - chkpt id counter dead: the program issues no CHKP.
- `app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:124` - D4 - parm field dead: ACCEPT PRM-INFO is commented out (:188).
- `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:55-57,61,63,64` - D4 - dead template declarations; the program never uses dates/counters (CURRENT-YYDDD accepted at :194 is only DISPLAYed) (6 members).
- `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:92` - D4 - chkpt id dead: no CHKP call in the program.
- `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:130` - D4 - parm field dead: the program has no SYSIN accept.
- `app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:55-57,61,63,64` - D4 - dead template declarations (6 members).
- `app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:90` - D4 - chkpt id dead: no CHKP call in the program.
- `app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:120` - D4 - parm field dead: ACCEPT PRM-INFO is commented out (:179).
- `app/app-authorization-ims-db2-mq/bms/COPAU00.bms:51` - D5 - INITIAL is placeholder text; CURDATEO is overwritten at runtime by POPULATE-HEADER-INFO (COPAUS0C.cbl:740).
- `app/app-authorization-ims-db2-mq/bms/COPAU01.bms:51` - D5 - same placeholder, overwritten at COPAUS1C.cbl:422.
- `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:44` - D5 - declaration of the YYDDD field whose arithmetic defect is F07.
- `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:193` - D5 - display of the accepted date only; no arithmetic on it.
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:55` - D5 - complement-encoding work field; correct for key ordering, misuse is F07.
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:863,868` - D5 - FORMATTIME YYDDD into X(06) then (1:5) extraction is correct handling of the 5-char value (2 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:992` - D5 - error-log timestamp; log/display only, never computed on.
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:531,534,738,740` - D5 - screen rendering of stored 2-digit-year dates and header date; display-only, no century arithmetic (4 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:297,300,420,422` - D5 - same display-only pattern as COPAUS0C (4 members).
- `app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:60,186` - D5 - YYDDD accepted at :186 and never used (2 members).
- `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:56,194` - D5 - YYDDD accepted at :194 and never used (2 members).
- `app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:56,177` - D5 - YYDDD accepted at :177 and never used (2 members).
- `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:236,266` - D7 - WHEN OTHER branches DISPLAY the status and PERFORM 9999-ABEND (RC 16): loud termination, not a silent fallback (2 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:501,549,597,632` - D7 - WHEN OTHER logs a critical error to CSSL (9500-LOG-ERROR) and terminates the task via 9990-END-ROUTINE; nothing is swallowed (4 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:715` - D7 - generic '9000' reason-code fallback; unreachable in practice because the specific flags have no producer (F01), and it emits a visible code rather than continuing silently.
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:245,306,326` - D7 - user-feedback/validation branches (invalid key message, selection cleared, 'Invalid selection' error) - explicit terminal responses (3 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:473,506` - D7 - error message + WS-ERR-FLG set, which halts the page loop at its next UNTIL test (2 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:603,658` - D7 - defensive WHEN OTHER CONTINUE; WS-IDX is bounded 1-5 by the loops (2 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:846,896,947,985` - D7 - loud handling: ERR-FLG set, message STRINGed, screen re-sent (4 members).
- `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:193,452,478,507` - D7 - loud: message + ERR-FLG (+ screen resend); 539 additionally rolls the transaction back (5 members with :539).
- `app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:195,203` - D9 - commented-out OPEN statements: the file path was replaced by GSAM ISRT calls (3100/3200); no handle exists to leak (2 members).
- `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:201,209` - D9 - input files opened with status checks and closed at 4000-FILE-CLOSE (:343, :350) on the normal path; the abend path exits via GOBACK where the runtime closes files - input files, nothing buffered to lose (2 members).
- `app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:186,194` - D9 - output files opened with status checks, closed at 4000-FILE-CLOSE (:291, :298); the abend path leaves the close to the LE close-at-run-unit-end - incomplete-output risk is inherent to abending, not a handle leak (2 members).
- `app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:18` - S1 - PASSWD=NO declares no DB-level password: absence of a credential, not a plaintext secret in source; nothing to leak (posture noted under S2).
- `app/app-authorization-ims-db2-mq/ims/DBPAUTX0.dbd:18` - S1 - same PASSWD=NO absence-of-password on the index DBD.
- `app/app-authorization-ims-db2-mq/ims/PADFLDBD.DBD:22` - S1 - same on the GSAM detail-file DBD.
- `app/app-authorization-ims-db2-mq/ims/PASFLDBD.DBD:22` - S1 - same on the GSAM summary-file DBD.

## Manual-class notes

**D1 (unreachable / dead paths).** Read every EVALUATE/IF tree in the unit's seven programs end to end. Confirmed two dead-branch defects: F01 (decline-reason branches with no producer of the matched values, fed by the 5600-READ-PROFILE-DATA `CONTINUE` stub at COPAUA0C.cbl:647-654) and F02 (PAUDBLOD's GU-failure abend nested inside the success test). The trailing EXIT paragraphs after GOBACK in 9999-ABEND blocks are the standard COBOL idiom and were not counted. The WHEN OTHER '9000' fallback (COPAUA0C.cbl:715-716) is unreachable in practice for the same reason as F01 and is dismissed as D7 with a pointer here.

**D6 (loop-tail / last-record loss).** Traced every loop: CBPAUP0C's GN/GNP drain loops test-before and process the final summary inside its iteration - no loss; COPAUS0C's page loop re-reads the peeked 6th record via REPOSITION-AUTHORIZATIONS on PF8 - no loss; COPAUS1C's PF8 sibling walk handles EOF with an explicit 'Already at the last Authorization' message; PAUDBLOD's two file loops terminate on '10' correctly. One tail defect found: F09 (GNP 'GB' at the last parent treated as a fatal error in PAUDBUNL and DBUNLDGS, where the sibling CBPAUP0C handles GB as a normal end - the loop-tail risk is the spurious abend and the skipped 4000-FILE-CLOSE, not record loss).

**D8 (dead or contradictory logic).** The largest class in this unit - 11 findings (F12-F22): the duplicated summary-delete condition (F12), per-message stale flags in the MQ decision loop (F13), cash-limit fields maintained but never enforced (F14), expiry decrements computed then discarded and credit balance never released (F15), the never-true checkpoint frequency comparison (F16), the PF7 page-history corruption (F17), plus low-weight dead-state items (checkpoint ID never incremented, uninitialised PSB flag, never-written summary status fields, dead declarations in COPAUS2C, a debug DISPLAY left in the fraud path). Also noted but not filed as separate findings: PAUDBUNL/DBUNLDGS/PAUDBLOD carry dead counters and flags from the CBPAUP0C template (details counted into WS-NO-SUMRY-READ at PAUDBUNL.CBL:268, WS-NO-DTL-READ never referenced, WS-REC-COUNT unused at COPAUS0C.cbl:51) - none of them is reported anywhere, so they have no functional effect.

**S2 (authorization gaps).** Hunted all user-reachable paths: the three online programs (COPAUS0C/CPVS, COPAUS1C/CPVD, COPAUS2C via LINK) contain no role, ownership or sign-on check - no EIBUSER or user-identity reference exists anywhere in the unit (grep across all sources; the only USERID hit is the DB2-attachment AUTHTYPE in csd/CRDDEMO2.csd:71, a CICS resource definition, not an application check). Filed F24 (PII/account-data display) and F25 (unauthenticated fraud-state mutation). The four DBDs declare PASSWD=NO (no DB-level password protection - see S1 dismissals), which compounds the exposure by leaving resource-level protection to external dataset security; the batch programs (CBPAUP0C deletes expired auths, PAUDB* unload/reload the database) likewise perform state-changing work with no in-program authorization, which for batch jobs is conventional job-level security rather than an application gap, and is noted here rather than filed.
