# Anomalies

## Method

1355 scanner candidates pre-seeded by `anomaly-scan.sh` in `retrospec/ledger/anomaly-candidates.json` were judged per judge-packet per unit by 18 workers (slices in `retrospec/anomalies-parts/`); the four manual classes (D1, D6, D8, S2) were hunted by reading; the two graph classes (D2, D9) additionally ran their recorded substrate-lens queries (both returned 0 direct matches — the lens indexes node names, not dataflow; fragment queries `counter`/`OPEN` surfaced 7 counter-field nodes and 90 open-paragraph nodes, all judged: the 7 counter fields dismissed as single-threaded program-local working storage, the OPEN nodes covered by the 55 D9 scanner candidates already judged per unit). Ensemble = 1 (off). This file merges the 18 slices into one catalog: same-anchor duplicates across packets are folded (14 findings folded into their first reporter, noted as `also reported by`), two conflicting severity calls were adjudicated by direct source read (phone-blank conjunct: latent, producers normalize SPACES to LOW-VALUES; century window: medium per its owning packet), and findings cite one another by original per-packet F-ids — each entry's `source:` line preserves that mapping.

## Severity summary

| class | critical | high | medium | low | total |
|---|---|---|---|---|---|
| D1 — Unreachable / dead paths | 0 | 2 | 2 | 23 | 27 |
| D2 — Non-atomic counters & IDs | 0 | 0 | 2 | 0 | 2 |
| D3 — Stub bodies | 0 | 0 | 1 | 0 | 1 |
| D4 — Hardcoded limits | 0 | 1 | 12 | 13 | 26 |
| D5 — Date & century handling | 0 | 1 | 6 | 9 | 16 |
| D6 — Loop-tail / last-record loss | 0 | 5 | 7 | 1 | 13 |
| D7 — Silent fallbacks | 0 | 3 | 19 | 3 | 25 |
| D8 — Dead or contradictory logic | 1 | 6 | 13 | 56 | 76 |
| D9 — Resource leaks / unclosed handles | 0 | 0 | 3 | 1 | 4 |
| S1 — Hardcoded secrets | 1 | 1 | 1 | 0 | 3 |
| S2 — Missing authorization check | 1 | 10 | 6 | 0 | 17 |
| S3 — Injection (SQL / command / dynamic) | 0 | 1 | 3 | 1 | 5 |
| **All classes** | **3** | **30** | **76** | **109** | **218** |

## Coverage - all 12 classes

| class | title | mode | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|---|---|
| D1 | Unreachable / dead paths | manual | 0 | – | – | 27 | 27 findings: A-001–A-027 |
| D2 | Non-atomic counters & IDs | scanned+graph | 2 | 0 | 2 | 2 | 2 findings: A-028–A-029 |
| D3 | Stub bodies | scanned | 0 | – | – | 1 | 1 finding: A-030 |
| D4 | Hardcoded limits | scanned | 361 | 23 | 338 | 9 | 26 findings: A-031–A-056 |
| D5 | Date & century handling | scanned | 751 | 80 | 671 | 2 | 16 findings: A-057–A-072 |
| D6 | Loop-tail / last-record loss | manual | 0 | – | – | 13 | 13 findings: A-073–A-085 |
| D7 | Silent fallbacks | scanned | 177 | 19 | 158 | 14 | 25 findings: A-086–A-109, A-217 |
| D8 | Dead or contradictory logic | manual | 0 | – | – | 76 | 76 findings: A-110–A-184, A-218 |
| D9 | Resource leaks / unclosed handles | scanned+graph | 55 | 8 | 47 | 2 | 4 findings: A-185–A-188 |
| S1 | Hardcoded secrets | scanned | 8 | 2 | 6 | 1 | 3 findings: A-189–A-191 |
| S2 | Missing authorization check | manual | 0 | – | – | 17 | 17 findings: A-192–A-208 |
| S3 | Injection (SQL / command / dynamic) | scanned | 1 | 0 | 1 | 5 | 5 findings: A-209–A-213 |
| total | | | **1355** | **132** | **1223** | **169** | **218 findings (A-001–A-218)** |

Candidates sum to 1355 exactly (D1/D3/D6/D8/S2 carry no scanner candidates by construction; `confirmed` = candidates folded into findings, `dismissed` = candidates rejected). Three slice coverage-table cells were internally inconsistent; the totals follow each slice's own verdict text: transaction-posting D4/D5 (`1 confirmed` each) were excavation-marker findings, not scanner candidates — all 20 candidates dismissed; customer-data-management D7's two findings are scanner-missed, its single candidate dismissed. `manual findings` = findings in the class with no scanner candidate behind them. Graph classes: D2's recorded query returned 0 matches (fragment hits judged and dismissed, see Method); D9's recorded query returned 0 matches (OPEN-fragment nodes are the same locations as the 55 judged candidates). The S3 scanner candidate (in `_unassigned`) was dismissed; all five S3 findings are scanner-missed. Three interest-calculation findings fall outside the catalog classes and are kept in the final subsection of Findings (A-214–A-216). Critic round 1 added A-217 (D7, transaction-posting): the account-REWRITE reason-109 handler whose indicator no code reads — a marker the slice verified as real but disclaimed to a D7 judge packet that never existed (the unit carries no D7 candidates); the D7 counts above include it. Critic round 2 added A-218 (D8, authorization-processing): the next-page flag that gates PF8 paging is never cleared after a partial last page, so the bottom-of-page guard is unreachable exactly there; the D8 counts above include it.

## Findings

By class (D1…D9, S1–S3), critical > high > medium > low within each class; anchors are app-relative `path:line` / `path:start-end` as in the slices.

### D1 — Unreachable / dead paths

27 finding(s): 0 critical, 2 high, 2 medium, 23 low; manual class: hunted by reading, no scanner candidates exist.

#### A-001 - D1 - severity: high - ●

- source: authorization-processing.j1 (F01)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:707-714`
- what: the decline-reason branches WHEN CARD-NOT-ACTIVE ('4200'), ACCOUNT-CLOSED ('4300'), CARD-FRAUD ('5100'), MERCHANT-FRAUD ('5200') can never fire: no code in the unit ever sets those 88 values on WS-DECLINE-REASON-FLG (grep across the unit shows only INSUFFICIENT-FUND is ever SET, at COPAUA0C.cbl:670 and :678).
- why: the authorization decision (6000-MAKE-DECISION, COPAUA0C.cbl:660-683) compares only credit limit vs balance and never examines card/account status or fraud flags - 5600-READ-PROFILE-DATA, the paragraph that would source them, is a `CONTINUE` stub (COPAUA0C.cbl:647-654). Authorizations are approved for inactive/closed/fraud-flagged cards as long as they are under the limit.

#### A-002 - D1 - severity: high - ●

- source: authorization-processing.j1 (F02)
- anchor: `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:305-314`
- what: the GU-failure abend check (lines 310-313, `IF PAUT-PCB-STATUS NOT EQUAL TO SPACES AND 'II'`) is nested inside `IF PAUT-PCB-STATUS = SPACES` (line 305) - the period at line 314 closes both IFs, so the error branch is unreachable exactly when the parent GU fails.
- why: when the qualified GU for a child's parent root fails (e.g. root missing from the load file), the child record is silently dropped: no ISRT, no abend, no counter - only the decorative DISPLAYs at lines 300/304 print. The load loses records without any signal.

#### A-003 - D1 - severity: medium - ●

- source: account-management.j1 (F05)
- anchor: `app/cbl/COACTUPC.cbl:3627` and `app/cbl/COACTUPC.cbl:3636` (only SETs are the commented-out lines `app/cbl/COACTUPC.cbl:3719`, `app/cbl/COACTUPC.cbl:3769`; fall-through target `app/cbl/COACTUPC.cbl:3801-3847`)
- what: the guards `IF DID-NOT-FIND-ACCT-IN-ACCTDAT` / `IF DID-NOT-FIND-CUST-IN-CUSTDAT` in `9000-READ-ACCT` can never be true — the 88s are message-value conditions on `WS-RETURN-MSG`, their `SET ... TO TRUE` statements are commented out, and the `STRING`-built NOTFND messages (`app/cbl/COACTUPC.cbl:3723-3733`, `3773-3783`) never equal the 88 `VALUE` literals (grep-verified: no other writer).
- why: dead guards with a live fall-through: when the xref hit is missing from ACCTDAT, control continues into `9400`/`9500-STORE-FETCHED-DATA`, which moves the never-refreshed `ACCOUNT-RECORD` into `ACUP-OLD-*` — the edit screen is served from stale/uninitialized account data for an account that does not exist.
- also reported by: account-management.j2 (F06, merged view of both programs' guards).

#### A-004 - D1 - severity: medium - ◐

- source: _unassigned.j1 (F02)
- anchor: `app/cpy/CSUTLDPY.cpy:274-278` (setter `app/cpy/CSUTLDPY.cpy:327`, entry `app/cpy/CSUTLDPY.cpy:19`)
- what: under the copybook's documented contract (`app/cpy/CSUTLDPY.cpy:7-9`: PERFORM EDIT-DATE-CCYYMMDD THRU EDIT-DATE-CCYYMMDD-EXIT) the LE-services backstop EDIT-DATE-LE (`:284-316`) and the `SET WS-EDIT-DATE-IS-VALID TO TRUE` at `:327` are unreachable.
- why: entry sets `WS-EDIT-DATE-IS-INVALID` (`:19`); the only writer of `WS-EDIT-DATE-IS-VALID` inside the copybook is `:327`, which lies after EDIT-DATE-LE; the gate `IF WS-EDIT-DATE-IS-VALID` at `:274` can therefore never pass, so the CEEDAYS verification never runs and the valid flag is never set. ◐ not ●: the flag field's 88 layout lives in `CSUTLDTR`, absent from this workspace, and a caller could orchestrate the paragraphs component-wise.

#### A-005 - D1 - severity: low - ●

- source: authentication-and-session.j1 (F01)
- anchor: `app/cbl/COSGN00C.cbl:64-67` (also `app/cbl/COSGN00C.cbl:80`, `app/cbl/COSGN00C.cbl:59`)
- what: the linkage declaration `01 DFHCOMMAREA / 05 LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` is never referenced — the program tests only the EIB field `EIBCALEN`; `*COPY DFHATTR.` is commented out.
- why: dead declaration / dead code with no runtime effect; the linkage section is the canonical CICS commarea template, so a rewrite must keep the boilerplate (or consciously drop it), and no statement ever reads incoming commarea contents.

#### A-006 - D1 - severity: low - ●

- source: user-administration.j1 (F12)
- anchor: `app/bms/COADM01.bms:130-139` (primary: OPTN011 and OPTN012)
- anchor: `app/cbl/COADM01C.cbl:254-263` (EVALUATE has no branch above WHEN 10)
- anchor: `app/cbl/COADM01C.cbl:231-232` (loop bounded by CDEMO-ADMIN-OPT-COUNT)
- what: the admin-menu map defines 12 option slots, but BUILD-MENU-OPTIONS' EVALUATE has no producer above WHEN 10 and the loop is bounded by COUNT (6), so OPTN011/OPTN012 can never display anything.
- why: dead map fields — two screen rows reserved with no code path that can write them; documents the count/slots/OCCURS disagreement (F01) for parity.

#### A-007 - D1 - severity: low - ◐

- source: menu-navigation.j1 (F06)
- anchor: `app/cbl/COMEN01C.cbl:127`
- anchor: `app/bms/COMEN01.bms:145-149`
- what: the `WS-OPTION IS NOT NUMERIC` predicate appears unproducible: `OPTIONI` comes only from the RECEIVE of a field declared `ATTRB=(FSET,IC,NORM,NUM,UNPROT)` with `JUSTIFY=(RIGHT,ZERO)`, which blocks non-numeric keying at the terminal and zero-fills the input.
- why: the writer of `OPTIONI` (CICS BMS) cannot produce a non-numeric value, so the check is defensive dead code; ◐ because this rests on BMS NUM/JUSTIFY semantics, not on anything verifiable in the workspace sources alone.

#### A-008 - D1 - severity: low - ●

- source: menu-navigation.j1 (F07)
- anchor: `app/cbl/COMEN01C.cbl:299-300`
- anchor: `app/cbl/COMEN01C.cbl:264-265` (loop bound)
- what: the `WHEN OTHER` branch of the `WS-IDX` EVALUATE in BUILD-MENU-OPTIONS is unreachable: the PERFORM VARYING loop runs `WS-IDX` from 1 to `CDEMO-MENU-OPT-COUNT` (VALUE 11, `app/cpy/COMEN02Y.cpy:21`) and the EVALUATE has explicit branches for 1 through 12.
- why: dead branch under the compiled constants — no producer of a `WS-IDX` value above 12; it documents the count/slots mismatch (F01, F04) rather than a runtime fault.

#### A-009 - D1 - severity: low - ●

- source: menu-navigation.j1 (F08)
- anchor: `app/cbl/COMEN01C.cbl:169`
- what: the `WHEN CDEMO-MENU-OPT-PGMNAME(WS-OPTION)(1:5) = 'DUMMY'` branch has no producer of the matched value: none of the 11 entries in `app/cpy/COMEN02Y.cpy:25-90` names a `DUMMY*` program (they are COACTVWC, COACTUPC, COCRDLIC, COCRDSLC, COCRDUPC, COTRN00C, COTRN01C, COTRN02C, CORPT00C, COBIL00C, COPAUS0C).
- why: case branch with no producer under the compiled table data — dead code that would only fire if the menu table were edited.

#### A-010 - D1 - severity: low - ●

- source: card-management.j1 (F02)
- anchor: `app/cbl/COCRDLIC.cbl:585-601`, `app/cbl/COCRDSLC.cbl:384-391`
- what: the code after the main EVALUATE TRUE is unreachable: in both programs every WHEN branch ends in `GO TO COMMON-RETURN` or an `EXEC CICS XCTL` (which never returns), so the trailing INPUT-ERROR re-display blocks in 0000-MAIN never execute.
- why: dead error-handling path; INPUT-ERROR is fully dealt with inside the branches, so these blocks are dead code with no behavioral effect.

#### A-011 - D1 - severity: low - ●

- source: card-management.j1 (F03)
- anchor: `app/cbl/COCRDLIC.cbl:444-445`
- what: `WHEN CCARD-AID-PFK07 AND CA-FIRST-PAGE` appears twice with identical condition (lines 439-440 and 444-445) in the same EVALUATE; the first matching WHEN wins, so the second clause can never be selected as a distinct branch.
- why: dead duplicate WHEN clause - an editing leftover (the comment at 441-443 marks the intended "PF7 on first page" case, whose behavior actually lives in 1400-SETUP-MESSAGE at 901-904); behavior unaffected.

#### A-012 - D1 - severity: low - ●

- source: card-management.j1 (F04)
- anchor: `app/cbl/COCRDLIC.cbl:1422-1454`, `app/cbl/COCRDSLC.cbl:779-812`, `app/cbl/COCRDSLC.cbl:820-833`
- what: three paragraphs are never PERFORMed or GO TO'd by any code: SEND-PLAIN-TEXT and SEND-LONG-TEXT in COCRDLIC (1422-1435, 1441-1454), and in COCRDSLC the alternate-index read path 9150-GETCARD-BYACCT (779-812) plus SEND-LONG-TEXT (820-833).
- why: unreachable dead code; the 9150 path is the only code that would exercise the account-keyed CARDAIX read in the detail program, and it is orphaned (its DID-NOT-FIND-ACCT-IN-CARDXREF message at 151 is never set).
- also reported by: card-management.j2 (F11 — 9150-GETCARD-BYACCT dead routine; F12 — SEND-PLAIN-TEXT/SEND-LONG-TEXT dead paragraphs in COCRDLIC).

#### A-013 - D1 - severity: low - ●

- source: account-management.j1 (F06)
- anchor: `app/cbl/COACTVWC.cbl:704` and `app/cbl/COACTVWC.cbl:713` (only SETs commented out at `app/cbl/COACTVWC.cbl:792`, `app/cbl/COACTVWC.cbl:842`)
- what: the same never-true `DID-NOT-FIND-*` guards exist in the view program's `9000-READ-ACCT`.
- why: same dead-condition pattern as F05, but display-level consequences only: after an account-master miss the customer read still executes, so customer data can be rendered while the account fields stay empty; `INPUT-ERROR` (set by `9300`) already keeps the task on the error path.
- also reported by: account-management.j2 (F06).

#### A-014 - D1 - severity: low - ●

- source: account-management.j1 (F07)
- anchor: `app/cbl/COACTUPC.cbl:2625-2632` (preempting branch `app/cbl/COACTUPC.cbl:979`)
- what: `WHEN ACUP-CHANGES-OKAYED-AND-DONE` inside `2000-DECIDE-ACTION` is unreachable — `2000-DECIDE-ACTION` only runs via the main EVALUATE's `WHEN OTHER` (`app/cbl/COACTUPC.cbl:996`), and the earlier `WHEN ACUP-CHANGES-OKAYED-AND-DONE` (`:979`) intercepts state 'C' first.
- why: dead branch: its key-reset body (MOVE ZEROES/LOW-VALUES to `CDEMO-ACCT-ID`, `CDEMO-CARD-NUM`, `CDEMO-ACCT-STATUS`) never executes there; that behavior is instead covered by the main-EVALUATE branch at `:981-983`.
- also reported by: account-management.j2 (F07, identical).

#### A-015 - D1 - severity: low - ●

- source: account-management.j1 (F08)
- anchor: `app/cbl/COACTVWC.cbl:385-392`
- what: the post-`END-EVALUATE` error handler (`IF INPUT-ERROR / MOVE WS-RETURN-MSG TO CCARD-ERROR-MSG / PERFORM 1000-SEND-MAP / GO TO COMMON-RETURN`) is unreachable: every branch of the preceding `EVALUATE` (`:323-383`) either XCTLs, `GO TO COMMON-RETURN`, or ends the task inside `SEND-PLAIN-TEXT`'s `EXEC CICS RETURN` (`:885-886`).
- why: dead code — the comment "If we had an error setup error message that slipped through" (`:385-386`) describes a case that cannot occur; the block can be dropped or kept as unreachable parity text.
- also reported by: account-management.j2 (F08, identical).

#### A-016 - D1 - severity: low - ●

- source: interest-calculation.j1 (F02)
- anchor: `app/cbl/CBACT04C.cbl:219-221` (tautology at `app/cbl/CBACT04C.cbl:188-189`)
- what: the `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch meant to flush at EOF is unreachable dead code.
- why: `PERFORM UNTIL END-OF-FILE = 'Y'` pre-tests, so the body is only entered while `END-OF-FILE = 'N'`; the nested `IF END-OF-FILE = 'N'` at `:189` is therefore always true and its `ELSE` never executes (all flag writers traced). This dead branch is the mechanism behind F01.

#### A-017 - D1 - severity: low - ●

- source: transaction-posting.j1 (F03)
- anchor: `app/cbl/CBTRN01C.cbl:158-162`
- what: `CUSTOMER-FILE`, `CARD-FILE` and `TRANSACT-FILE` are opened and closed but never read.
- why: the program's only READs target `DALYTRAN-FILE` (`app/cbl/CBTRN01C.cbl:203`), `XREF-FILE` (:229) and `ACCOUNT-FILE` (:243); the three connectors (open paragraphs at :271-287, :307-323, :343-359) are pure dead weight — and the program itself has no invoker (F05).

#### A-018 - D1 - severity: low - ●

- source: transaction-posting.j1 (F04)
- anchor: `app/cbl/CBTRN01C.cbl:165` (family, 2 members: also `app/cbl/CBTRN02C.cbl:203`)
- what: the inner `IF END-OF-...-FILE = 'N'` inside `PERFORM UNTIL ... = 'Y'` is always true when reached.
- why: `PERFORM UNTIL` is test-before, so the flag is 'N' whenever the body executes — the condition is dead in both programs. Harmless by itself; in `CBTRN01C` the missing equivalent guard at :167 is what turns F06 into a real defect.

#### A-019 - D1 - severity: low - ◐

- source: transaction-posting.j1 (F05)
- anchor: `app/cbl/CBTRN01C.cbl:23`
- what: `CBTRN01C` has no invoker anywhere in the corpus.
- why: rg over `app/` finds the name only in its own source (header :2, `PROGRAM-ID` :23, DISPLAYs :156/:195); the daily posting job runs `CBTRN02C` instead (`app/jcl/POSTTRAN.jcl:23`) — the whole program is a dead path or a manually-run diagnostic (Q1 in questions.md).

#### A-020 - D1 - severity: low - ●

- source: transaction-inquiry.j1 (F11)
- anchor: `app/cbl/COTRN00C.cbl:443-444` (family, 2 members: also `app/cbl/COTRN00C.cbl:503-504`)
- what: `WHEN OTHER CONTINUE` in POPULATE-TRAN-DATA and INITIALIZE-TRAN-DATA is unreachable.
- why: WS-IDX is bounded to 1..10 by both callers (forward fill `UNTIL WS-IDX >= 11`, backward `UNTIL WS-IDX <= 0`), so no producer of a value outside 1..10 exists; dead defensive no-ops. All other WHEN branches in the unit were checked and are reachable.

#### A-021 - D1 - severity: low - ●

- source: transaction-type-reference.j1 (F05)
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:279-301` (plus `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:117-120`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:175-177`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:226-228`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:312`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:380`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:49`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:54`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:56-57`)
- what: nine working-storage declarations in COTRTLIC have no procedure-division reference: the 7-key delete IN-list builder `WS-TYPE-CD-DELETE-FILTER`, `WS-ROW-RECORDS-CHANGED` (+88s), `WS-EDIT-SELECT-COUNTER`, `TRAN-TYPE-CD-X`/`-N`, `WS-IN-TYPE-CD-N`, `WS-CA-TYPE-CD-N`, and constants `LIT-ADMINMAPSET`, `LIT-DSNTIAC`, `LIT-TRANTYPE-TABLE`.
- why: dead data - the delete flow (`9300-DELETE-RECORD`, `COTRTLIC.cbl:1896-1940`) deletes by a single key and never uses the IN-list block; the numeric REDEFINES of X(02) fields are never converted.

#### A-022 - D1 - severity: low - ●

- source: transaction-type-reference.j1 (F06)
- anchor: `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:46` (plus `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:84-87`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:108-118`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:130-136`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:195-196`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:213-216`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:219-224`)
- what: `WS-UCTRANS`, `WS-RETURN-FLAG` (with 88s incl. `INPUT-PENDING`), `WS-EDIT-DATE-X` (+ both REDEFINES, `WS-EDIT-CURRENCY-9-2(-F)`), `TTUP-UPDATE-RECORD`, 88 `CODING-TO-BE-DONE`, `LIT-ADMINMAPSET`/`LIT-ADMINMAP` and `LIT-LISTTTRANID`/`LIT-LISTTMAPSET`/`LIT-LISTTMAP` are declaration-only in COTRTUPC.
- why: dead data carried over from a template program (the sibling credit-card update screen uses these); no procedure-division reference, grep-verified.

#### A-023 - D1 - severity: low - ●

- source: transaction-type-reference.j1 (F07)
- anchor: `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1585` (88 declared at `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:183`)
- what: `WHEN DATA-WAS-CHANGED-BEFORE-UPDATE` in `9600-WRITE-PROCESSING`'s second EVALUATE can never match - nothing in the program ever SETs the 88 (grep: only declaration 183 and use 1585).
- why: unreachable branch; the optimistic-concurrency refresh it implies (set `TTUP-SHOW-DETAILS`) can never run, and the `WHEN OTHER` at `COTRTUPC.cbl:1587` silently absorbs the case as success.

#### A-024 - D1 - severity: low - ●

- source: transaction-type-reference.j1 (F08)
- anchor: `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1016-1018`
- what: `WHEN TTUP-CONFIRM-DELETE AND CCARD-AID-PFK12` in `2000-DECIDE-ACTION` is unreachable - the earlier `WHEN CCARD-AID-PFK12` at `COTRTUPC.cbl:988` is state-unguarded and matches every PF12 first.
- why: dead branch whose body (`SET TTUP-CONFIRM-DELETE TO TRUE`) is also a no-op since the guard already requires the state; the live PF12 arm at `COTRTUPC.cbl:1000-1002` instead cancels the delete.

#### A-025 - D1 - severity: low - ●

- source: transaction-type-reference.j1 (F09)
- anchor: `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:40-46`
- what: the FD record `WS-INPUT-VARS` (`INPUT-TYPE`, `INPUT-TR-NUMBER`, `INPUT-TR-DESC`) is never referenced - the `READ ... INTO WS-INPUT-REC` at `COBTUPDT.cbl:101` bypasses the buffer and all logic uses `INPUT-REC-*`.
- why: dead FD layout; a record description that silently drifts from the record actually processed if the input file layout changes.

#### A-026 - D1 - severity: low - ●

- source: statements.j1 (F09)
- anchor: `app/cbl/CBSTM03A.CBL:313-314`
- what: the `EVALUATE WS-FL-DD ... WHEN OTHER GO TO 9999-GOBACK` branch is unreachable.
- why: every writer of `WS-FL-DD` produces a handled value — 'TRNXFILE' (`:67` initial VALUE), 'READTRNX' (`:760`), 'CUSTFILE' (`:779`), 'ACCTFILE' (`:797`), 'XREFFILE' (`:851`) — so the silent-exit-on-unknown branch is dead code.

#### A-027 - D1 - severity: low - ●

- source: reporting.j1 (F08)
- anchor: `app/cbl/CORPT00C.cbl:305-379` (normalizing writers `app/cbl/CORPT00C.cbl:305-327`)
- what: the `IS NOT NUMERIC` disjuncts of the six date validations (`app/cbl/CORPT00C.cbl:329`, `338`, `347`, `355`, `364`, `373`) are unreachable: the map fields were just overwritten with digit images by the `FUNCTION NUMVAL-C` normalization and `MOVE WS-NUM-99/WS-NUM-9999` back at 307, 311, 315, 319, 323, 327.
- why: dead defensive branches (every writer verified — those moves are the only writers between receive and check); the month/day bound comparisons (`> '12'`, `> '31'`) in the same IFs remain live.

### D2 — Non-atomic counters & IDs

2 finding(s): 0 critical, 0 high, 2 medium, 0 low; scanner candidates: 2 (0 confirmed, 2 dismissed).

#### A-028 - D2 - severity: medium - ◐

- source: interest-calculation.j1 (F04)
- anchor: `app/cbl/CBACT04C.cbl:476-480` (parm `app/jcl/INTCALC.jcl:22`)
- what: transaction-id uniqueness is run-local only: the counter restarts at 0 every run and the only distinguishing part is the operator-supplied `PARM-DATE` string.
- why: re-running the job with the same `PARM='2022071800'` (or any repeated date parameter) produces a `SYSTRAN(+1)` generation whose ids collide with the previous generation's; nothing in the code checks for existing ids (consequence ◐, code shape ●).

#### A-029 - D2 - severity: medium - ◐

- source: interest-calculation.j1 (F05)
- anchor: `app/cbl/CBACT04C.cbl:202-203` (rewrite `app/cbl/CBACT04C.cbl:350-356`; alloc `app/jcl/INTCALC.jcl:33-34`)
- what: the account record is READ at the start of its group and REWRITE'd only when the NEXT account appears (one-group-long read-to-write window), while `ACCTFILE` is allocated `DISP=SHR`.
- why: a concurrently open region updating the same account record between the batch `READ` and `REWRITE` has its changes silently overwritten by the batch's stale copy plus interest (lost update; needs a concurrent writer, hence ◐).

### D3 — Stub bodies

1 finding(s): 0 critical, 0 high, 1 medium, 0 low; manual class: hunted by reading, no scanner candidates exist.

#### A-030 - D3 - severity: medium - ●

- source: interest-calculation.j1 (F06)
- anchor: `app/cbl/CBACT04C.cbl:518-520` (call site `app/cbl/CBACT04C.cbl:216`)
- what: `1400-COMPUTE-FEES` is performed on every rate-bearing row but its body is only the comment `* To be implemented` and `EXIT`.
- why: a procedure whose name and its JCL contract (`compute interest and fees`, `app/jcl/INTCALC.jcl:20`) promise fee computation silently does nothing - fees are never charged in the AS-IS system.

### D4 — Hardcoded limits

26 finding(s): 0 critical, 1 high, 12 medium, 13 low; scanner candidates: 361 (23 confirmed, 338 dismissed).

#### A-031 - D4 - severity: high - ●

- source: statements.j1 (F01)
- anchor: `app/cbl/CBSTM03A.CBL:226-233` (bounds), `app/cbl/CBSTM03A.CBL:818-829` (unguarded increments)
- what: the in-memory statement table is fixed at `WS-CARD-TBL OCCURS 51 TIMES` × `WS-TRAN-TBL OCCURS 10 TIMES`, but `TR-CNT` (line 820) and `CR-CNT` (line 823) are incremented with no bound check before the subscripted MOVEs at 827-829.
- why: more than 51 distinct card numbers, or more than 10 transactions on one card, drives the subscript past the OCCURS — silent overwrite of adjacent table storage (NOSSRANGE, e.g. the 11th transaction of card N corrupts card N+1's slot and thus other customers' statement rows) or a subscript abend (SSRANGE); either way the batch output is wrong or lost.

#### A-032 - D4 - severity: medium - ●

- source: menu-navigation.j1 (F01)
- anchor: `app/cbl/COMEN01C.cbl:127-137`
- anchor: `app/cpy/COMEN02Y.cpy:94` (family: OCCURS 12)
- anchor: `app/cpy/COMEN02Y.cpy:21` (family: COUNT 11)
- anchor: `app/cbl/COMEN01C.cbl:46` (family: `WS-OPTION PIC 9(02)`, capacity 99)
- what: PROCESS-ENTER-KEY validates `WS-OPTION` against `CDEMO-MENU-OPT-COUNT` (11) at :127-134, but the error path only sets `WS-ERR-FLG` and falls through; line :137 then uses `WS-OPTION` as a subscript into `CDEMO-MENU-OPT-USRTYPE` (OCCURS 12), so options 0 and 13-99 read outside the table (below bounds for 0, up to ~4.5 KB past it for 99).
- why: the flag stops the later dispatch (:145) but not the :137 subscript itself; the out-of-bounds byte compared to `'A'` is undefined working-storage data, which can replace the correct "Please enter a valid option number..." message with "No access - Admin Only option..." (:136-142), and extreme subscripts can read past the program's working storage. The map field is NUM (`app/bms/COMEN01.bms:145-149`), so input is digits-only: no garbage subscript, but 0 and 13-99 remain producible.

#### A-033 - D4 - severity: medium - ●

- source: card-management.j2 (F05)
- anchor: `app/cbl/COCRDLIC.cbl:237` (WS-CA-SCREEN-NUM PIC 9(1)), `app/cbl/COCRDLIC.cbl:492` (ADD +1), `app/cbl/COCRDLIC.cbl:508` (SUBTRACT 1)
- what: the page counter is one digit; the 10th page-down wraps `ADD +1 TO WS-CA-SCREEN-NUM` from 9 to 0 (no ON SIZE ERROR), and `88 CA-FIRST-PAGE VALUE 1` stops matching.
- why: with more than 63 cards (10+ pages) the screen shows page number 0 and PF7 no longer routes to the already-on-first-page branch — it pages backwards off page "0" from the stored first-card key, compounding into the F10 ENDFILE path; `SUBTRACT 1` likewise wraps 0→9.

#### A-034 - D4 - severity: medium - ●

- source: account-management.j2 (F02)
- anchor: `app/cbl/COACTUPC.cbl:856` (guard `app/cbl/COACTUPC.cbl:880`, fixed-length reads `app/cbl/COACTUPC.cbl:888-892`); family member `app/cbl/COACTVWC.cbl:259` (guard `app/cbl/COACTVWC.cbl:282`, reads `app/cbl/COACTVWC.cbl:288-292`)
- what: `DFHCOMMAREA ... OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` declares only the CICS maximum; the entry guard tests solely `IF EIBCALEN IS EQUAL TO 0`, then both programs `MOVE DFHCOMMAREA (1:LENGTH OF CARDDEMO-COMMAREA)` and `(LENGTH OF CARDDEMO-COMMAREA + 1: LENGTH OF WS-THIS-PROGCOMMAREA)` regardless of the actual length received.
- why: any commarea shorter than `LENGTH OF CARDDEMO-COMMAREA + LENGTH OF WS-THIS-PROGCOMMAREA` (but non-zero) makes the reference-modified reads run past the received area — garbage program state or a storage violation; the required minimum length is never enforced. Correctness risk under edge conditions (a truncated commarea).

#### A-035 - D4 - severity: medium - ●

- note: (scanner-missed)
- source: account-management.j2 (F03)
- anchor: `app/cbl/CBACT01C.cbl:236-238` (also `app/cbl/CBACT01C.cbl:256`, `app/cbl/CBACT01C.cbl:258`, `app/cbl/CBACT01C.cbl:259-260`)
- what: hardcoded demo amounts are written into the output files instead of source data: `MOVE 2525.00 TO OUT-ACCT-CURR-CYC-DEBIT` whenever the source debit is zero, and `ARR-ACCT-CURR-CYC-DEBIT(1..3)` / `ARR-ACCT-CURR-BAL(3)` receive the constants 1005.00, 1525.00, -1025.00, -2500.00.
- why: OUTFILE and ARRYFILE record fabricated financial values — for zero-debit accounts the debit becomes 2525.00, and the array record's debit/balance entries are constants unrelated to the account read; a parity rewrite must reproduce these constants verbatim or knowingly change the outputs.

#### A-036 - D4 - severity: medium - ●

- note: (scanner-missed)
- source: account-management.j2 (F04)
- anchor: `app/cbl/COACTUPC.cbl:1605-1611` (edit body `app/cbl/COACTUPC.cbl:2109-2178`)
- what: the zip edit sets `MOVE 5 TO WS-EDIT-ALPHANUM-LENGTH` and validates only `ACUP-NEW-CUST-ADDR-ZIP(1:5)` (numeric, non-zero), while the field is `PIC X(10)` (line 809) and the whole 10 characters are stored unvalidated via `MOVE ACUP-NEW-CUST-ADDR-ZIP TO CUST-UPDATE-ADDR-ZIP` (line 4025).
- why: characters 6-10 of the zip bypass all validation (e.g. `12345-6789` or `12345AB!@#` pass with only the first 5 checked) — the hardcoded 5 is inconsistent with the 10-character field; data-quality/correctness risk under edge input, and the state-zip cross check (line 2537-2538) likewise sees only the first 2 positions.

#### A-037 - D4 - severity: medium - ●

- source: interest-calculation.j1 (F03)
- anchor: `app/cbl/CBACT04C.cbl:173` (use `app/cbl/CBACT04C.cbl:474-480`)
- what: `WS-TRANID-SUFFIX PIC 9(06)` is incremented by an unguarded `ADD 1` (`:474`, no `ON SIZE ERROR`); past 999,999 rate-bearing rows in one run it wraps silently, and `TRAN-ID` = `PARM-DATE` X(10) ++ suffix fills `TRAN-ID PIC X(16)` exactly (`app/cpy/CVTRA05Y.cpy:5`).
- why: on wrap the high-order digit is lost and transaction ids start repeating within the same run; downstream consumers keying on `TRAN-ID` see duplicates. Limit documented: 999,999 interest transactions per run.

#### A-038 - D4 - severity: medium - ●

- source: transaction-inquiry.j1 (F15)
- anchor: `app/cbl/COTRN00C.cbl:56` (family: also `app/cbl/COTRN00C.cbl:383`, `app/cbl/COTRN01C.cbl:49` and `:177`, `app/cbl/COTRN02C.cbl:59` and `:481`)
- what: the display/edit amount fields are `PIC +99999999.99` (8 integer digits) while `TRAN-AMT` is `PIC S9(09)V99` (`app/cpy/CVTRA05Y.cpy:10`) — `MOVE TRAN-AMT TO WS-TRAN-AMT` silently truncates the high-order integer digit.
- why: a transaction amount ≥ 100,000,000 (possible in the record, only creatable by other units' writers — COTRN02C's own input shape check caps entry at 8 integer digits, `app/cbl/COTRN02C.cbl:340-343`) lists/displays with its leading digit chopped, e.g. 123456789.12 shown as +23456789.12 on the list and view screens and on PF5 copy-last.

#### A-039 - D4 - severity: medium - ●

- source: customer-data-management.j1 (F04)
- anchor: `app/cbl/CBIMPORT.cbl:157` (MOVE at `app/cbl/CBIMPORT.cbl:431`)
- what: MOVE EXPORT-SEQUENCE-NUM (PIC 9(9) COMP) TO ERR-SEQUENCE (PIC 9(07)) silently truncates high-order digits once the export sequence number exceeds 9,999,999.
- why: error records for unknown record types then cite a wrong/ambiguous sequence number; the counter WS-SEQUENCE-COUNTER is PIC 9(09) and increments across all five record types of one export run (app/cbl/CBEXPORT.cbl:123,276), so 8-digit sequences are reachable on large migrations.

#### A-040 - D4 - severity: medium - ◐

- source: transaction-type-reference.j1 (F01)
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:403` (increment at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:770`, decrement at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:784`)
- what: `WS-CA-SCREEN-NUM`, the page counter, is declared `PIC 9(1)`; the `ADD +1` on page down and `SUBTRACT 1` on page up carry no `ON SIZE ERROR`.
- why: after page 9 the counter truncates to 0 (`PAGENOO` shows 0 and the re-arm at `COTRTLIC.cbl:1646-1647` then treats it as first page). Codes are 2-digit numeric, so a fully populated table (up to 99 types, ~15 pages) exceeds the 9-page counter; reachable only above 63 rows - hence ◐.

#### A-041 - D4 - severity: medium - ●

- source: authorization-processing.j1 (F03)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:436-441`
- what: `CDEMO-CPVS-PAUKEY-PREV-PG` is PIC X(08) OCCURS 20 (COPAUS0C.cbl:120) but `CDEMO-CPVS-PAGE-NUM` has no bound: line 440 writes `CDEMO-CPVS-PAUKEY-PREV-PG(CDEMO-CPVS-PAGE-NUM)` after incrementing the page counter on every forward page (line 437-438), with no `> 20` test anywhere in the program.
- why: past 20 PF8 pages (100 authorizations on one account), the subscript exceeds the array and the MOVE corrupts adjacent commarea storage (CDEMO-CPVS-PAUKEY-LAST, page number, next-page flag, auth keys). COBOL without SSRANGE gives no diagnostic.

#### A-042 - D4 - severity: medium - ●

- source: statements.j1 (F02)
- anchor: `app/cbl/CBSTM03A.CBL:113` (with `app/cbl/CBSTM03A.CBL:484`, `app/cpy/CVACT01Y.cpy:7`)
- what: statement balance field `ST-CURR-BAL PIC 9(9).99-` receives `ACCT-CURR-BAL PIC S9(10)V99` via `MOVE ACCT-CURR-BAL TO ST-CURR-BAL`.
- why: the decimal-aligned MOVE drops the source's 10th integer digit — any balance ≥ $1,000,000,000 prints with its leading digit truncated (1234567890.12 shows as 234567890.12), a wrong balance on the printed statement.

#### A-043 - D4 - severity: medium - ◐

- source: statements.j1 (F03)
- anchor: `app/cbl/CBSTM03A.CBL:65` (with `app/cbl/CBSTM03A.CBL:429`)
- what: `WS-TOTAL-AMT PIC S9(9)V99` accumulates `ADD TRNX-AMT TO WS-TOTAL-AMT` over up to 51×10 transactions of up to S9(9)V99 each, with no `ON SIZE ERROR`.
- why: the aggregate can exceed the 999,999,999.99 field capacity; a size error on ADD without ON SIZE ERROR leaves an undefined value in the field, so the statement's "Total EXP" line can be silently wrong.

#### A-044 - D4 - severity: low - ●

- source: authentication-and-session.j1 (F02)
- anchor: `app/bms/COSGN00.bms:156-160` (also `app/bms/COSGN00.bms:175-180`, `app/cbl/COSGN00C.cbl:45-46`, `app/cpy/CSUSR01Y.cpy:21`, `app/cpy/COCOM01Y.cpy:25`)
- what: every credential field in the unit is capped at 8 characters — map input fields `USERID`/`PASSWD` `LENGTH=8`, working storage `WS-USER-ID`/`WS-USER-PWD` `PIC X(08)`, stored `SEC-USR-PWD PIC X(08)`, commarea `CDEMO-USER-ID PIC X(08)`.
- why: nothing overflows (BMS bounds typing to the 8-char field, so a longer password cannot even be entered), but the cap bounds the effective credential space at 8 characters — a limit the security assessment and any bug-for-bug rewrite must preserve; scanner missed it because it is a map attribute, not a PIC literal.

#### A-045 - D4 - severity: low - ●

- source: user-administration.j1 (F01)
- anchor: `app/cpy/COADM02Y.cpy:56` (family: `CDEMO-ADMIN-OPT OCCURS 9 TIMES`)
- anchor: `app/cpy/COADM02Y.cpy:22` (family: `CDEMO-ADMIN-OPT-COUNT PIC 9(02) VALUE 6`)
- anchor: `app/cbl/COADM01C.cbl:254-263` (EVALUATE tops out at WHEN 10, `WHEN OTHER` at :262)
- anchor: `app/bms/COADM01.bms:80-139` (map defines 12 slots, OPTN001–OPTN012)
- what: the admin-menu option stack has three disagreeing capacities: the table holds `OCCURS 9` (:56) with `COUNT 6` (:22), the map reserves 12 option rows, and BUILD-MENU-OPTIONS' EVALUATE handles only WS-IDX 1–10 (:254-261).
- why: latent, not live: WS-OPTION is validated (numeric, ≤ COUNT, ≠ ZEROS) at `app/cbl/COADM01C.cbl:131-138` and the ERR-FLG gate at :140 precedes the :141 subscript, and the build loop is bounded by COUNT (:231-232), so nothing overflows at COUNT=6. Raising COUNT to 10 makes :238 read `CDEMO-ADMIN-OPT-NAME(10)` past `OCCURS 9` (out-of-bounds read); raising it to 11–12 leaves map rows dead (F12). Documented limit for parity: table capacity 9, displayable 10, reserved 12.

#### A-046 - D4 - severity: low - ●

- source: account-management.j2 (F01)
- anchor: `app/cbl/CBACT01C.cbl:74` (populating code `app/cbl/CBACT01C.cbl:253-261`, per-record reinit `app/cbl/CBACT01C.cbl:169`)
- what: `ARR-ACCT-BAL OCCURS 5 TIMES` reserves five balance/debit pairs in the ARRY-FILE record, but `1400-POPUL-ARRAY-RECORD` only ever writes indices (1), (2), (3); the `INITIALIZE ARR-ARRAY-REC` per record leaves slots 4-5 permanently zero.
- why: documented limit — the array bound is 5 while the effective bound is 3; two always-zero slots are written to every output record (dead capacity). No writer exceeds index 3, so there is no overflow; a rewrite for parity must reproduce the 5-slot layout and the zero tail.

#### A-047 - D4 - severity: low - ●

- source: transaction-posting.j1 (F01)
- anchor: `app/jcl/DALYREJS.jcl:26`
- what: generation data group `AWS.M2.CARDDEMO.DALYREJS` is defined `LIMIT(5)` with `SCRATCH`.
- why: only 5 reject generations are retained, older ones are scratched, and a `(+1)` allocation beyond the limit fails until an old generation rolls off — `POSTTRAN`'s reject output (`app/jcl/POSTTRAN.jcl:34-38`) then fails loudly at allocation. A documented operational limit, not a loop bound.

#### A-048 - D4 - severity: low - ●

- source: transaction-inquiry.j1 (F03)
- anchor: `app/cbl/COTRN00C.cbl:290-303` (family: also `app/cbl/COTRN00C.cbl:344-357`; the row fields are `app/bms/COTRN00.bms:153-442`)
- what: page size is the magic number 10 — fill loops `UNTIL WS-IDX >= 11` / `UNTIL WS-IDX <= 0`, INITIALIZE `VARYING ... UNTIL WS-IDX > 10`, and POPULATE/INITIALIZE branches 1..10 hard-coded.
- why: 10 transactions per page, ever; no in-loop overflow is possible (all bounds consistent), but the limit is duplicated as literals in five paragraphs and coupled by position to the map's 10 rows — a map change silently breaks the loops.

#### A-049 - D4 - severity: low - ●

- source: authorization-processing.j1 (F04)
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:99`
- what: `P-EXPIRY-DAYS PIC 9(02)` bounds the expiry parameter accepted from SYSIN (ACCEPT PRM-INFO at CBPAUP0C.cbl:189) to two digits; the parm layout is 9(02)+FILLER X(01) (line 100).
- why: a SYSIN expiry value of 100 or more days is silently misparsed - the third digit lands in the FILLER and the expiry becomes a truncated 2-digit value (e.g. '100' -> 10 days), so authorizations are deleted sooner than configured.

#### A-050 - D4 - severity: low - ●

- source: authorization-processing.j1 (F05)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:58`
- what: `WS-DISPLAY-COUNT PIC 9(03)` receives `PA-APPROVED-AUTH-CNT` / `PA-DECLINED-AUTH-CNT` (S9(04) COMP, four digits) for screen display (COPAUS0C.cbl:788-791).
- why: counts of 1000 or more approved/declined authorizations lose their high-order digits on the summary screen (truncation, not rounding).

#### A-051 - D4 - severity: low - ●

- note: (scanner missed; candidate was not in the D4 list)
- source: authorization-processing.j1 (F06)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:40`
- what: `WS-REQSTS-PROCESS-LIMIT PIC S9(4) COMP VALUE 500` is a hardcoded cap: the message loop ends after 500 messages per transaction invocation (COPAUA0C.cbl:339-343).
- why: with more than 500 queued authorization requests, the transaction returns after 500 and the remainder wait for the next MQ trigger; the limit is not configurable (all other tuning parms of this module live in SYSIN).

#### A-052 - D4 - severity: low - ●

- source: statements.j1 (F04)
- anchor: `app/jcl/CREASTMT.JCL:54` (with `app/cpy/CVTRA05Y.cpy:16-17`, `app/cpy/COSTM01.CPY:34-35`)
- what: the SORT control statement builds `OUTREC FIELDS=(1:263,16,17:1,262,279:279,50)` — 16+262+50 = 328 bytes — into an LRECL=350 output; the copy from input position 279 takes 50 bytes, covering `TRAN-ORIG-TS` (26) but only the first 24 of 26 bytes of `TRAN-PROC-TS`.
- why: the last 2 bytes of the processing timestamp are never copied; positions 329-350 of every TRXFL record are blank pad, so `TRNX-PROC-TS` in the statement subsystem's copy is permanently 2 bytes short — deterministic (per-record) data loss, though the field is stored in the table but never printed by this unit.

#### A-053 - D4 - severity: low - ●

- source: statements.j1 (F05)
- anchor: `app/cbl/CBSTM03A.CBL:677` (with `app/cbl/CBSTM03A.CBL:135`, `app/cbl/CBSTM03A.CBL:91`, `app/cbl/CBSTM03A.CBL:462-469`, `app/cbl/CBSTM03A.CBL:220`, `app/cbl/CBSTM03A.CBL:560`)
- what: three statement display fields are smaller than their sources: `MOVE TRNX-DESC` X(100) `TO ST-TRANDT` X(49); the name STRING builds up to 25+1+25+1+25+1 = 78 chars into `ST-NAME` X(75) with no `ON OVERFLOW`; `MOVE ST-NAME` X(75) `TO L23-NAME` X(50).
- why: long transaction descriptions are cut at 49 chars on both text and HTML statements, full-length customer names lose their tail at 75, and the HTML name is cut again at 50 — deterministic display truncation to reproduce in a bug-for-bug rewrite.

#### A-054 - D4 - severity: low - ●

- source: reporting.j1 (F01)
- anchor: `app/cbl/CORPT00C.cbl:126-127` (loop bound `app/cbl/CORPT00C.cbl:498`)
- what: the JCL deck submitted to the internal reader is bounded by the hardcoded `JOB-LINES OCCURS 1000 TIMES` / `PERFORM VARYING WS-IDX ... UNTIL WS-IDX > 1000`; only 17 deck lines exist in JOB-DATA-1, and loop termination relies solely on the `'/*EOF'` sentinel at element 17.
- why: latent bound — if JOB-DATA-1 ever grew past 1000 lines the loop would silently truncate the submitted JCL (job never runs); conversely, if the `'/*EOF'` sentinel were lost, elements 18-1000 are uninitialized storage that would be written to the reader. No overflow today (17 << 1000).

#### A-055 - D4 - severity: low - ●

- source: _unassigned.j1 (F01)
- anchor: `app/app-transaction-type-db2/cpy/CSDB2RWY.cpy:34-38` (use `app/app-transaction-type-db2/cpy/CSDB2RPY.cpy:55-61`)
- what: the DSNTIAC formatted-message area is capped at 10 lines x 72 chars — `WS-DSNTIAC-FMTD-TEXT-LINE PIC X(72) OCCURS 10 TIMES`, `WS-DSNTIAC-MESG-LEN VALUE +720` — and 9999-FORMAT-DB2-MESSAGE CALLs DSNTIAC with LRECL=72 into exactly this area.
- why: a SQLCA message formatting to more than 10 lines has nowhere to go and the `WS-RETURN-MSG` text truncates; diagnostic path only, no data or control flow affected.

#### A-056 - D4 - severity: low - ○

- source: _unassigned.j1 (F13)
- anchor: `app/app-transaction-type-db2/cpy/CSDB2RPY.cpy:74-83`
- what: 9999-FORMAT-DB2-MESSAGE STRINGs TRIM(action) + ' SQLCODE:' + WS-DISP-SQLCODE + ' ' + the full 720-byte WS-DSNTIAC-FMTD-TEXT (`:80`, DELIMITED BY SIZE) INTO WS-LONG-MSG with no ON OVERFLOW clause.
- why: the concatenation can reach ~790 bytes, but WS-LONG-MSG is declared outside this packet's files (not in CSDB2RPY/CSDB2RWY), so whether the STRING overflows at runtime cannot be determined from the sources → ○, flagged for the verifier.

### D5 — Date & century handling

16 finding(s): 0 critical, 1 high, 6 medium, 9 low; scanner candidates: 751 (80 confirmed, 671 dismissed).

#### A-057 - D5 - severity: high - ●

- note: (candidates CBPAUP0C.cbl:187, CBPAUP0C.cbl:282, COPAUA0C.cbl:874)
- source: authorization-processing.j1 (F07)
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:280-284`
- what: expiry age is computed as `WS-DAY-DIFF = CURRENT-YYDDD - WS-AUTH-DATE` on raw 5-digit YYDDD values, where WS-AUTH-DATE is the 99999-complement inversion of the stored key (`COMPUTE WS-AUTH-DATE = 99999 - PA-AUTH-DATE-9C`, line 280; encoding `PA-AUTH-DATE-9C = 99999 - WS-YYDDD` at COPAUA0C.cbl:874).
- why: the subtraction is only valid within one calendar year. Across a year boundary an auth from Dec 31 (YYDDD 25365) checked on Jan 2 (26002) yields WS-DAY-DIFF = 637, so every pending authorization older than the first day of January is treated as centuries-old and deleted (`WS-DAY-DIFF >= WS-EXPIRY-DAYS`, line 284) on the first batch run of the new year - premature deletion of fresh pending authorizations.

#### A-058 - D5 - severity: medium - ◐

- source: account-management.j1 (F01)
- anchor: `app/cbl/COACTUPC.cbl:3976-4000` and `app/cbl/COACTUPC.cbl:4047-4052` (validated copy only: `app/cbl/COACTUPC.cbl:1478-1543`; raw parts captured at `app/cbl/COACTUPC.cbl:1142-1209`, `app/cbl/COACTUPC.cbl:1254-1275`)
- what: the open/expiry/reissue and DOB dates written to the master files are rebuilt by `STRING ACUP-NEW-*-YEAR '-' ACUP-NEW-*-MON '-' ACUP-NEW-*-DAY`, i.e. from the raw screen parts, while the date edit validated and normalized only a copy (`MOVE ACUP-NEW-* TO WS-EDIT-DATE-CCYYMMDD`; nothing ever writes the normalized value back to ACUP-NEW).
- why: the 2-column map fields are `JUSTIFY=(RIGHT)` (e.g. `app/bms/COACTUP.bms:299-303`), so a single-digit month/day can arrive space-padded, pass the edit, and be stored as `YYYY- 3- 7` — an embedded space inside the `YYYY-MM-DD` invariant on ACCTDAT/CUSTDAT, and a value different from the one LE-validated. Inferred (`◐`): the exact padded bytes depend on BMS right-justify behavior and the zoned-digit compare in the edit, which the source alone cannot prove; the no-write-back data flow itself is read directly.

#### A-059 - D5 - severity: medium - ●

- source: account-management.j1 (F02); merged with batch-orchestration.j1 (F01).
- anchor: `app/cpy/CSUTLDWY.cpy:9-10` (consumer `app/cpy/CSUTLDPY.cpy:70-84`); applied at all four account-management date fields (`app/cbl/COACTUPC.cbl:1478-1543`, members `:1479-1481`, `:1491-1493`, `:1504-1506`, `:1534-1537`)
- what: century validation admits exactly two values — `88 THIS-CENTURY VALUE 20` and `88 LAST-CENTURY VALUE 19` on `WS-EDIT-DATE-CC`; the consumer tests `IF THIS-CENTURY OR LAST-CENTURY ... ELSE SET INPUT-ERROR ... 'Century is not valid.'`, so any date with century 21+ (from 2100-01-01 onward) or a corrupted century is rejected on every field validated through EDIT-DATE-CCYYMMDD (open/expiry/reissue/DOB in COACTUPC).
- why: a hard, acknowledged-as-intentional ceiling at year 2099 ("Not having learnt our lesson from history and Y2K", `app/cpy/CSUTLDPY.cpy:66-69`); fail-safe (explicit error, not silent misclassification), but a correctness limit under edge conditions that a bug-for-bug rewrite must reproduce, not widen. Severity taken from batch-orchestration.j1 F01 (medium), the packet that owns the copybooks; account-management.j1 F02 judged the same window low at its call sites.

#### A-060 - D5 - severity: medium - ◐

- source: transaction-posting.j1 (F02)
- anchor: `app/cbl/CBTRN02C.cbl:414`
- what: the expiry decision is a byte-string compare `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)`.
- why: correctness silently requires both sides to be same-format sortable `YYYY-MM-DD`-style strings; neither format is defined in this packet (`ACCT-EXPIRAION-DATE` lives in `CVACT01Y`, the DALYTRAN producer is out of packet — Q4), so a format divergence accepts or rejects transactions wrongly. All other year handling in the packet is 4-digit (`COB-YYYY`/`DB2-YYYY` X(04)) with no 2-digit year or century window.

#### A-061 - D5 - severity: medium - ●

- source: transaction-inquiry.j1 (F02)
- anchor: `app/cbl/COTRN02C.cbl:397-407` (family, 2 members: also `app/cbl/COTRN02C.cbl:417-427`)
- what: the Orig/Proc date validation accepts any date that CSUTLDTC reports with message number 2513: `IF CSUTLDTC-RESULT-MSG-NUM NOT = '2513'` treats 2513 as pass.
- why: 2513 is CEEDAYS `FC-UNSUPP-RANGE` (`app/cbl/CSUTLDTC.cbl:66`, token 0x09D1 = 2513), so dates outside CEEDAYS's convertible range (before 1582-10-15) bypass validity checking and are written to `TRAN-ORIG-TS`/`TRAN-PROC-TS` (`app/cbl/COTRN02C.cbl:464-465`); whether month/day is even validated for such dates is not determinable from this unit's sources (○ on that sub-question). Same pattern exists in CORPT00C (other unit).

#### A-062 - D5 - severity: medium - ◐

- note: (candidates COPAUS2C.cbl:39, :97, :103, :172, :228)
- source: authorization-processing.j1 (F08)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:95-114`
- what: the fraud-record timestamp is built from 2-digit-year parts: WS-AUTH-YY from PA-AUTH-ORIG-DATE(1:2) (line 103), then parsed by DB2 `TIMESTAMP_FORMAT(:AUTH-TS,'YY-MM-DD HH24.MI.SSNNNNNN')` (lines 171-172, 227-228), which applies an implicit DB2 century rule; the fraud report date is accepted as `MMDDYY(WS-CUR-DATE)` with DATESEP (line 97) and persisted as 'MM/DD/YY' into PA-FRAUD-RPT-DATE (line 101) while the DB2 column gets CURRENT DATE (line 194).
- why: fraud records stored in CARDDEMO.AUTHFRDS carry a century-ambiguous timestamp (DB2's YY window decides 19xx vs 20xx) and the IMS segment stores the report date as a 2-digit-year string with slashes - two different date representations for the same event, both century-ambiguous.

#### A-063 - D5 - severity: medium - ●

- source: reporting.j1 (F03)
- anchor: `app/cbl/CORPT00C.cbl:381-436` (submission `app/cbl/CORPT00C.cbl:429-436`)
- what: the custom date range is validated field by field (presence, numeric, month 1-12, day <=31, calendar validity via CSUTLDTC at 392-426) but `WS-START-DATE <= WS-END-DATE` is never checked before the job is submitted.
- why: an inverted range passes all validation; the batch pipeline's SORT INCLUDE (`TRAN-PROC-DT,GE,start,AND,...,LE,end`, `app/proc/TRANREPT.prc` STEP05R) then matches nothing and CBTRN03C produces an empty report silently — a wrong-looking result with no error surfaced to the user. Scanner missed it (no per-line candidate covers the ordering check).

#### A-064 - D5 - severity: low - ●

- source: authentication-and-session.j1 (F03)
- what: the sign-on screen date is assembled as `mm/dd/yy` — the century is dropped by `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` and the 8-byte group moved to `CURDATEO`.
- why: display-only 2-digit year; no century window, pivot or date arithmetic anywhere in the unit (the 4-digit `WS-CURDATE-YEAR` exists but is discarded for the screen) — cosmetic century ambiguity on screen, and a rewrite must reproduce `mm/dd/yy` for parity.
- family (5 candidates confirmed here): `app/bms/COSGN00.bms:51`, `app/cbl/COSGN00C.cbl:188`, `app/cbl/COSGN00C.cbl:190`, `app/cpy/CSDAT01Y.cpy:30`, `app/cpy/CSDAT01Y.cpy:35` (member `app/cbl/COSGN00C.cbl:186-190` is the assembly block).

#### A-065 - D5 - severity: low - ●

- source: user-administration.j1 (F02)
- anchor: `app/cbl/COADM01C.cbl:216` (primary, year truncation)
- anchor: `app/cbl/COADM01C.cbl:218` (family: move to screen)
- anchor: `app/cbl/COUSR00C.cbl:573-575` (family, same two-step pattern)
- anchor: `app/cbl/COUSR01C.cbl:225-227` (family)
- anchor: `app/cbl/COUSR02C.cbl:307-309` (family)
- anchor: `app/cbl/COUSR03C.cbl:254-256` (family)
- anchor: `app/bms/COADM01.bms:51` (family: `INITIAL='mm/dd/yy'`)
- anchor: `app/bms/COUSR00.bms:51` (family)
- anchor: `app/bms/COUSR01.bms:51` (family)
- anchor: `app/bms/COUSR02.bms:51` (family)
- anchor: `app/bms/COUSR03.bms:51` (family)
- what: every screen header date is presented as mm/dd/yy: each POPULATE-HEADER-INFO truncates the 4-digit year from `FUNCTION CURRENT-DATE` (`WS-CURDATE-YEAR PIC 9(04)`, `app/cpy/CSDAT01Y.cpy:20`) via `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` and moves the 2-digit form to CURDATEO; the CURDATE map fields are 8 bytes with INITIAL='mm/dd/yy'.
- why: display-only: CURDATE is ASKIP/protected on all five maps and CURDATEO is rewritten before every SEND; the 2-digit form never enters storage, comparison, or arithmetic, so there is no century-window defect — the century is lost at the UI only. All 15 candidates form this one family (identical verdict to menu-navigation F02 for the same pattern in COMEN01C).

#### A-066 - D5 - severity: low - ●

- source: menu-navigation.j1 (F02)
- anchor: `app/cbl/COMEN01C.cbl:247-251` (primary)
- anchor: `app/bms/COMEN01.bms:51` (family: `INITIAL='mm/dd/yy'`)
- anchor: `app/cbl/COMEN01C.cbl:249` (family: year truncation)
- anchor: `app/cbl/COMEN01C.cbl:251` (family: move to screen)
- what: the menu header date is presented as mm/dd/yy: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` (:249) truncates the 4-digit year from `FUNCTION CURRENT-DATE` (`WS-CURDATE-YEAR PIC 9(04)`, `app/cpy/CSDAT01Y.cpy:20`) to two digits and displays it in CURDATEO (:251).
- why: display-only (CURDATE is ASKIP, `app/bms/COMEN01.bms:47-51`, and POPULATE-HEADER-INFO overwrites CURDATEO before every SEND); no century window, no date arithmetic on the 2-digit form — century is lost at the UI only, no computation is affected. All three D5 candidates form this one family.

#### A-067 - D5 - severity: low - ●

- source: card-management.j1 (F01)
- anchor: `app/cbl/COCRDLIC.cbl:654-658`, `app/cbl/COCRDSLC.cbl:439-443`, `app/cbl/COCRDUPC.cbl:1064-1068`, `app/bms/COCRDLI.bms:51`, `app/bms/COCRDSL.bms:51`, `app/bms/COCRDUP.bms:51`
- what: the screen header date is displayed as mm/dd/yy with a 2-digit year: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` truncates the 4-digit current year to its last two digits and the result is sent to the 8-character CURDATE field, whose BMS INITIAL is 'mm/dd/yy'.
- why: display-only 2-digit year (class D5 instantiated for COBOL); every use of WS-CURDATE-YY / WS-CURDATE-MM-DD-YY was traced and none feeds a comparison or arithmetic, and no century window/pivot exists anywhere in the unit - cosmetic, but a rewrite must reproduce the ambiguous on-screen century. Family: 9 candidate members confirmed (COCRDLIC:656,658; COCRDSLC:441,443; COCRDUPC:1066,1068; COCRDLI.bms:51; COCRDSL.bms:51; COCRDUP.bms:51). Note the card expiry year is a separate, correctly-handled 4-digit field (edit range 1950-2099 at `app/cbl/COCRDUPC.cbl:96-99`).

#### A-068 - D5 - severity: low - ●

- source: account-management.j1 (F03)
- anchor: `app/cbl/COACTUPC.cbl:2680-2684` and `app/cbl/COACTVWC.cbl:443-447` (map placeholders `app/bms/COACTUP.bms:47-51`, `app/bms/COACTVW.bms:47-51`; target field `app/cpy/CSDAT01Y.cpy:30-35`)
- what: the screen-header date is built as `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` and sent to the 8-column `CURDATEO` field — the century of the 4-digit `WS-CURDATE-YEAR` (`PIC 9(04)`, `app/cpy/CSDAT01Y.cpy:20`) is truncated to a 2-digit `mm/dd/yy` display on both the update and view screens.
- why: 2-digit-year idiom (D5), but display-only: the truncated value is never used in comparisons or storage, so the impact is cosmetic. A parity rewrite must keep the 8-column layout and 2-digit year to reproduce the screens. All 6 scanned members (both BMS placeholders, both MOVE pairs) confirmed under this finding.

#### A-069 - D5 - severity: low - ●

- source: transaction-inquiry.j1 (F01)
- anchor: `app/bms/COTRN00.bms:51` (family, 11 members: also `app/bms/COTRN01.bms:51`, `app/bms/COTRN02.bms:51`, `app/cbl/COTRN00C.cbl:385`, `app/cbl/COTRN00C.cbl:388`, `app/cbl/COTRN00C.cbl:578`, `app/cbl/COTRN00C.cbl:580`, `app/cbl/COTRN01C.cbl:254`, `app/cbl/COTRN01C.cbl:256`, `app/cbl/COTRN02C.cbl:563`, `app/cbl/COTRN02C.cbl:565`)
- what: every date shown on all three screens is century-truncated to `mm/dd/yy` — the header `CURDATE` is built as `WS-CURDATE-YEAR(3:2)` → `WS-CURDATE-YY`, and the list Date column slices `WS-TIMESTAMP-DT-YYYY(3:2)` out of `TRAN-ORIG-TS`.
- why: presentation ambiguity only: no 2-digit-year arithmetic, comparison, or century window exists anywhere in the unit (verified by reading all date handling), so the century is lost for display but never for logic. The BMS `INITIAL='mm/dd/yy'` literals are placeholders overwritten at runtime.

#### A-070 - D5 - severity: low - ●

- source: bill-payment.j1 (F01)
- anchor: `app/bms/COBIL00.bms:47-51`, `app/cbl/COBIL00C.cbl:330`, `app/cbl/COBIL00C.cbl:332`
- what: The bill-pay header date is displayed as mm/dd/yy - WS-CURDATE-YEAR (PIC 9(04), fed by FUNCTION CURRENT-DATE) is truncated to its last two digits via reference modification `(3:2)` into WS-CURDATE-YY (PIC 9(02)) and moved to CURDATEO; the BMS field's INITIAL is 'mm/dd/yy'.
- why: Display-only (ASKIP field), so no date arithmetic runs on the 2-digit form - stored transaction timestamps use the 4-digit YYYY-MM-DD form (F01 is the mm/dd/yy family covering candidates bms:51, cbl:330, cbl:332; impact is cosmetic century ambiguity for the human reader, kept for bug-for-bug parity).

#### A-071 - D5 - severity: low - ●

- source: statements.j1 (F06)
- anchor: `app/cpy/CUSTREC.cpy:19`
- what: `CUST-DOB-YYYYMMDD PIC X(10)` — the name declares the 8-character `YYYYMMDD` format but the storage is 10 bytes.
- why: declared format and storage disagree (either 2 unspecified trailing bytes, or the real format is the 10-char `YYYY-MM-DD`); no date logic in this unit consumes the field (CBSTM03A uses only name/address/FICO from CUSTREC), so the impact here is a latent data-contract hazard, not a live date bug.

#### A-072 - D5 - severity: low - ●

- source: reporting.j1 (F02)
- anchor: `app/cbl/CORPT00C.cbl:618-622` (map placeholder `app/bms/CORPT00.bms:51`)
- what: the screen date header is displayed as MM/DD/YY with a 2-digit year — `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` then `MOVE WS-CURDATE-MM-DD-YY TO CURDATEO`; map INITIAL='mm/dd/yy'.
- why: century is dropped from the display (ambiguous after 2100 / before 1900); display-only — all report date math in this program uses 4-digit years, so no computation is affected. Family: candidates `app/bms/CORPT00.bms:51`, `app/cbl/CORPT00C.cbl:620`, `app/cbl/CORPT00C.cbl:622`.

### D6 — Loop-tail / last-record loss

13 finding(s): 0 critical, 5 high, 7 medium, 1 low; manual class: hunted by reading, no scanner candidates exist.

#### A-073 - D6 - severity: high - ●

- source: card-management.j1 (F05)
- anchor: `app/cbl/COCRDLIC.cbl:1294-1307`
- what: in 9100-READ-BACKWARDS the initial READPREV (after STARTBR GTEQ on the page's first card) reads the record immediately preceding the current page and discards it - only `SUBTRACT 1 FROM WS-SCRN-COUNTER` happens; the record is never stored, filtered, or counted.
- why: STARTBR GTEQ positions at the page's first record, so that first READPREV returns the last record of the previous page; discarding it means every page-up skips exactly one record (page-up from [F..F+6] displays [F-8..F-2], never F-1). The record skipped per page is real data the user can no longer reach by paging; because the loop must then store 7 rows from one record further back, a full previous page also drives the browse past the file start into the error path (F06) - F7 from page 2 shows only 6 of the 7 previous records.

#### A-074 - D6 - severity: high - ●

- source: interest-calculation.j1 (F01)
- anchor: `app/cbl/CBACT04C.cbl:188-222` (flush sites `app/cbl/CBACT04C.cbl:196` and dead `app/cbl/CBACT04C.cbl:220`)
- what: the control-break flush `1050-UPDATE-ACCOUNT` is only PERFORMed when `TRANCAT-ACCT-ID` changes (`:194-196`); at EOF the loop simply ends, so the final account group is never posted.
- why: the last account of every run never gets `WS-TOTAL-INT` added to `ACCT-CURR-BAL` and never has `ACCT-CURR-CYC-CREDIT/DEBIT` zeroed (`:352-354`), while its per-row interest transactions ARE written to SYSTRAN (`:215`, `:500`) - ledger divergence and a wrong account-master balance on every run. Writers of `END-OF-FILE` verified: only init `'N'` (`:137`) and `MOVE 'Y'` (`:340`); the only live `1050` call site is `:196`.

#### A-075 - D6 - severity: high - ●

- source: reporting.j1 (F05)
- anchor: `app/cbl/CBTRN03C.cbl:173-178` (jump target after period `app/cbl/CBTRN03C.cbl:206-208`)
- what: the date-range filter `IF TRAN-PROC-TS(1:10) >= WS-START-DATE AND TRAN-PROC-TS(1:10) <= WS-END-DATE CONTINUE ELSE NEXT SENTENCE` — with no period until `END-PERFORM.` at line 206, `NEXT SENTENCE` transfers control past the whole loop to the close routines at 208, instead of skipping the record.
- why: the first transaction dated outside the DATEPARM range terminates the entire run: all subsequent transactions are lost and no page/account/grand totals are written. Dormant only because TRANREPT.prc STEP05R SORT pre-filters dates (INCLUDE COND on TRAN-PROC-DT,305,10,CH) before CBTRN03C reads TRANFILE; any divergence between the SORT SYMNAMES dates and the DATEPARM stream (e.g. manual runs of the proc with its hardcoded `C'2022-01-01'`/`C'2022-07-06'` dates, or a stale DATEPARM dataset) silently truncates the report.

#### A-076 - D6 - severity: high - ●

- source: reporting.j1 (F06)
- anchor: `app/cbl/CBTRN03C.cbl:181-188` (EOF branch `app/cbl/CBTRN03C.cbl:197-204`, flush routine `app/cbl/CBTRN03C.cbl:306-316`)
- what: `1120-WRITE-ACCOUNT-TOTALS` is performed only on `TRAN-CARD-NUM` change; the EOF branch writes page totals and grand totals but never flushes the pending `WS-ACCOUNT-TOTAL` for the final card.
- why: the last card's "Account Total" line is missing from every report run. The card-number control break is otherwise valid because TRANREPT.prc sorts the input by TRAN-CARD-NUM (STEP05R `SORT FIELDS=(TRAN-CARD-NUM,A)`) — only the final-group flush is missing.

#### A-077 - D6 - severity: high - ●

- source: reporting.j1 (F07)
- anchor: `app/cbl/CBTRN03C.cbl:197-204` (first, correct ADD `app/cbl/CBTRN03C.cbl:287-288`)
- what: at EOF the ELSE branch executes `ADD TRAN-AMT TO WS-PAGE-TOTAL WS-ACCOUNT-TOTAL` while `TRAN-RECORD` still holds the last successfully read record (READ at EOF does not modify it), whose amount was already added in `1100-WRITE-TRANSACTION-REPORT`.
- why: the final page total and the grand total are overstated by exactly the last transaction's amount on every run with at least one transaction; `WS-ACCOUNT-TOTAL` is also inflated but never written (F06).

#### A-078 - D6 - severity: medium - ●

- source: user-administration.j1 (F13)
- anchor: `app/cbl/COUSR00C.cbl:354-372` (primary: the page-number adjustment at :362-372 sits inside `IF USER-SEC-NOT-EOF`)
- anchor: `app/cbl/COUSR00C.cbl:245` (NEXT-PAGE-YES set before the call, never cleared on the EOF path)
- anchor: `app/cbl/COUSR00C.cbl:248-255` (the "already at the top" guard that becomes unreachable)
- anchor: `app/cbl/COUSR00C.cbl:388-389` (USRID-FIRST refreshed only when row 1 populates)
- anchor: `app/cbl/COUSR00C.cbl:434-435` (USRID-LAST refreshed only when row 10 populates)
- what: in PROCESS-PAGE-BACKWARD, when the fill loop hits top-of-file (READPREV ENDFILE), the :362-372 block is skipped entirely, so CDEMO-CU00-PAGE-NUM is never decremented (never reaches 1), NEXT-PAGE-YES stays set, and USRID-FIRST/LAST keep their stale values on partial pages.
- why: first-record edge of the browse loop, asymmetric with the forward tail (:317-323, which does adjust on EOF): once PAGE-NUM > 1, repeated PF7 re-browses from the stale USRID-FIRST and re-displays the same top-of-file records under a frozen page number, the "You are already at the top of the page..." message is unreachable, and the user can land on an entirely empty list labeled with the old page number. No record data is lost or skipped, but the pagination state is wrong at the loop's first-record boundary.

#### A-079 - D6 - severity: medium - ●

- source: card-management.j1 (F06)
- anchor: `app/cbl/COCRDLIC.cbl:1361-1370`, `app/cbl/COCRDLIC.cbl:1304-1318`
- what: the backward browse loop handles only DFHRESP(NORMAL)/DUPREC; any other response - including the ENDFILE that legitimately occurs when READPREV moves before the file's first record - falls into WHEN OTHER, sets the generic file-error message and exits.
- why: reaching the top of the file is normal end-of-pages, yet the user gets "File Error: READ on CARDDAT returned RESP ..." with a partially-filled page instead of the graceful ENDFILE treatment the forward loop gives at `app/cbl/COCRDLIC.cbl:1233-1245`; combined with F05's off-by-one this fires on an ordinary page-2-to-page-1 page-up.

#### A-080 - D6 - severity: medium - ●

- source: card-management.j2 (F04)
- anchor: `app/cbl/COCRDLIC.cbl:1294-1318` (first READPREV and its EVALUATE), `app/cbl/COCRDLIC.cbl:1284-1286` (counter set to WS-MAX-SCREEN-LINES + 1)
- what: 9100-READ-BACKWARDS issues one extra READPREV before the display loop and discards its record — the EVALUATE at :1304-1318 only does `SUBTRACT 1 FROM WS-SCRN-COUNTER` (8→7); nothing stores the fetched record into any row.
- why: the first READPREV after `STARTBR GTEQ` returns the record immediately preceding the current page's first card — exactly the last row of the previous page — so every page-up shifts the window back one record too far and that record never appears on any page.

#### A-081 - D6 - severity: medium - ●

- source: transaction-posting.j1 (F06)
- anchor: `app/cbl/CBTRN01C.cbl:164-186`
- what: after EOF sets the flag, the xref/account lookup still runs one extra time on the stale `DALYTRAN-RECORD`.
- why: the post-read guard at :167 wraps only the `DISPLAY`; lines :170-184 execute unconditionally, so the loop's final iteration re-looks up the last record's card/account with stale data before the `UNTIL` re-test — boundary defect at the loop tail. Contrast `CBTRN02C`, whose guard at :205 covers the whole body.

#### A-082 - D6 - severity: medium - ●

- source: transaction-inquiry.j1 (F05)
- anchor: `app/cbl/COTRN00C.cbl:339-341`
- what: PF7 backward paging discards one record per page: the priming `READPREV` always executes and its record is never displayed.
- why: the guard `IF EIBAID NOT = DFHENTER AND DFHPF8` is always true for the only caller (PROCESS-PF7-KEY, entered with EIBAID=PF7), and a READPREV after `STARTBR(TRNID-FIRST)` already returns the record *before* the key — no priming is needed backward (unlike forward, where the priming READNEXT legitimately skips the already-displayed key record at `app/cbl/COTRN00C.cbl:285-287`). Each backward page therefore omits the previous page's last row and shifts the page content back by one (top row empty at top-of-file).

#### A-083 - D6 - severity: medium - ●

- source: transaction-inquiry.j1 (F07)
- anchor: `app/cbl/COTRN00C.cbl:285-287`
- what: entering the list from COTRN01C's PF5 ("Browse Tran.") skips the first record of the file: EIBAID is still X'F5' when first-entry PROCESS-ENTER-KEY reaches PROCESS-PAGE-FORWARD, so the guard `(EIBAID≠ENTER)∧(EIBAID≠PF7)∧(EIBAID≠PF3)` is true and the priming READNEXT runs with TRAN-ID=LOW-VALUES.
- why: XCTL keeps the same task, so EIBAID holds the key pressed on the *calling* screen (`app/cbl/COTRN01C.cbl:125-127` sets context 0, making COTRN00C take the first-entry branch at `app/cbl/COTRN00C.cbl:112-115`); the priming read consumes and discards TRANSACT record 1, so page 1 lists records 2-11. The guard's enumeration of AIDs was written for the re-entry paths and never accounts for the first-entry path's stale EIBAID.

#### A-084 - D6 - severity: medium - ◐

- source: authorization-processing.j1 (F09)
- anchor: `app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:279-283`
- what: the child-unload loop ends only on GNP status 'GE' (line 273-278); a 'GB' falls into the `NOT EQUAL TO SPACES AND 'GE'` branch (line 279) and abends. The identical pattern is in DBUNLDGS.CBL:290-294.
- why: the sibling program CBPAUP0C.cbl:259-265 treats both 'GE' and 'GB' as the normal end of children for the same GNP-on-PAUTDTL1 call - evidence that GB is an anticipated status here. If IMS returns GB when the last root's children are exhausted (end of database), every unload of a database whose final root has children ends in a spurious 9999-ABEND with 4000-FILE-CLOSE skipped; the unload output is complete-but-RC16.

#### A-085 - D6 - severity: low - ●

- source: transaction-inquiry.j1 (F06)
- anchor: `app/cbl/COTRN00C.cbl:359-369`
- what: the backward page-number decrement is guarded by `IF TRANSACT-NOT-EOF`, so when the backward fill loop itself hit top-of-file the counter is never decremented.
- why: paging back into the first page leaves the stale page number displayed (e.g. "Page 2" over first-page records); because POPULATE only refreshes `CDEMO-CT00-TRNID-FIRST` when row 1 is filled (`app/cbl/COTRN00C.cbl:390-393`), which never happens on the short final backward page, repeated PF7 re-browses the same stale key and the counter never recovers.

### D7 — Silent fallbacks

25 finding(s): 0 critical, 3 high, 19 medium, 3 low; scanner candidates: 177 (19 confirmed, 158 dismissed).

#### A-086 - D7 - severity: high - ●

- source: account-management.j1 (F04)
- anchor: `app/cbl/COACTUPC.cbl:2606-2615` (unconsumed failure state produced at `app/cbl/COACTUPC.cbl:3936-3942`; success message `app/cbl/COACTUPC.cbl:2968-2969`)
- what: after `9600-WRITE-PROCESSING`, the inner `EVALUATE TRUE` handles only `COULD-NOT-LOCK-ACCT-FOR-UPDATE`, `LOCKED-BUT-UPDATE-FAILED` and `DATA-WAS-CHANGED-BEFORE-UPDATE`; a customer-record lock failure sets `COULD-NOT-LOCK-CUST-FOR-UPDATE` (`app/cbl/COACTUPC.cbl:3939`), which matches none of them, so it falls into `WHEN OTHER` → `SET ACUP-CHANGES-OKAYED-AND-DONE`.
- why: silent fallback that converts a failure into success: the user is shown "Changes committed to database" although neither REWRITE ran — both the account and the customer update are silently dropped and the session state resets as if the save had succeeded.

#### A-087 - D7 - severity: high - ●

- source: bill-payment.j1 (F02)
- anchor: `app/cbl/COBIL00C.cbl:210-235` (member error branches: `app/cbl/COBIL00C.cbl:429-435`, `app/cbl/COBIL00C.cbl:460-466`, `app/cbl/COBIL00C.cbl:489-495`)
- what: In the CONF-PAY-YES path, READ-CXACAIX-FILE, STARTBR-TRANSACT-FILE and READPREV-TRANSACT-FILE each set WS-ERR-FLG and send an error screen in their WHEN OTHER branches, but PROCESS-ENTER-KEY performs them back-to-back with no ERR-FLG re-check - the payment continues after any of them fails.
- why: After a failed XREF read, MOVE XREF-CARD-NUM TO TRAN-CARD-NUM (line 225) takes the stale/uninitialized CARD-XREF-RECORD working-storage value; after a failed READPREV WHEN OTHER, TRAN-ID still holds HIGH-VALUES (set at 212) and ADD 1 at 217 runs on non-numeric data; the transaction is written and the account debited anyway, while the user is shown "Unable to lookup..." - the payment in fact posts with corrupt fields. Family covering candidates cbl:429, cbl:460, cbl:489.

#### A-088 - D7 - severity: high - ●

- source: bill-payment.j1 (F03)
- anchor: `app/cbl/COBIL00C.cbl:233-235` (branch group `app/cbl/COBIL00C.cbl:522-547`, candidate line 540)
- what: WRITE-TRANSACT-FILE's WHEN OTHER branch (and the DUPKEY/DUPREC branch at 533-539) sets WS-ERR-FLG and sends "Unable to Add Bill pay Transaction...", but the caller unconditionally executes COMPUTE ACCT-CURR-BAL = ACCT-CURR-BAL - TRAN-AMT and PERFORM UPDATE-ACCTDAT-FILE.
- why: When the transaction write fails, the account balance is still reduced and rewritten - the account is debited with no corresponding transaction record, leaving ACCTDAT and TRANSACT inconsistent (wrong financial result; the error return code is reported but its consequence is ignored).

#### A-089 - D7 - severity: medium - ●

- source: authentication-and-session.j1 (F04)
- anchor: `app/cbl/COSGN00C.cbl:110-115` (also `app/cbl/COSGN00C.cbl:117-130`, `app/cbl/COSGN00C.cbl:198-204`)
- what: `EXEC CICS RECEIVE MAP` captures `RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` but no statement tests them; no EXEC CICS command in the program checks RESP at all (`SEND`, `ASSIGN`, `XCTL` neither capture nor test).
- why: on a failed RECEIVE (e.g. `MAPFAIL` when ENTER arrives with no modified data) validation silently proceeds on stale/low-value map contents and the user sees `'Please enter User ID ...'` instead of the real condition — a silent fallback onto an assumption; correctness risk under edge conditions, recoverable by re-entry. (Excavation marker, scanner-missed by the WHEN-OTHER scan.)

#### A-090 - D7 - severity: medium - ●

- source: user-administration.j1 (F03)
- anchor: `app/cbl/COADM01C.cbl:194-200`
- anchor: `app/cbl/COUSR00C.cbl:551-557`
- anchor: `app/cbl/COUSR01C.cbl:203-209`
- anchor: `app/cbl/COUSR02C.cbl:285-291`
- anchor: `app/cbl/COUSR03C.cbl:232-238`
- what: all five `EXEC CICS RECEIVE ... MAP` commands capture `RESP(WS-RESP-CD)` / `RESP2(WS-REAS-CD)` and no program ever tests those values for the RECEIVE; processing continues on the received AI map regardless of the command's outcome.
- why: ignored return code — the literal D7 instantiation for CICS COBOL. Under edge conditions (e.g. MAPFAIL) the programs evaluate EIBAID and the AI fields on stale/garbage input instead of reporting the failure. In COADM01C `WS-RESP-CD`/`WS-REAS-CD` are never read at all; in the CU* programs the next file command simply overwrites them. Scanner missed it (it flags `WHEN OTHER` only); same class as menu-navigation F05 for COMEN01C.

#### A-091 - D7 - severity: medium - ◐

- source: user-administration.j1 (F04)
- anchor: `app/cbl/COUSR00C.cbl:592` (primary: `* GTEQ` commented out)
- anchor: `app/cbl/COUSR00C.cbl:586-595` (STARTBR)
- anchor: `app/cbl/COUSR00C.cbl:600-606` (NOTFND reported as top-of-page)
- anchor: `app/cbl/COUSR00C.cbl:218-222` (LOW-VALUES browse key on empty search)
- what: STARTBR-USER-SEC-FILE positions the USRSEC browse with the GTEQ option commented out (:592); PROCESS-ENTER-KEY seeds SEC-USR-ID with LOW-VALUES when the search field is empty (:218-222), and the STARTBR NOTFND branch (:600-606) reports any miss as the benign "You are at the top of the page..." and sends an empty list.
- why: the pagination code is written as if GTEQ were active (it repositions on USRID-FIRST/LAST and skips one record at :288-290), but under the CICS default (no GTEQ) a browse is positioned only by an equal key; no USRSEC record has key X'00'×8, so first entry, empty search, and prefix searches can yield NOTFND — misreported as top-of-page with no rows shown instead of a list. ◐: the consequence depends on CICS STARTBR default-match semantics, which are not verifiable from the workspace sources; needs a runtime check.

#### A-092 - D7 - severity: medium - ●

- source: user-administration.j1 (F05)
- anchor: `app/cbl/COUSR03C.cbl:188-192` (primary: READ at :190, unconditional DELETE at :191)
- anchor: `app/cbl/COUSR03C.cbl:305-311` (DELETE without RIDFLD)
- anchor: `app/cbl/COUSR03C.cbl:329-336` (resulting WHEN OTHER path)
- what: DELETE-USER-INFO performs READ-USER-SEC-FILE and then unconditionally PERFORMs DELETE-USER-SEC-FILE — there is no `IF NOT ERR-FLG-ON` recheck between the two, although the READ's failure branch sets the flag; the DELETE itself omits RIDFLD, so it deletes "the record read for update in this task".
- why: ignored return code: when the READ fails (NOTFND for a typed-in unknown ID), the handler has already sent "User ID NOT found..." and set ERR-FLG, but the delete still runs; with no successfully-read record in the task the RIDFLD-less DELETE fails and surfaces as the contradictory "Unable to Update User..." message (F06) — the program relies on CICS to stop it instead of on its own flag. Contrast: PROCESS-ENTER-KEY in the same file does recheck at `app/cbl/COUSR03C.cbl:164`.

#### A-093 - D7 - severity: medium - ●

- source: user-administration.j1 (F07)
- anchor: `app/cbl/COUSR02C.cbl:215-237` (primary: no recheck between READ at :217 and comparisons at :219-234)
- anchor: `app/cbl/COUSR02C.cbl:360-366` (the REWRITE that follows)
- anchor: `app/cbl/COUSR02C.cbl:166` (contrast: PROCESS-ENTER-KEY rechecks ERR-FLG after its READ)
- what: UPDATE-USER-INFO performs READ-USER-SEC-FILE and continues straight into the four field comparisons and the REWRITE dispatch with no ERR-FLG recheck after the READ.
- why: after a NOTFND read (unknown user ID typed after a successful fetch), the handler has sent "User ID NOT found..." and set the flag, yet the program diffs the screen fields against the stale SEC-USER-DATA (spaces on a fresh pseudo-conversational task, so every edited field flags USR-MODIFIED-YES at :219-234) and attempts the REWRITE; the same-task read-for-update rule turns this into a failed REWRITE surfaced as "Unable to Update User..." rather than corruption — but the flag is computed and then ignored on this path, which is the D7 defect. The PF3 path at :111-112 additionally discards that outcome (F18).

#### A-094 - D7 - severity: medium - ●

- source: menu-navigation.j1 (F03)
- anchor: `app/cbl/COMEN01C.cbl:177-187`
- what: in the option-dispatch EVALUATE, WHEN OTHER XCTLs unconditionally to `CDEMO-MENU-OPT-PGMNAME(WS-OPTION)` without the `EXEC CICS INQUIRE PROGRAM` installation check that the COPAUS0C branch performs (:147-168); a table entry naming a program not defined to CICS raises an unhandled PGMIDERR abend.
- why: silent fallback to "assume the target is installed" — the same edge condition (option program not installed) yields a graceful "This option ... is not installed..." message for COPAUS0C but a transaction abend for every other of the 10 dispatched options.

#### A-095 - D7 - severity: medium - ●

- source: menu-navigation.j1 (F05)
- anchor: `app/cbl/COMEN01C.cbl:227-233`
- anchor: `app/cbl/COMEN01C.cbl:43-44` (declared, written, never read)
- what: RECEIVE-MENU-SCREEN captures `RESP(WS-RESP-CD)` / `RESP2(WS-REAS-CD)` but nothing in the program ever tests either field; a failed `EXEC CICS RECEIVE MAP` is ignored and processing continues on stale `COMEN1AI` input (WS-OPTION derived from it at :117-125).
- why: ignored return code, the literal D7 instantiation for CICS COBOL; under edge conditions (e.g. MAPFAIL) the menu evaluates keys and dispatches on garbage instead of reporting the failure. Scanner missed it (it flags `WHEN OTHER` only).

#### A-096 - D7 - severity: medium - ●

- source: transaction-inquiry.j1 (F04)
- anchor: `app/cbl/COTRN00C.cbl:556-562` (family, 3 members: also `app/cbl/COTRN01C.cbl:232-238`, `app/cbl/COTRN02C.cbl:541-547`)
- what: every `EXEC CICS RECEIVE MAP` captures `RESP`/`RESP2` into WS-RESP-CD/WS-REAS-CD but the codes are never evaluated — contrast the READ/STARTBR/WRITE handlers which all EVALUATE them.
- why: on a failed receive (e.g., MAPFAIL on a CLEAR-key input) the program proceeds on stale/unparsed map fields and the AID evaluation drives selection and XCTL decisions with unvalidated data. Additionally `ENDBR` and the `SEND`s issue no RESP option at all (`app/cbl/COTRN00C.cbl:694-696`, `app/cbl/COTRN02C.cbl:704-706`), so browse-teardown and send failures are invisible.

#### A-097 - D7 - severity: medium - ●

- source: bill-payment.j1 (F04)
- anchor: `app/cbl/COBIL00C.cbl:387-403` (candidate line 396)
- what: UPDATE-ACCTDAT-FILE's WHEN OTHER branch reports "Unable to Update Account..." and sets WS-ERR-FLG, but by then WRITE-TRANSACT-FILE (line 233) has already persisted the payment transaction; no compensating action removes it.
- why: On REWRITE failure the TRANSACT file holds a 'BILL PAYMENT - ONLINE' record while ACCT-CURR-BAL is unchanged - persisted inconsistency between the transaction log and the account under failure (edge) conditions.

#### A-098 - D7 - severity: medium - ●

- source: customer-data-management.j1 (F02)
- anchor: `app/cbl/CBIMPORT.cbl:439-446`
- what: in 2750-WRITE-ERROR, a failed WRITE of an error record is only DISPLAYed — no abend, no skip — and WS-ERROR-RECORDS-WRITTEN is incremented regardless of the write outcome.
- why: on an ERROR-OUTPUT write failure (e.g. full dataset) the run continues silently and the final "Errors Written: " count (CBIMPORT.cbl:476) reports error records that were never persisted; the error-report integrity is broken exactly when errors matter most.

#### A-099 - D7 - severity: medium - ◐

- source: customer-data-management.j1 (F05)
- anchor: `app/cbl/CBEXPORT.cbl:579` (family: `app/cbl/CBIMPORT.cbl:484`; correct usage contrast: `app/cbl/CBCUS01C.cbl:154-158`)
- what: both programs' abend routines invoke the abend service as a bare `CALL 'CEE3ABD'.` with no USING arguments.
- why: CEE3ABD expects an abend code and a timing option; called without its argument list the resulting user abend code is undefined — the failure path of both programs is broken relative to CBCUS01C, which passes ABCODE and TIMING correctly.

#### A-100 - D7 - severity: medium - ●

- source: transaction-type-reference.j1 (F02)
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1777` (EVALUATE at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1761-1790`)
- what: the backward paging loop (`8100-READ-BACKWARDS`) has `WHEN SQLCODE = ZERO` and `WHEN OTHER` only - no `SQLCODE = +100` branch, so normal end-of-data on page up is processed by the error arm.
- why: +100 (no rows left behind the start key, e.g. after a concurrent delete under a filter) sets `WS-DB2-ERROR`, formats a DB2 error, and leaves `WS-CA-FIRST-TR-CODE` stale, instead of ending gracefully as the forward loop does at `COTRTLIC.cbl:1694-1705`. The user sees a partial previous page in an error state.

#### A-101 - D7 - severity: medium - ●

- source: transaction-type-reference.j1 (F03)
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1706-1718` (same pattern at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1681-1691`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1952-1963`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1980-1991`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:2007-2018`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:2036-2047`)
- what: `WS-DB2-ERROR` is SET in the fetch/open/close error arms of COTRTLIC but is only ever tested at `COTRTLIC.cbl:687` (after the priming query) and `COTRTLIC.cbl:1612` (after the forward OPEN); the lookahead arm at 1681-1691 is inconsistent and never sets it at all.
- why: no caller between `PERFORM 8000-READ-FORWARD` / `8100-READ-BACKWARDS` and `2000-SEND-MAP` (e.g. `COTRTLIC.cbl:771-775`, `COTRTLIC.cbl:854-868`, `COTRTLIC.cbl:874-877`) checks the flag, so a mid-flow SQL failure produces a partial or blank screen with no user-visible error - the only plain-text error sender, `SEND-LONG-TEXT` (`COTRTLIC.cbl:2085-2095`), is invoked solely on the priming-query path (`COTRTLIC.cbl:688-690`).

#### A-102 - D7 - severity: medium - ◐

- source: transaction-type-reference.j1 (F04)
- anchor: `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:84-88` (read loop at `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:91-107`)
- what: a failed `OPEN` is only DISPLAYed (`'OPEN FILE NOT OK'`) and execution continues; the driver's `READ` (`COBTUPDT.cbl:100-107`) checks no file status, only the `AT END` condition.
- why: with the file unopened every READ fails without AT END, so `LASTREC` never becomes 'Y' and the `PERFORM UNTIL` re-treats the stale `WS-INPUT-REC` indefinitely - an endless loop of failing inserts and non-halting abends instead of a clean stop. (Consequence deduced from COBOL sequential-file status semantics, hence ◐.)

#### A-103 - D7 - severity: medium - ●

- note: (scanner missed)
- source: authorization-processing.j1 (F10)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:832-845`
- what: the XREF NOTFND branch displays an error and re-sends the screen but sets no error flag and does not stop processing; GATHER-ACCOUNT-DETAILS then continues through GETACCTDATA-BYACCT (reads with the stale XREF-ACCT-ID), GETCUSTDATA-BYCUST, and the customer-name/address STRINGs (COPAUS0C.cbl:757-779). Same shape in the ACCT and CUST NOTFND branches (COPAUS0C.cbl:882-895, :933-946).
- why: after a failed account lookup, CARD-XREF-RECORD / ACCOUNT-RECORD / CUSTOMER-RECORD still hold the previous request's data, so the re-sent screen renders the previous customer's name, address and phone next to the 'not found' message - wrong PII displayed to the viewer.

#### A-104 - D7 - severity: medium - ◐

- note: (scanner missed)
- source: authorization-processing.j1 (F11)
- anchor: `app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:231-237`
- what: the root-file READ error branch (and the child-file twin at PAUDBLOD.CBL:283-289) only DISPLAYs 'ERROR READING ...' - it neither sets the loop's end flag nor abends.
- why: a persistent READ error status (not '00'/'10') leaves the PERFORM UNTIL condition unchanged, so the loop re-READs the same failing record forever: a batch job that hangs on a bad input file instead of failing.

#### A-105 - D7 - severity: medium - ●

- source: statements.j1 (F07)
- anchor: `app/cbl/CBSTM03B.CBL:127-128`
- what: `EVALUATE LK-M03B-DD ... WHEN OTHER GO TO 9999-GOBACK` returns to the caller without setting `LK-M03B-RC`.
- why: every call site zeroes `WS-M03B-RC` before the CALL (11 sites, e.g. `app/cbl/CBSTM03A.CBL:349`, `:375`, `:399`), so an unrecognized DD name comes back as '00' = success with an untouched (space-filled) data area — a swallowed failure reported as success; latent today because CBSTM03A only passes the four handled names.

#### A-106 - D7 - severity: medium - ●

- source: statements.j1 (F08)
- anchor: `app/cbl/CBSTM03B.CBL:133-155` (same pattern at `:157-179`, `:181-204`, `:206-229`)
- what: each file's operation dispatch tests only OPEN/READ/CLOSE (TRNX, XREF) or OPEN/READ-K/CLOSE (CUST, ACCT); any other operation (e.g. READ-K on TRNXFILE, or the declared WRITE/REWRITE) matches no IF and falls through to the 1x00-EXIT paragraph.
- why: `1900-EXIT` then moves the file status of the *previous* operation into `LK-M03B-RC` — a READ-K on TRNXFILE after a successful open returns '00' with untouched (spaces) data: an unperformed operation silently reports a stale success status; latent for the current caller but a live contract hole in this reusable file-access subroutine.

#### A-107 - D7 - severity: low - ●

- source: user-administration.j1 (F06)
- anchor: `app/cbl/COUSR03C.cbl:329-336`
- what: the WHEN OTHER branch of DELETE-USER-SEC-FILE reports "Unable to Update User..." on the delete screen.
- why: contradictory message text on the error path of a DELETE (sibling branches say "has been deleted ..." / "User ID NOT found..."); the user-facing diagnostic names the wrong operation. Cosmetic but user-visible on any delete failure, so it stays a finding rather than a dismissal.

#### A-108 - D7 - severity: low - ●

- source: menu-navigation.j1 (F04)
- anchor: `app/cbl/COMEN01C.cbl:299-300`
- what: `WHEN OTHER CONTINUE` in BUILD-MENU-OPTIONS silently discards the formatted option text for any `WS-IDX` above 12; the map has only 12 slots (OPTN001-OPTN012).
- why: latent silent row loss — if `CDEMO-MENU-OPT-COUNT` were raised above 12, options 13+ would be computed but silently dropped from the display with no error. AS-IS the branch is dead (see F07), so no current effect.

#### A-109 - D7 - severity: low - ●

- source: card-management.j2 (F10)
- anchor: `app/cbl/COCRDLIC.cbl:1304-1318`, `app/cbl/COCRDLIC.cbl:1361-1369`
- what: both backward-browse EVALUATEs branch only WHEN NORMAL/DUPREC vs WHEN OTHER — the forward loop has a dedicated `DFHRESP(ENDFILE)` branch (`app/cbl/COCRDLIC.cbl:1233-1245`), the backward loop has none.
- why: paging up when the window extends past the file's first record raises ENDFILE, which is reported as `File Error: READ on CARDDAT returned RESP ...` instead of a graceful end-of-list message — the user sees a file error on a normal paging operation. Confirms D7 candidates COCRDLIC:1308 and :1361.

#### A-217 - D7 - severity: medium - ●

- source: critic round 1 (marker left by transaction-posting.j1)
- anchor: `app/cbl/CBTRN02C.cbl:554-559` (call site `app/cbl/CBTRN02C.cbl:440-442`; only reason readers `app/cbl/CBTRN02C.cbl:211`, `app/cbl/CBTRN02C.cbl:372`; per-record zeroing `app/cbl/CBTRN02C.cbl:208`)
- what: the account REWRITE's INVALID KEY handler sets validation reason 109, but no code consumes it after posting — `2000-POST-TRANSACTION` performs the TCATBAL update, the account REWRITE and the SYSTRAN write unconditionally, the only readers of the reason (:211, :372) run before posting or on the next record, and :208 zeroes it at each record's start.
- why: on an account-REWRITE failure the posting partially commits — TCATBAL updated, SYSTRAN transaction written, account master unchanged, reject count not incremented, no reject trailer — and the run ends normally (RETURN-CODE follows only WS-REJECT-COUNT, `app/cbl/CBTRN02C.cbl:229-231`). An error handler writing into a field nobody reads; the transaction-posting slice verified the marker real but disclaimed it to a D7 judge packet, and the unit carries no D7 candidates — without the critic the defect had no route into the catalog.

### D8 — Dead or contradictory logic

76 finding(s): 1 critical, 6 high, 13 medium, 56 low; manual class: hunted by reading, no scanner candidates exist.

#### A-110 - D8 - severity: critical - ●

- source: card-management.j1 (F11)
- anchor: `app/cbl/COCRDUPC.cbl:1464-1465`
- what: every save wipes the stored CVV: CARD-UPDATE-CVV-CD is sourced from `MOVE CCUP-NEW-CVV-CD TO CARD-CVV-CD-X / MOVE CARD-CVV-CD-N TO CARD-UPDATE-CVV-CD`, but CCUP-NEW-CVV-CD is never populated - there is no CVV field on map COCRDUP and 1100-RECEIVE-MAP never moves one - so it is always spaces after `INITIALIZE CCUP-NEW-DETAILS` (`app/cbl/COCRDUPC.cbl:586`).
- why: CARD-UPDATE-RECORD has exactly the CARD-RECORD layout (16+11+3+50+10+1+59 = 150, CVV at bytes 28-30), so the REWRITE replaces the record with a blank/invalid CVV on every successful F5 save; the original value is read into CCUP-OLD-CVV-CD (`app/cbl/COCRDUPC.cbl:1354`) only for the change comparison at 1503 and is never written back - permanent, silent loss of stored data.
- also reported by: card-management.j2 (F01) — same defect; adds that the trailing `FILLER X(59)` of CARD-UPDATE-RECORD is likewise rewritten as spaces (benign only while the layout tail is FILLER) and that the concurrency check at `app/cbl/COCRDUPC.cbl:1503-1508` compares the OLD CVV and passes before the rebuild wipes it.

#### A-111 - D8 - severity: high - ●

- source: card-management.j1 (F10)
- anchor: `app/cbl/COCRDUPC.cbl:1463`
- what: the update path fetches the card by card number only (the account-to-key move is commented out at `app/cbl/COCRDUPC.cbl:1379`), then writes the user-typed account id into the record: `MOVE CC-ACCT-ID-N TO CARD-UPDATE-ACCT-ID` (1463) is REWRITEen over the whole 150-byte record (`app/cbl/COCRDUPC.cbl:1477-1483`).
- why: on the direct-CCUP entry path the search fields are unprotected (`app/cbl/COCRDUPC.cbl:1201-1202`), so entering an account that does not match the card and pressing F5 silently persists the card's account association as the typed account; the 9300 concurrency check (`app/cbl/COCRDUPC.cbl:1498-1519`) does not compare account ids, so nothing catches it - wrong account-card linkage written to the database.

#### A-112 - D8 - severity: high - ●

- source: account-management.j1 (F09)
- anchor: `app/cbl/CBACT01C.cbl:236-238` (population paragraph `app/cbl/CBACT01C.cbl:215-240`; loop `app/cbl/CBACT01C.cbl:147-156`)
- what: `1300-POPUL-ACCT-RECORD` moves every `OUT-ACCT-*` field unconditionally except `OUT-ACCT-CURR-CYC-DEBIT`, which is assigned only inside `IF ACCT-CURR-CYC-DEBIT EQUAL TO ZERO` (to the constant 2525.00); `OUT-ACCT-REC` is never initialized per record.
- why: contradictory logic — there is no unconditional `MOVE ACCT-CURR-CYC-DEBIT TO OUT-ACCT-CURR-CYC-DEBIT` anywhere: for every account with a non-zero source debit the OUTFILE record carries the previous account's output value (or uninitialized content for the first record), and zero-debit accounts get the fabricated 2525.00 — systematically wrong financial data in the batch output. The real input value never reaches OUTFILE at all.
- also reported by: account-management.j2 (F10) — same defect; adds that the read loop initializes ARR-ARRAY-REC and VBRC-REC1 per record but never OUT-ACCT-REC.

#### A-113 - D8 - severity: high - ●

- source: account-management.j2 (F11)
- anchor: `app/cbl/COACTUPC.cbl:3936-3942` (unconsumed state produced here); consuming EVALUATE `app/cbl/COACTUPC.cbl:2606-2615`; success display `app/cbl/COACTUPC.cbl:2968-2969`
- what: 9600-WRITE-PROCESSING sets `COULD-NOT-LOCK-CUST-FOR-UPDATE` (88, line 3939) when the customer READ UPDATE fails, but no statement anywhere evaluates that condition (grep-verified: declaration 519, SET 3939, no consumer); the post-write EVALUATE in 2000-DECIDE-ACTION tests only COULD-NOT-LOCK-ACCT-FOR-UPDATE, LOCKED-BUT-UPDATE-FAILED and DATA-WAS-CHANGED-BEFORE-UPDATE, so the customer-lock failure falls into `WHEN OTHER` → `SET ACUP-CHANGES-OKAYED-AND-DONE`.
- why: state produced but never read: the screen then shows "Changes committed to database" (CONFIRM-UPDATE-SUCCESS, 2968-2969) although nothing was updated — the user is told a failed save succeeded, with the actual failure message overwritten by the success flow; wrong correctness result on a lock-contention edge.

#### A-114 - D8 - severity: high - ●

- source: authorization-processing.j1 (F12)
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:156`
- what: `IF PA-APPROVED-AUTH-CNT <= 0 AND PA-APPROVED-AUTH-CNT <= 0` tests the same operand twice; PA-DECLINED-AUTH-CNT is never examined.
- why: the second test was plainly meant to be the declined counter. As-is, the summary segment is DLETed (6000-DELETE-AUTH-SUMMARY) whenever the approved count reaches 0 even while non-expired declined authorizations remain under it - the delete then fails (parent with children) and the batch abends, or, when children happen to be gone, drops the summary early.

#### A-115 - D8 - severity: high - ●

- source: authorization-processing.j1 (F13)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:441-457`
- what: 5000-PROCESS-AUTH resets only WS-DECLINE-FLG ('A', line 441), WS-XREF-READ-FLG and WS-ACCT-MASTER-READ-FLG (445-446) per message; WS-PAUT-SMRY-SEG-FLG (declared with no VALUE at COPAUA0C.cbl:134) is set only inside 5500-READ-AUTH-SUMMRY (:629/:631), which is skipped when the card is not found in XREF.
- why: within one task (the loop processes up to 500 messages), an unknown-card message that follows a message which found a summary inherits the stale 'Y' flag and the previous account's PENDING-AUTH-SUMMARY: the decision at COPAUA0C.cbl:665-671 then approves or declines the unknown card against another account's credit data and sends that decision in the MQ reply (no DB write occurs - 8000 is skipped). The first message of a task instead depends on uninitialised storage for the same branch.

#### A-116 - D8 - severity: high - ◐

- source: authorization-processing.j1 (F14)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:810-822`
- what: PA-CASH-LIMIT is copied from the account record (line 811) but never read by the decision (6000-MAKE-DECISION uses only PA-CREDIT-LIMIT - PA-CREDIT-BALANCE, COPAUA0C.cbl:666-671); on every approved update `MOVE 0 TO PA-CASH-BALANCE` (line 818), and no code in the unit ever adds to PA-CASH-BALANCE (grep: only producers are the zeroing MOVE and the INITIALIZE at :802).
- why: cash-advance limits are never enforced - cash balance is structurally always zero, so the cash limit is display-only data on COPAUS0C (COPAUS0C.cbl:782-783, :794-795) while cash-type authorizations are approved against the general credit limit.

#### A-117 - D8 - severity: medium - ●

- source: user-administration.j1 (F14)
- anchor: `app/cbl/COUSR01C.cbl:90-103` (primary: EIBAID EVALUATE handles only DFHENTER/DFHPF3/DFHPF4)
- anchor: `app/bms/COUSR01.bms:159` (footer: 'ENTER=Add User  F3=Back  F4=Clear  F12=Exit')
- what: COUSR01C has no DFHPF12 handler while its own screen footer advertises F12=Exit.
- why: advertised function with no handler: pressing F12 falls into WHEN OTHER and produces "Invalid key..." instead of exiting — the operator must exit via F3 (Back). Contradiction between the map's documented keys and the program's key handling (the sibling screens COUSR02C/COUSR03C do implement DFHPF12 at `app/cbl/COUSR02C.cbl:124-126` and `app/cbl/COUSR03C.cbl:123-125`).

#### A-118 - D8 - severity: medium - ●

- source: card-management.j1 (F09)
- anchor: `app/cbl/COCRDSLC.cbl:736-750`
- what: 9100-GETCARD-BYACCTCARD reads CARDDAT keyed by card number alone - the `MOVE CC-ACCT-ID-N TO WS-CARD-RID-ACCT-ID` line is commented out (line 739) - and the fetched record's CARD-ACCT-ID is never compared with the requested account; 1200-SETUP-SCREEN-VARS then displays the user-typed CC-ACCT-ID, not the record's account (`app/cbl/COCRDSLC.cbl:462-471`).
- why: the account-card combination promised by the paragraph name is not enforced: typing any account number with a valid card number shows that card's details under the typed account, presenting an unvalidated pairing as a match.
- also reported by: card-management.j2 (F06) — same anchor; the validated 11-digit account edit is dead logic with respect to the read (2210-EDIT-ACCOUNT requires it, 9100-GETCARD-BYACCTCARD ignores it).

#### A-119 - D8 - severity: medium - ●

- source: transaction-inquiry.j1 (F10)
- anchor: `app/cbl/COTRN02C.cbl:471-495`
- what: PF5 (COPY-LAST-TRAN-DATA) unconditionally falls through into `PERFORM PROCESS-ENTER-KEY` at :495, so with CONFIRMI='Y' already typed, PF5 adds the new transaction in the same interaction.
- why: the key advertised as "F5=Copy Last Tran." (`app/bms/COTRN02.bms:301-302`) performs an INSERT of the copied data that the user has not yet reviewed (CONFIRMI evaluation at `app/cbl/COTRN02C.cbl:169-172`); with CONFIRMI empty the same fall-through ends in the error "Confirm to add this transaction..." instead of a clean copy confirmation.

#### A-120 - D8 - severity: medium - ●

- source: bill-payment.j1 (F05)
- anchor: `app/cbl/COBIL00C.cbl:193-194` (also `app/cbl/COBIL00C.cbl:562-566`; screen field `app/bms/COBIL00.bms:98-106`)
- what: The balance is moved to CURBALI OF COBIL0AI - the map's INPUT area (lines 194 and 564) - while CURBALO OF COBIL0AO (the OUTPUT area, sent by EXEC CICS SEND ... FROM(COBIL0AO), lines 295-301) is never populated anywhere in the program.
- why: The "Your current balance is:" field on the screen always shows blanks: the user is asked "Do you want to pay your balance now. Please confirm: Y/N" without ever seeing the amount (the confirm decision is made blind). Aggravating context: lines 193-194 still execute after the 'N' and WHEN OTHER branches set WS-ERR-FLG inside the same IF NOT ERR-FLG-ON block (169-195, no re-check) - no visible effect only because the target field is itself dead.

#### A-121 - D8 - severity: medium - ●

- source: customer-data-management.j1 (F01)
- anchor: `app/cbl/CBIMPORT.cbl:449-452` (also `app/cbl/CBIMPORT.cbl:31`, `app/cbl/CBIMPORT.cbl:167-171`)
- what: 3000-VALIDATE-IMPORT performs no validation at all — it unconditionally DISPLAYs "CBIMPORT: Import validation completed" and "CBIMPORT: No validation errors detected" and nothing else.
- why: contradicts the program header "Validate data integrity using checksums" (CBIMPORT.cbl:31) and the 0000-MAIN call site, which presents validation as a real step; imported records reach the target files unvalidated while the run claims none were detected. (D3-shaped stub, filed under D8 as a contradiction because D3 is outside this packet's classes.)

#### A-122 - D8 - severity: medium - ◐

- source: customer-data-management.j1 (F03)
- anchor: `app/cbl/CBEXPORT.cbl:65-69` (family: `app/cbl/CBIMPORT.cbl:37-41`; key defined in WS via `app/cbl/CBEXPORT.cbl:96` / `app/cbl/CBIMPORT.cbl:113`; FD records `app/cbl/CBEXPORT.cbl:89-92` / `app/cbl/CBIMPORT.cbl:76-79`)
- what: both SELECTs declare ORGANIZATION INDEXED with RECORD KEY IS EXPORT-SEQUENCE-NUM, but that item is defined only in working storage (COPY CVEXPORT) and is not a field of the FD records, which are plain PIC X(500).
- why: the 4-byte COMP key reaches the 500-byte record only because WRITE ... FROM / READ ... INTO copy the WS layout, placing the key at bytes 28-31; the key position is layout coincidence rather than declaration, and a rewrite must preserve that byte placement to match the existing KSDS.

#### A-123 - D8 - severity: medium - ●

- source: transaction-type-reference.j1 (F10)
- anchor: `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:230-233` (callers at `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:128`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:162`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:184`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:193`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:214`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:224`)
- what: `9999-ABEND` performs `DISPLAY`, `MOVE 4 TO RETURN-CODE` and `EXIT` - it never halts, abends or transfers control.
- why: every "abend" (invalid record type, SQL error, +100 no-row) returns into the driver loop and the batch keeps processing the remaining input records after a fatal error; only the final rc=4 signals that anything failed, and WS-RETURN-MSG retains just the last error.

#### A-124 - D8 - severity: medium - ◐

- source: authorization-processing.j1 (F15)
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:287-293`
- what: the expiry cleanup decrements PA-APPROVED-AUTH-CNT / PA-DECLINED-AUTH-CNT and the amounts in working storage only, and never issues a REPL for the summary segment; PA-CREDIT-BALANCE is not decremented at all.
- why: the decrements exist only for the (typo-broken, F12) delete decision; the persisted summary keeps the counters and credit balance of the deleted expired authorizations, and COPAUA0C.cbl:666-671 keeps computing available amount against phantom holds for as long as the summary survives. Whether the posting/matching flow later repairs the balance is outside this unit's sources.

#### A-125 - D8 - severity: medium - ◐

- source: authorization-processing.j1 (F16)
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:160-164`
- what: `IF WS-AUTH-SMRY-PROC-CNT > P-CHKP-FREQ` compares a PIC 9(8) counter against P-CHKP-FREQ, which is PIC X(05) (CBPAUP0C.cbl:101) - the relation is evaluated as alphanumeric; the same mismatch is at line 360 (`WS-NO-CHKP >= P-CHKP-DIS-FREQ`).
- why: with the in-code default `MOVE 5 TO P-CHKP-FREQ` (line 202) the field holds '5    ', and '000000NN' > '5    ' is false for every realistic counter value (first byte '0' < '5'), so the periodic checkpoint never fires - only the final CHKP at line 169 runs; a run that abends midway restarts from the previous run's position.

#### A-126 - D8 - severity: medium - ●

- source: authorization-processing.j1 (F17)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:436-441`
- what: PROCESS-PF7-KEY decrements CDEMO-CPVS-PAGE-NUM (line 366) and repositions to PREV-PG(N), but PROCESS-PAGE-FORWARD unconditionally re-increments the counter at WS-IDX = 2 (line 437-438) and overwrites PREV-PG(N) with the just-displayed page's first key (line 439-440).
- why: after any PF7, the page counter is one higher than the page shown and the history slot for the forward page is clobbered with the current page's key: subsequent PF7s re-display the same page instead of reaching the 'top of page' guard (line 380-384), and later backward navigation lands on the wrong (older) page. Paging state is only repaired by a fresh ENTER (GATHER-DETAILS resets PAGE-NUM at line 347).

#### A-127 - D8 - severity: medium - ●

- source: statements.j1 (F10)
- anchor: `app/cbl/CBSTM03A.CBL:748-754` (with `app/cbl/CBSTM03A.CBL:837-847`)
- what: the same TRNXFILE read is interpreted two contradictory ways: the first read after OPEN abends on status '10' and continues on '04' (`IF WS-M03B-RC = '00' OR '04'`), while the loop read abends on '04' (`WHEN OTHER`) and treats '10' as normal EOF (`WHEN '10' GO TO 8599-EXIT`).
- why: an empty transaction file abends the whole job as "ERROR READING TRNXFILE" instead of producing statements with no transactions, and an invalid-length record is silently accepted in position 1 but abends later positions — duplicate conditions with different outcomes on identical statuses.

#### A-128 - D8 - severity: medium - ◐

- source: _unassigned.j1 (F03)
- anchor: `app/cpy/CSUTLDPY.cpy:315` (contradiction `app/cpy/CSUTLDPY.cpy:323-328`)
- what: the LE-validation failure path `GO TO EDIT-DATE-LE-EXIT` (`:315`) lands in a paragraph whose next sentence after the no-op EXIT is `SET WS-EDIT-DATE-IS-VALID TO TRUE` (`:327`) — a date that just failed CEEDAYS validation (INPUT-ERROR set at `:301`, DAY/MONTH/YEAR flags NOT-OK at `:302-304`) is simultaneously flagged valid.
- why: the comment "If we got here all edits were cleared" (`:326`) is false on the failure GO TO path, which enters at the paragraph head and falls through the EXIT into the SET. Wrong validation result whenever the paragraphs are performed component-wise; whether any caller does so is not determinable here (`CSUTLDTR` and the callers' working storage are absent), and under the whole-range contract the path is dead per F02 — hence ◐, medium.

#### A-129 - D8 - severity: medium - ●

- source: _unassigned.j1 (F04)
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:572,594,617-618` and `app/app-vsam-mq/cbl/CODATE01.cbl:476,498,521-522` (victim `app/app-vsam-mq/cbl/COACCT01.cbl:540-548`, `app/app-vsam-mq/cbl/CODATE01.cbl:444-452`)
- what: every MQCLOSE error branch PERFORMs 8000-TERMINATION — but 8000-TERMINATION is the paragraph that PERFORMs the close paragraphs, gated on the `*-QUEUE-OPEN` flags, and those flags are SET TRUE on open (`COACCT01:245,279,314`; `CODATE01:194,228,263`) and never reset to FALSE anywhere (verified: no `SET ... TO FALSE` exists in either program).
- why: on any MQCLOSE failure, 8000-TERMINATION re-enters the still-flagged-open close in an unbounded recursion (5200's branch adds a further 9000-ERROR MQPUT to the error queue that just failed to close) until the CICS task abends. Error path only — the in-flight message is backed out by the abend, so no data loss — but the task never shuts down cleanly.

#### A-130 - D8 - severity: low - ●

- source: authentication-and-session.j1 (F08)
- anchor: `app/cpy/COTTL01Y.cpy:23-24` (also `app/cbl/COSGN00C.cbl:88-90`, `app/cpy/CSMSG01Y.cpy:18-19`)
- what: `CCDA-THANK-YOU PIC X(40) VALUE 'Thank you for using CCDA application... '` is defined in `COTTL01Y` but referenced nowhere; the PF3 exit path uses `CCDA-MSG-THANK-YOU` from `CSMSG01Y` instead.
- why: dead data — two near-duplicate thank-you literals with the `COTTL01Y` one orphaned; rewrite parity: the screen shows the `CSMSG01Y` string. (Excavation marker.)

#### A-131 - D8 - severity: low - ●

- source: authentication-and-session.j1 (F09)
- anchor: `app/cbl/COSGN00C.cbl:43-44` (also `app/cbl/COSGN00C.cbl:110-115`, `app/cbl/COSGN00C.cbl:211-219`)
- what: `WS-REAS-CD` (RESP2) is declared and written by both the `RECEIVE MAP` and the `READ USRSEC` commands but read by no statement.
- why: flag set but never read — dead data; the RESP2 diagnostic is discarded, pairing with F04 (the RESP it accompanies is the one never tested).

#### A-132 - D8 - severity: low - ●

- source: user-administration.j1 (F15)
- anchor: `app/cbl/COUSR00C.cbl:52` (`WS-REC-COUNT`)
- anchor: `app/cbl/COUSR00C.cbl:54` (`WS-PAGE-NUM`)
- anchor: `app/cbl/COUSR00C.cbl:56-64` (`WS-USER-DATA` / `USER-REC OCCURS 10 TIMES` and subfields)
- what: WS-REC-COUNT, WS-PAGE-NUM, and the whole WS-USER-DATA/USER-REC array (USER-SEL/USER-ID/USER-NAME/USER-TYPE) are declared and never referenced.
- why: dead storage (grep-verified: only the declarations exist); the live pagination state is CDEMO-CU00-PAGE-NUM and the map fields — POPULATE-USER-DATA/INITIALIZE-USER-DATA write the map rows directly, never the array.

#### A-133 - D8 - severity: low - ●

- source: user-administration.j1 (F16)
- anchor: `app/cbl/COADM01C.cbl:39`
- what: `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '` is declared and never referenced — COADM01C performs no file access at all.
- why: dead storage whose name promises a security-file lookup that never happens: the admin menu never consults USRSEC for the signed-on user's type (same pattern as menu-navigation F10 for COMEN01C), which is what makes the missing role check (F10) total rather than partial.

#### A-134 - D8 - severity: low - ●

- source: user-administration.j1 (F17)
- anchor: `app/cbl/COUSR03C.cbl:45-47` (`WS-USR-MODIFIED` + 88s)
- anchor: `app/cbl/COUSR03C.cbl:85` (`SET USR-MODIFIED-NO TO TRUE`, its only write)
- what: WS-USR-MODIFIED and its 88s are declared and set to NO at MAIN-PARA, then never read and never set YES — the delete flow (READ then DELETE) contains no modified-detection logic at all.
- why: dead flag carried over from COUSR02C (where the twin flag is live at `app/cbl/COUSR02C.cbl:215-243`); copy-paste residue with no functional effect.

#### A-135 - D8 - severity: low - ●

- source: user-administration.j1 (F18)
- anchor: `app/cbl/COUSR02C.cbl:111-119` (primary: PF3 performs UPDATE-USER-INFO then XCTLs with no ERR-FLG check)
- anchor: `app/cbl/COUSR02C.cbl:179-213` (UPDATE-USER-INFO's validation branches set the flag and send)
- what: the PF3 branch performs UPDATE-USER-INFO and then unconditionally XCTLs back to the menu without checking WS-ERR-FLG, although a failed validation inside UPDATE-USER-INFO has already set the flag and sent an error screen.
- why: flag set but its result ignored on the exit path: a rejected save (e.g. a blanked field) flashes the validation message and immediately lands on the admin menu (which sends with ERASE, `app/cbl/COADM01C.cbl:182-187`), so the user never learns why the save was rejected and the pending changes are silently dropped.

#### A-136 - D8 - severity: low - ●

- source: menu-navigation.j1 (F09)
- anchor: `app/cbl/COMEN01C.cbl:179-180`
- what: `MOVE WS-PGMNAME TO CDEMO-FROM-PROGRAM` appears twice in immediate succession in the WHEN OTHER dispatch branch; the second statement is a no-op duplicate of the first.
- why: dead duplicate logic — harmless as-is (the value is identical), a copy-paste artifact with no functional effect.

#### A-137 - D8 - severity: low - ●

- source: menu-navigation.j1 (F10)
- anchor: `app/cbl/COMEN01C.cbl:39`
- what: `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '` is declared and never referenced again — no `EXEC CICS READ`/`INQUIRE FILE` or any other use of the name exists in the program.
- why: dead storage whose name promises a security-file lookup that never happens; the menu never consults USRSEC for the user's type, which feeds the authorization assessment in F12.

#### A-138 - D8 - severity: low - ◐

- source: menu-navigation.j1 (F11)
- anchor: `app/cbl/COMEN01C.cbl:82-84`
- anchor: `app/cbl/COMEN01C.cbl:196-203`
- what: the EIBCALEN=0 path moves 'COSGN00C' into `CDEMO-FROM-PROGRAM` but then XCTLs via RETURN-TO-SIGNON-SCREEN to `CDEMO-TO-PROGRAM`, which it never set on this path; dispatch only lands on signon because :198-200 defaults `CDEMO-TO-PROGRAM` when it is LOW-VALUES or SPACES.
- why: apparent FROM/TO field asymmetry masked by the fallback — net behavior is correct in every reachable state (this program only ever stores 'COSGN00C' or blanks in TO-PROGRAM), so the inconsistency is latent rather than an active fault; intent inferred, hence ◐.

#### A-139 - D8 - severity: low - ●

- source: card-management.j1 (F07)
- anchor: `app/cbl/COCRDLIC.cbl:790`, `app/cbl/COCRDUPC.cbl:1101-1102`, `app/cbl/COCRDUPC.cbl:1519`, `app/cbl/COCRDUPC.cbl:1530`
- what: four editing artifacts: a lone `I` token in 1250-SETUP-ARRAY-ATTRIBS (no verb, not a continuation line); `MOVE LOW-VALUES TO CRDNAMEO ... CRDNAMEO` naming the same field twice in one statement; `END-IF EXIT` - a stray EXIT appended after END-IF in 9300-CHECK-CHANGE-IN-REC; and stray `340000` digits in the ignored sequence-number area (column 73+).
- why: dead/contradictory source text with no functional intent; the first three are accepted or tolerated by Enterprise COBOL at most with diagnostics (compiler tolerance inferred, not verifiable from sources), the fourth is invisible to the compiler - flagged for bug-for-bug parity of the source text.

#### A-140 - D8 - severity: low - ●

- source: card-management.j1 (F08)
- anchor: `app/cbl/COCRDLIC.cbl:1142`, `app/cbl/COCRDLIC.cbl:1288`, `app/cbl/COCRDLIC.cbl:645-652`, `app/cbl/COCRDSLC.cbl:430-437`, `app/cbl/COCRDUPC.cbl:1055-1062`
- what: `SET MORE-RECORDS-TO-READ TO TRUE` is executed before both browse loops but the flag is never evaluated - both loops test READ-LOOP-EXIT only; and in all three programs `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA` appears twice back-to-back in the same screen-init paragraph, the second store being redundant.
- why: flag set but never read plus duplicate dead stores - contradictory leftover state logic with no runtime effect.

#### A-141 - D8 - severity: low - ◐

- source: card-management.j2 (F13)
- anchor: `app/cbl/COCRDLIC.cbl:789-791`
- what: a lone token `I` sits on its own line between `MOVE DFHBMPRO TO CRDSEL4A OF CCRDLIAI` and `ELSE` (verified byte-exact with od).
- why: depending on how the compiler parses it, it either gives the MOVE a second receiver `I` — clobbering the S9(4) COMP subscript variable with an attribute byte — or fails to compile; the effect is not determinable from source alone (presence of the stray token itself is ●), hence ◐.

#### A-142 - D8 - severity: low - ●

- source: account-management.j1 (F10); merged with account-management.j2 (F09, adjudicated — see why).
- anchor: `app/cbl/COACTUPC.cbl:2234-2244` (bugged conjunct `app/cbl/COACTUPC.cbl:2238-2239`; normalizing producers `app/cbl/COACTUPC.cbl:1357-1362`, `app/cbl/COACTUPC.cbl:1378-1397`)
- what: the phone "not supplied" test's third conjunct reads `(WS-EDIT-US-PHONE-NUMA EQUAL SPACES OR WS-EDIT-US-PHONE-NUMC EQUAL LOW-VALUES)` — it re-tests NUMA against SPACES instead of NUMC (copy-paste); NUMC is never tested against SPACES.
- why: contradictory/duplicated operand, but latent: every screen phone part that is `'*'` or SPACES is normalized to LOW-VALUES before reaching WS-EDIT-US-PHONE-NUM (`:1357-1397`), so no part can hold SPACES at the test — a fully blank phone passes as "not supplied" (intended) and a line-number-only phone is rejected as invalid (intended). The mis-written conjunct would misfire only if a future caller passed SPACES-filled parts. Adjudicated against account-management.j2 F09, which judged the same conjunct medium/active: its trigger scenarios (NUMA=SPACES with line content accepted as blank; NUMC=SPACES rejected) are unreachable given the producer normalizations, verified by direct read of `app/cbl/COACTUPC.cbl:1355-1400`.

#### A-143 - D8 - severity: low - ●

- source: account-management.j1 (F11); merged with account-management.j2 (F12).
- anchor: `app/cbl/COACTVWC.cbl:408-413` (duplicate paragraph), `app/cbl/COACTVWC.cbl:53` and `app/cbl/COACTVWC.cbl:57` (INPUT-PENDING on two flags), `app/cbl/COACTUPC.cbl:497-498` and `app/cbl/COACTUPC.cbl:513-514` (DID-NOT-FIND-ACCT-IN-CARDXREF declared twice), `app/cbl/COACTUPC.cbl:174`, `app/cbl/COACTVWC.cbl:841` and `app/cbl/COACTVWC.cbl:860` (FLG-CUSTFILTER-NOT-OK set, never tested), `app/cbl/COACTUPC.cbl:159` (WS-CURR-DATE)
- what: dead/duplicate declarations and flags set but never read: paragraph `0000-MAIN-EXIT` appears twice in a row in COACTVWC (second copy unreachable, duplicate paragraph name); 88 `INPUT-PENDING` is declared on both `WS-INPUT-FLAG` and `WS-PFK-FLAG` in COACTVWC and once in COACTUPC — referenced nowhere (grep-verified); 88 `DID-NOT-FIND-ACCT-IN-CARDXREF` is declared twice on WS-RETURN-MSG in COACTUPC with two different values ('...account card xref file' at 497 vs '...cards database' at 513), zero procedure references; `FLG-CUSTFILTER-NOT-OK` is SET in both programs' WHEN OTHER/NOTFND branches but no statement ever tests it; `WS-CURR-DATE PIC X(21)` in COACTUPC has zero procedure references.
- why: dead logic with duplicate-name hazards (the doubled 88/paragraph names are at minimum a compiler ambiguity); a rewrite must decide which declarations survive and can drop the never-read flag sets.

#### A-144 - D8 - severity: low - ●

- source: account-management.j1 (F12)
- anchor: `app/cbl/COACTVWC.cbl:546-552`
- what: the cursor-position `EVALUATE TRUE` in `1300-SETUP-SCREEN-ATTRS` gives `WHEN FLG-ACCTFILTER-NOT-OK / WHEN FLG-ACCTFILTER-BLANK` and `WHEN OTHER` the identical body — `MOVE -1 TO ACCTSIDL`.
- why: all branches identical: the discriminating conditions are dead and the EVALUATE is behaviorally a single unconditional MOVE; cosmetic contradiction only (cursor always lands on the account-id field, as intended).
- also reported by: account-management.j2 (F14, identical).

#### A-145 - D8 - severity: low - ●

- source: account-management.j2 (F13)
- anchor: `app/cbl/COACTUPC.cbl:361-369`
- what: WS-EDIT-DATE-X (X(10)) with its dash-positioned parts REDEFINES (362-367) and a `PIC 9(10)` numeric REDEFINES (368-369) is never referenced in the procedure division (grep-verified: only the declaration exists).
- why: dead working-storage; the numeric view is additionally contradictory (a 'YYYY-MM-DD' string redefined as 9(10) is nonnumeric whenever the dashes are present). No runtime effect — dates flow through WS-EDIT-DATE-CCYYMMDD (CSUTLDWY) instead.

#### A-146 - D8 - severity: low - ●

- source: interest-calculation.j1 (F08)
- anchor: `app/cbl/CBACT04C.cbl:192` (decl `app/cbl/CBACT04C.cbl:172`)
- what: `WS-RECORD-COUNT` is incremented per record but never read anywhere in the program (all references traced: single writer `:192`, no reader).
- why: dead counter - the record count is accumulated and then discarded at `GOBACK`; classic flag-set-never-read.

#### A-147 - D8 - severity: low - ●

- source: interest-calculation.j1 (F09)
- anchor: `app/cbl/CBACT04C.cbl:281` (opens `app/cbl/CBACT04C.cbl:272`)
- what: `0200-DISCGRP-OPEN`'s failure message says `ERROR OPENING DALY REJECTS FILE` although the paragraph opens the disclosure-group file `DISCGRP`.
- why: the diagnostic names a different program's file (copy-paste), so an operator debugging an open failure is sent to the wrong dataset - contradictory logic between message and action.

#### A-148 - D8 - severity: low - ●

- source: interest-calculation.j1 (F10)
- anchor: `app/cbl/CBACT04C.cbl:84-92` (`app/cbl/CBACT04C.cbl:87`, `app/cbl/CBACT04C.cbl:92`)
- what: field name `FD-ACCT-DATA` is declared twice with different lengths and roles - `PIC X(289)` inside `FD-ACCTFILE-REC` and `PIC X(334)` inside `FD-TRANFILE-REC`.
- why: legal only through qualification and never referenced by name here, but the duplicate name with two layouts is a maintenance trap: an unqualified use or a copy-paste between the two FDs corrupts record layouts silently.

#### A-149 - D8 - severity: low - ●

- source: transaction-posting.j1 (F07)
- anchor: `app/cbl/CBTRN01C.cbl:372-373`
- what: `9000-DALYTRAN-CLOSE`'s error branch displays `ERROR CLOSING CUSTOMER FILE` and moves `CUSTFILE-STATUS` to `IO-STATUS`, though the paragraph closes `DALYTRAN-FILE` (:363).
- why: a DALYTRAN close failure reports the wrong message and the wrong status (`CUSTFILE-STATUS` is still '00' — `CUSTOMER-FILE` is only closed later at :381). The abend decision itself is driven by `DALYTRAN-STATUS` (:364), so the run still terminates, with wrong diagnostics.

#### A-150 - D8 - severity: low - ●

- source: transaction-posting.j1 (F08)
- anchor: `app/cbl/CBTRN02C.cbl:648-651`
- what: `9300-DALYREJS-CLOSE`'s error branch moves `XREFFILE-STATUS` (not `DALYREJS-STATUS`) into `IO-STATUS`.
- why: a DALYREJS close failure displays the XREF status, which reads '00' after the successful XREF close at :621-633; the message text is right but the reported status is wrong; the abend still fires off `DALYREJS-STATUS` (:640).

#### A-151 - D8 - severity: low - ●

- source: transaction-posting.j1 (F09)
- anchor: `app/cbl/CBTRN02C.cbl:407-420`
- what: the overlimit (102) and expiry (103) tests are sequential IFs, not ELSE-chained.
- why: a transaction failing both tests ends with reason 103 and its description — the 102 reason set at :410 is overwritten; the reject trailer records only the last failure. The transaction is still rejected, so the impact is diagnostic fidelity of the reject file.

#### A-152 - D8 - severity: low - ●

- source: transaction-posting.j1 (F10)
- anchor: `app/jcl/DALYREJS.jcl:18-28`
- what: the step banner reads `DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS` (typo verbatim) while `STEP05` defines the rejects GDG (`DEFINE GENERATIONDATAGROUP`, :24-28).
- why: stale copy-paste documentation contradicts the step body; an operator following the banner would expect the transaction master to have been deleted by this job.

#### A-153 - D8 - severity: low - ●

- source: transaction-posting.j1 (F11)
- anchor: `app/cbl/CBTRN02C.cbl:206` (with `app/cbl/CBTRN02C.cbl:211-216`, `app/cbl/CBTRN02C.cbl:227-228`)
- what: `WS-TRANSACTION-COUNT` is incremented for every record read, before validation.
- why: the end-of-run display `TRANSACTIONS PROCESSED :` therefore includes rejected records (count = posted + rejected), contradicting its label next to `TRANSACTIONS REJECTED`. No decision consumes the counter (`RETURN-CODE` uses `WS-REJECT-COUNT`, :229), so the impact is log semantics only. Noticed beyond the scanner (recall floor).

#### A-154 - D8 - severity: low - ●

- source: transaction-inquiry.j1 (F08)
- anchor: `app/cbl/COTRN00C.cbl:52` (family, 7 members: also `app/cbl/COTRN00C.cbl:54`, `app/cbl/COTRN01C.cbl:45-47`, `app/cbl/COTRN01C.cbl:50`, `app/cbl/COTRN02C.cbl:49-51`, `app/cbl/COTRN02C.cbl:53`, `app/cbl/COTRN02C.cbl:54`)
- what: never-read working storage: `WS-REC-COUNT` and `WS-PAGE-NUM` in COTRN00C (declared, zero uses), `WS-USR-MODIFIED`+88s in COTRN01C (set `USR-MODIFIED-NO` at `app/cbl/COTRN01C.cbl:89`, never tested) and in COTRN02C (set at `app/cbl/COTRN02C.cbl:110`, never tested), `WS-TRAN-DATE` in COTRN01C, and `WS-TRAN-AMT`/`WS-TRAN-DATE` in COTRN02C (only the `-N`/`-E` variants are used).
- why: flags set but never read — dead state (rg-verified). The `CDEMO-CT01/CT02-INFO` blocks are commarea overlays carrying COTRN00C's pagination state and are not dead.

#### A-155 - D8 - severity: low - ●

- source: transaction-inquiry.j1 (F09)
- anchor: `app/cbl/COTRN00C.cbl:361-367`
- what: two constant-true conditions in PROCESS-PAGE-BACKWARD: `IF NEXT-PAGE-YES` (its only caller, PF7-KEY, sets it at `app/cbl/COTRN00C.cbl:242` immediately before the PERFORM) and the conjunct `CDEMO-CT00-PAGE-NUM > 1` (PF7-KEY only calls backward when page-num > 1, `app/cbl/COTRN00C.cbl:245`).
- why: redundant guards with no behavioral effect in the normal path, but they make the ELSE at :365-367 reachable only via EOF or a read error after the extra READPREV — and on an unexpected READPREV error (ERR-FLG set at `app/cbl/COTRN00C.cbl:680-686`) the page counter is silently reset to 1 while the screen still shows the previous page's records.

#### A-156 - D8 - severity: low - ●

- source: transaction-inquiry.j1 (F12)
- anchor: `app/cbl/COTRN02C.cbl:237-249`
- what: `IF ERR-FLG-ON` in VALIDATE-INPUT-DATA-FIELDS is dead, and `IF NOT ERR-FLG-ON` at `app/cbl/COTRN02C.cbl:480` is always true.
- why: every WS-ERR-FLG='Y' writer in the program pairs the flag with `PERFORM SEND-TRNADD-SCREEN`, whose body ends in `EXEC CICS RETURN` (`app/cbl/COTRN02C.cbl:530-534`) — the task ends, so control never returns past a validation error and the flag can never be ON where it is tested; the whole MOVE SPACES block at :238-248 is dead code.

#### A-157 - D8 - severity: low - ●

- source: transaction-inquiry.j1 (F13)
- anchor: `app/cbl/COTRN01C.cbl:269-278`
- what: the inquiry program reads the TRANSACT record with `READ ... UPDATE` but never REWRITEs, DELETEs, or UNLOCKs it.
- why: a pure view acquires an exclusive VSAM record lock for the life of the task (until the RETURN at `app/cbl/COTRN01C.cbl:136-139`, including the XCTL chain on PF3), delaying any concurrent update of that same transaction — update authority is claimed and never used; contradictory logic in a read-only flow.

#### A-158 - D8 - severity: low - ●

- source: bill-payment.j1 (F06)
- anchor: `app/cbl/COBIL00C.cbl:48-58` (state set at `app/cbl/COBIL00C.cbl:102`)
- what: WS-USR-MODIFIED (88-levels USR-MODIFIED-YES/NO) is SET USR-MODIFIED-NO once at MAIN-PARA and never tested or set again; WS-TRAN-DATE (PIC X(08) VALUE '00/00/00') is declared and never referenced at all.
- why: Dead working-storage state - grep over the file shows no other reference for either item; the flag has no reader and the date no producer or consumer.

#### A-159 - D8 - severity: low - ●

- source: bill-payment.j1 (F07)
- anchor: `app/cbl/COBIL00C.cbl:198-199`
- what: The nothing-to-pay guard includes `ACTIDINI OF COBIL0AI NOT = SPACES AND LOW-VALUES`, but an empty Acct ID was already rejected at 159-164, which sets ERR-FLG-ON and thereby skips this block via the IF NOT ERR-FLG-ON at 197.
- why: The conjunct is always true at this point - a dead condition that misleads the reader into thinking an empty ID can reach the balance check.

#### A-160 - D8 - severity: low - ●

- source: customer-data-management.j1 (F06)
- anchor: `app/cbl/CBCUS01C.cbl:74-81` (duplicate DISPLAY at `app/cbl/CBCUS01C.cbl:92-96`)
- what: every customer record is DISPLAYed twice per run — once inside 1000-CUSTFILE-GET-NEXT on a successful READ (line 96) and again by the main loop (line 78).
- why: duplicated output logic; additionally the loop guard `IF END-OF-FILE = 'N'` (line 75) is always true inside `PERFORM UNTIL END-OF-FILE = 'Y'` (the flag only ever holds 'N'/'Y'), a redundant condition wrapped around the duplication.

#### A-161 - D8 - severity: low - ●

- source: customer-data-management.j1 (F07)
- anchor: `app/cbl/CBEXPORT.cbl:132-135` (population at `app/cbl/CBEXPORT.cbl:176`; use at `app/cbl/CBEXPORT.cbl:190-194`)
- what: WS-CURR-HUNDREDTH is populated by ACCEPT ... FROM TIME but never read; the formatted timestamp hardcodes the hundredths as '.00'.
- why: flag-set-but-never-read; the "26-character timestamp" built at line 191 actually holds 22 characters plus 4 STRING pad spaces in EXPORT-TIMESTAMP PIC X(26) (and in every exported record, e.g. CBEXPORT.cbl:275).

#### A-162 - D8 - severity: low - ◐

- source: customer-data-management.j1 (F08)
- anchor: `app/cbl/CBCUS01C.cbl:161-173`
- what: in Z-DISPLAY-IO-STATUS the '9x' branch moves the status character IO-STAT2 into the right byte of TWO-BYTES-BINARY, so IO-STATUS-0403 receives the EBCDIC code point (0xFn = 240+n) instead of the digit n.
- why: a VSAM file status '9n' is displayed as "FILE STATUS IS: NNNN9(240+n)" (e.g. status '95' shows as '9245'), so the diagnostic misreports the VSAM reason code; a rewrite must reproduce this AS-IS output for parity.

#### A-163 - D8 - severity: low - ●

- source: transaction-type-reference.j1 (F11)
- anchor: `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1645-1646`
- what: the -532 (referential-integrity) delete error STRING lists `SQLERRM OF SQLCA` twice in a row.
- why: duplicate operand produces a doubled, garbled message in `WS-RETURN-MSG` on the "delete associated child records first" path.

#### A-164 - D8 - severity: low - ●

- source: transaction-type-reference.j1 (F12)
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:721-727`
- what: the main EVALUATE contains an empty `WHEN CCARD-AID-PFK07 AND CA-FIRST-PAGE` immediately followed by a second WHEN with the identical condition and the real body.
- why: redundant duplicate branch - the first WHEN is dead (subsumed by the second); cosmetic, but it obscures the page-up-on-first-page logic.

#### A-165 - D8 - severity: low - ●

- source: transaction-type-reference.j1 (F13)
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:320-322` (SETs at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1620` and `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1739`)
- what: `MORE-RECORDS-TO-READ` is SET to TRUE before both page loops but no statement ever tests it - both loops are `PERFORM UNTIL READ-LOOP-EXIT` only.
- why: flag set but never read; leftover from a different loop-control scheme.

#### A-166 - D8 - severity: low - ●

- source: transaction-type-reference.j1 (F14)
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:854-868`
- what: the F10-after-update arm is the only arm of the main EVALUATE without a `GO TO COMMON-RETURN` - execution falls out of `END-EVALUATE` into the trailing `IF INPUT-ERROR` block at `COTRTLIC.cbl:882-896`.
- why: after a -911 deadlock, `9200-UPDATE-RECORD` sets `INPUT-ERROR` (`COTRTLIC.cbl:1872`), so this path copies the stale (space) `WS-RETURN-MSG` to `CCARD-ERROR-MSG`, whereas the sibling F10-delete arm (`COTRTLIC.cbl:810-834`) exits cleanly; inconsistent flow control.

#### A-167 - D8 - severity: low - ●

- source: authorization-processing.j1 (F18)
- anchor: `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:75-77`
- what: WK-CHKPT-ID-CTR (PIC 9(04) VALUE ZEROES) is never incremented anywhere in the program; every EXEC DLI CHKP (line 355) uses the constant ID 'RMAD' + '0000'.
- why: all checkpoints of a run share the same checkpoint identifier, so a restart cannot select a meaningful position even if the checkpoints fired (they do not - see F16).

#### A-168 - D8 - severity: low - ◐

- source: authorization-processing.j1 (F19)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:95`
- what: WS-IMS-PSB-SCHD-FLG is declared PIC X(1) with no VALUE clause; the first `IF IMS-PSB-SCHD` test reads uninitialised storage (COPAUA0C.cbl:943; same declaration pattern at COPAUS0C.cbl:88 and COPAUS1C.cbl:89).
- why: before any SCHEDULE-PSB runs, the TERM/SYNCPOINT gate in the send/terminate paths is decided by whatever the task's storage happens to contain - a stale 'Y' from task-reuse issues a DLI TERM for a PSB that was never scheduled, and fresh storage silently skips the syncpoint.

#### A-169 - D8 - severity: low - ●

- source: authorization-processing.j1 (F20)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:801-808`
- what: PA-AUTH-STATUS and PA-ACCOUNT-STATUS (CIPAUSMY.cpy:21-22) are never written by any program in the unit (grep: no reference outside the copybook); the new-summary path uses `INITIALIZE ... REPLACING NUMERIC DATA BY ZERO` (line 802-803), which leaves alphanumeric items unchanged.
- why: summary segments inserted by COPAUA0C persist whatever stale bytes the PENDING-AUTH-SUMMARY buffer held; PA-ACCOUNT-STATUS (OCCURS 5, 10 bytes) is dead data in the database, and the summary screen's 'Acct Status' map field (ACCSTAT, COPAU00.bms:114) is never populated from it.

#### A-170 - D8 - severity: low - ●

- source: authorization-processing.j1 (F21)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:52-54`
- what: WS-ERR-FLG with 88s ERR-FLG-ON and ERR-FLG-OF (typo for OFF) and WS-LENGTH (line 34) are declared and never referenced in the procedure division.
- why: dead declarations; the typo'd 88 name shows the block was copied and abandoned rather than verified.

#### A-171 - D8 - severity: low - ●

- source: authorization-processing.j1 (F22)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:523`
- what: `DISPLAY 'RPT DT: ' PA-FRAUD-RPT-DATE` executes on every fraud REPL in the production path (UPDATE-AUTH-DETAILS).
- why: a debug statement left in the online program - it writes to the CICS default transient destination on each fraud update and reveals the developer was inspecting exactly the report-date field (which COPAUS2C stamps via the linkage commarea, COPAUS2C.cbl:101).

#### A-172 - D8 - severity: low - ●

- source: statements.j1 (F11)
- anchor: `app/cbl/CBSTM03A.CBL:78-79` (with `app/cbl/CBSTM03B.CBL:107-108`)
- what: condition names `M03B-WRITE VALUE 'W'` and `M03B-REWRITE VALUE 'Z'` are declared in both programs but are never SET by any caller and have no branch in CBSTM03B's dispatch.
- why: dead contract declarations — operation flags with no producer and no handler; combined with the fallthrough of F08 they are a promised-but-absent capability, not a live defect.

#### A-173 - D8 - severity: low - ●

- source: reporting.j1 (F09)
- anchor: `app/cbl/CORPT00C.cbl:40,44-46,56,77-78`
- what: `WS-TRANSACT-FILE`, `WS-TRANSACT-EOF` (with 88 `TRANSACT-EOF`), `WS-REC-COUNT`, `WS-TRAN-AMT` and `WS-TRAN-DATE` are declared in working storage and never referenced anywhere in the program.
- why: copy-paste leftovers from the COTRN00C-style transaction screens; flags/fields with no reader — dead working-storage.

#### A-174 - D8 - severity: low - ●

- source: reporting.j1 (F10)
- anchor: `app/cpy/CVTRA07Y.cpy:4-13` (written at `app/cbl/CBTRN03C.cbl:325-326`)
- what: the report name header is hardcoded `'DALYREPT'` / `'Daily Transaction Report'` and is emitted identically for the Monthly, Yearly and Custom ranges; only the `Date Range:` line (`REPT-START-DATE`/`REPT-END-DATE`, `app/cbl/CBTRN03C.cbl:277-278`) is dynamic.
- why: every report produced by this pipeline is titled "Daily" regardless of the range printed below it — the title contradicts the report's own content (output-only defect).

#### A-175 - D8 - severity: low - ●

- source: reporting.j1 (F11)
- anchor: `app/cbl/CBTRN03C.cbl:170-171`
- what: the guard `IF END-OF-FILE = 'N'` at the top of the loop body is always true — the enclosing `PERFORM UNTIL END-OF-FILE = 'Y'` already guarantees it on every entry into the body (`END-OF-FILE` only takes values 'N'/'Y').
- why: redundant invariant re-check with no ELSE; harmless, but it misleads a parity read of the loop structure.

#### A-176 - D8 - severity: low - ●

- source: batch-orchestration.j1 (F02)
- anchor: `app/cpy/CSUTLDWY.cpy:33-34`
- what: `88 WS-VALID-FEB-DAY VALUES 1 THROUGH 28` is defined but never referenced anywhere in
  the corpus.
- why: grep across `app/` finds only the definition. February 29 is instead handled live via
  `IF WS-FEBRUARY AND WS-DAY-29` [app/cpy/CSUTLDPY.cpy:243-244] with a correct Gregorian
  divisibility test (divide by 400 when the year within century is 00, else by 4;
  [app/cpy/CSUTLDPY.cpy:245-256]) — so this is dead logic, not a leap-day loss. Had it been
  referenced as the sole February check, it would have been a D5 leap-day rejection; as-is it is
  an unreferenced condition name.

#### A-177 - D8 - severity: low - ●

- source: batch-orchestration.j1 (F03)
- anchor: `app/cpy/CSUTLDWY.cpy:44-57`
- what: The ten condition names on `WS-EDIT-DATE-FLGS` — `WS-EDIT-DATE-IS-INVALID` (line 45)
  and the nine `FLG-YEAR-*`/`FLG-MONTH-*`/`FLG-DAY-*` 88s (lines 47-57) — are only ever SET,
  never evaluated as conditions.
- why: every corpus reference is a `SET ... TO TRUE` in the procedure copybook
  [app/cpy/CSUTLDPY.cpy:19,27,33,50,75,86,92,97,115,132,143,152,157,176,191,203,216-217,231-232,260-262,302-304,319,357-359];
  no `IF`/branch in the corpus tests any of these names. Only the raw flag bytes matter, through
  the group-level `88 WS-EDIT-DATE-IS-VALID VALUE LOW-VALUES` [app/cpy/CSUTLDWY.cpy:44] tested at
  [app/cpy/CSUTLDPY.cpy:274] — the named conditions are dead logic a rewrite need not reproduce
  as testable branches.

#### A-178 - D8 - severity: low - ●

- source: batch-orchestration.j1 (F04)
- anchor: `app/cpy/CSUTLDWY.cpy:44-45`
- what: The two group-level 88s on `WS-EDIT-DATE-FLGS` partition only two of the flag state
  space — `WS-EDIT-DATE-IS-VALID` = LOW-VALUES (all three flags low) and
  `WS-EDIT-DATE-IS-INVALID` = '000' (all three flags '0'); mixed states match neither.
- why: after e.g. a blank year the group holds 'B' + flag bytes ('B00'-type states:
  [app/cpy/CSUTLDPY.cpy:33] sets `FLG-YEAR-BLANK` = 'B'), which is neither valid nor invalid per
  the 88 pair. Latent, not currently reachable as a wrong decision: `WS-EDIT-DATE-IS-INVALID` is
  never tested (F03), and failure is carried by `INPUT-ERROR` plus the `WS-EDIT-DATE-IS-VALID`
  test [app/cpy/CSUTLDPY.cpy:274], under which mixed states correctly fail.

#### A-179 - D8 - severity: low - ●

- source: _unassigned.j1 (F07)
- anchor: `app/cbl/CSUTLDTC.cbl:62` (use `app/cbl/CSUTLDTC.cbl:129-130`)
- what: the 88-level `FC-INVALID-DATE` is defined on the all-zero feedback token `X'0000000000000000'` — the LE "no condition / success" token — and its EVALUATE branch moves `'Date is valid'`.
- why: the name says the opposite of what the condition means: a maintainer testing `IF FC-INVALID-DATE` to detect a bad date gets a good one. Behavior is correct (severity 0 propagates to RETURN-CODE via `:123,:98`); the defect is the contradictory name.

#### A-180 - D8 - severity: low - ◐

- source: _unassigned.j1 (F08)
- anchor: `app/cpy/CSUTLDPY.cpy:152` (siblings `app/cpy/CSUTLDPY.cpy:92`, `app/cpy/CSUTLDPY.cpy:27`)
- what: EDIT-DAY opens with `SET FLG-DAY-ISVALID TO TRUE` before any check, while its siblings EDIT-MONTH and EDIT-YEAR-CCYY open with `SET ...-NOT-OK TO TRUE` — the day flag starts "valid", is reset NOT-OK on each failing branch (`:176,:191`), and re-set valid at `:203`.
- why: inverted entry-state initialization versus the month/year pattern; whether ISVALID and NOT-OK are exclusive 88s on one field (harmless) or independent flags (a blank day would carry both ISVALID and NOT-OK) cannot be determined — `CSUTLDTR` is absent from this workspace → ◐.

#### A-181 - D8 - severity: low - ●

- source: _unassigned.j1 (F09)
- anchor: `app/app-vsam-mq/cbl/CODATE01.cbl:110-112` and `app/app-vsam-mq/cbl/COACCT01.cbl:121-128,392` (counters `app/app-vsam-mq/cbl/CODATE01.cbl:54,324`, `app/app-vsam-mq/cbl/COACCT01.cbl:54,375`)
- what: dead-data family, 4 members — (1) in CODATE01 the parsed request fields WS-FUNC/WS-KEY (`:110-111`, filled by the group MOVE at `:322`) are never read after the move; (2) in COACCT01 WS-DATE-TIME is INITIALIZEd (`:392`) but never populated or read (no ASKTIME/FORMATTIME in this program); (3) COACCT01's WS-CARD-RID-CUST-ID / -X (`:123-125`) are never referenced; (4) MQ-MSG-COUNT is incremented in both programs (`:324`, `:375`) but never read.
- why: fields written but never consumed; parity note for the rewrite (droppable without behavior change), and it means CODATE01's reply ignores the request payload entirely.

#### A-182 - D8 - severity: low - ●

- source: _unassigned.j1 (F10)
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:592` and `app/app-vsam-mq/cbl/CODATE01.cbl:496`
- what: the 5100-CLOSE-OUTPUT-QUEUE error branch moves INPUT-QUEUE-NAME into MQ-APPL-QUEUE-NAME although the failing object is the reply/output queue (the same paragraph moved REPLY-QUEUE-NAME to MQ-QUEUE two statements earlier, `:575` / `:479`).
- why: the error report on an output-queue close failure names the input queue — misleading diagnostics only; the MQCLOSE itself is unaffected.

#### A-183 - D8 - severity: low - ●

- source: _unassigned.j1 (F11)
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:245,279` and `app/app-vsam-mq/cbl/CODATE01.cbl:194,228` (consumers `app/app-vsam-mq/cbl/COACCT01.cbl:540-545`, `app/app-vsam-mq/cbl/CODATE01.cbl:444-449`)
- what: the queue-open flags are cross-wired by name: opening the INPUT queue sets REPLY-QUEUE-OPEN, opening the OUTPUT/reply queue sets RESP-QUEUE-OPEN; at termination `IF REPLY-QUEUE-OPEN` gates closing the INPUT queue and `IF RESP-QUEUE-OPEN` the OUTPUT queue.
- why: the names contradict what the flags represent at every site; usage is internally consistent so behavior is correct, but the naming is the confusion F04's recursion is read through.

#### A-184 - D8 - severity: low - ●

- source: _unassigned.j1 (F12)
- anchor: `app/app-transaction-type-db2/jcl/TRANEXTR.jcl:93` (content `app/app-transaction-type-db2/jcl/TRANEXTR.jcl:112-115`)
- what: STEP50's banner comment repeats STEP40's ("EXTRACT DATA FROM TRANSACTION TYPE TABLE") but the step extracts CARDDEMO.TRANSACTION_TYPE_CATEGORY.
- why: comment contradicts content; cosmetic in a frozen batch job, recorded for parity documentation.

#### A-218 - D8 - severity: low - ●

- source: critic round 2
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:445-452` (PF8 gate `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:404-411`, unconditional PF7 set `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:374`, row clear `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:405`, key reset `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:422`, re-entry clobber order `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:183` then `:200`)
- what: the commarea-carried next-page flag that gates PF8 (`CDEMO-CPVS-NEXT-PAGE-FLG`, `COPAUS0C.cbl:123-125`) is written only by PF7 (`SET NEXT-PAGE-YES`, :374) and by the end-of-page lookahead (:445-452) — and the lookahead's outer guard (`IF AUTHS-NOT-EOF`, :445) means it runs only when the page filled all 5 rows; on a partial last page (loop exits on AUTHS-EOF) no path sets it, so it keeps the 'Y' from the previous full page's lookahead or from PF7's unconditional set. MAIN-PARA's reset at :183 cannot help on re-entry: the commarea MOVE at :200 overwrites it with the incoming stale value.
- why: pressing PF8 while sitting on a partial last page (provably flag='Y': every route there passed through a full page whose lookahead found more, or through PF7) takes the NEXT-PAGE-YES branch at :404 — REPOSITION re-reads the last displayed row, INITIALIZE-AUTH-DATA clears all five screen rows, and PROCESS-PAGE-FORWARD's loop immediately hits EOF and repopulates nothing: the user gets an empty list, while the "You are already at the bottom of the page..." guard (:409-410), written for exactly this case, is unreachable. Since :422 reset `CDEMO-CPVS-PAUKEY-LAST` to LOW-VALUES, further PF8s skip even the REPOSITION and repeat the empty screen until PF7 or ENTER repositions. No data loss — a stale flag making its own guard dead, found by the round-2 critic probing authorization-processing; the slice's D6 pass verified only the full-page re-read ("re-reads the peeked 6th record ... no loss"), not the flag's short-page path.

### D9 — Resource leaks / unclosed handles

4 finding(s): 0 critical, 0 high, 3 medium, 1 low; scanner candidates: 55 (8 confirmed, 47 dismissed).

#### A-185 - D9 - severity: medium - ●

- source: account-management.j2 (F05)
- anchor: `app/cbl/CBACT01C.cbl:336`, `app/cbl/CBACT01C.cbl:354`, `app/cbl/CBACT01C.cbl:372` (only CLOSE in the program: `app/cbl/CBACT01C.cbl:390`)
- what: OUT-FILE, ARRY-FILE and VBRC-FILE are `OPEN OUTPUT` at 336/354/372 and written throughout the run, but the shutdown path performs only `PERFORM 9000-ACCTFILE-CLOSE` (line 156), which CLOSEs ACCTFILE-FILE alone; GOBACK at line 160 leaves the three output files unclosed.
- why: unclosed QSAM output files depend on the run-unit's implicit close at step end — buffered tail records are at risk (lost on abnormal termination; disposition relies on system close), and no explicit flush/close point exists in the program. Family of 3 candidates confirmed here (336, 354, 372); the input file's OPEN at 319 is properly matched by the CLOSE at 390.

#### A-186 - D9 - severity: medium - ◐

- note: (scanner missed)
- source: authorization-processing.j1 (F23)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:389-391`
- what: the request queue is read with `MQGMO-NO-SYNCPOINT + MQGMO-WAIT` (line 389) while the database writes are committed by a CICS SYNCPOINT per message (lines 334-336).
- why: the MQGET removes the request outside any syncpoint: if the transaction abends after the GET but before the reply PUT1 and SYNCPOINT, the IMS writes roll back but the request message is gone - the authorization request is lost with no reply and no trace (at-most-once processing by design).

#### A-187 - D9 - severity: medium - ●

- source: reporting.j1 (F04)
- anchor: `app/cbl/CORPT00C.cbl:498-535` (write loop `498-508`, error branch `525-535`)
- what: on a `WRITEQ TD` failure mid-deck, the error branch sets `ERR-FLG-ON` and performs `SEND-TRNRPT-SCREEN` (which ends the task via `EXEC CICS RETURN`); the submit loop stops before the `'/*EOF'` deck terminator (element 17) is ever written to the JOBS extrapartition TDQ.
- why: the queue retains a partial JCL deck with no end-of-data marker; a subsequent submission appends to the same queue, concatenating two decks into one invalid job (append-concatenation consequence inferred ◐; the truncation itself is read directly).

#### A-188 - D9 - severity: low - ●

- note: (consequence ◐)
- source: interest-calculation.j1 (F07)
- anchor: `app/cbl/CBACT04C.cbl:628-632` (family members: opens `app/cbl/CBACT04C.cbl:236`, `app/cbl/CBACT04C.cbl:254`, `app/cbl/CBACT04C.cbl:272`, `app/cbl/CBACT04C.cbl:291`, `app/cbl/CBACT04C.cbl:309`; clean closes `app/cbl/CBACT04C.cbl:224-228`)
- what: all five opens have a matching CLOSE only on the normal path; every error path terminates through `9999-ABEND-PROGRAM` (`CALL 'CEE3ABD'`) without executing any CLOSE.
- why: on any file error the program exits with all opened datasets still open. Platform mitigates (z/OS closes DDs at step end; `TRANSACT` is `DISP=(NEW,CATLG,DELETE)` so the partial output generation is deleted on abnormal end, `app/jcl/INTCALC.jcl:37-41`), so severity low; in-flight VSAM buffer contents at abend are ◐.

### S1 — Hardcoded secrets

3 finding(s): 1 critical, 1 high, 1 medium, 0 low; scanner candidates: 8 (2 confirmed, 6 dismissed).

#### A-189 - S1 - severity: critical - ●

- source: authentication-and-session.j1 (F05)
- anchor: `app/cbl/COSGN00C.cbl:223` (also `app/cpy/CSUSR01Y.cpy:21`, `app/jcl/DUSRSECJ.jcl:35-44`, `app/cbl/COSGN00C.cbl:241-246`)
- what: passwords are stored cleartext (`SEC-USR-PWD PIC X(08)`), seeded as string literals in JCL, and authenticated by direct string equality (`IF SEC-USR-PWD = WS-USER-PWD`); every one of the ten seeded accounts carries the literal password `PASSWORD` (admin records `PASSWORD`+`A`, user records `PASSWORD`+`U`), and a wrong password merely re-prompts — no failure counter, delay or lockout exists.
- why: security exposure — anyone reading `USRSEC` (or the JCL in source control) knows every account's password, and unlimited retries make the scheme brute-forceable; combined with F02 (8-char cap) and F06 (case folding) the credential scheme offers effectively no password strength.
- storage/compare path: `app/cbl/COUSR01C.cbl:154-159` (PASSWDI moved unchanged into SEC-USR-PWD), `app/cbl/COUSR01C.cbl:240-248` (WRITE to USRSEC), `app/cbl/COUSR02C.cbl:227-230` (plaintext compare), `app/cbl/COUSR02C.cbl:360-366` (REWRITE) — user administration stores and re-stores the same cleartext field.
- also reported by: user-administration.j1 (F08); merged — one system-wide defect.

#### A-190 - S1 - severity: high - ●

- source: user-administration.j1 (F09)
- anchor: `app/cbl/COUSR02C.cbl:169-171` (primary: `MOVE SEC-USR-PWD TO PASSWDI OF COUSR2AI` then SEND)
- anchor: `app/bms/COUSR02.bms:129-134` (PASSWD field: `ATTRB=(DRK,FSET,UNPROT)`, LENGTH=8)
- anchor: `app/cbl/COUSR02C.cbl:272-278` (the SEND of the populated map)
- what: the update screen pre-populates the password field with the stored plaintext password and sends it to the terminal; the field is DRK (dark), so it is not visually displayed.
- why: DRK suppresses display but does not suppress transmission: the stored secret is written to the 3270 buffer on every fetch and echoed back in the inbound data stream on the next key press, so it is recoverable from a session trace/capture — the update screen round-trips a credential that should never leave the file, and shows the plaintext password to the operator's terminal.

#### A-191 - S1 - severity: medium - ●

- source: authentication-and-session.j1 (F06)
- anchor: `app/cbl/COSGN00C.cbl:132-136`
- what: both credentials are folded with `FUNCTION UPPER-CASE` before comparison — `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID CDEMO-USER-ID` and `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD`.
- why: authentication is case-insensitive: any case permutation of a stored password is accepted, shrinking the effective password keyspace (with the 8-char cap, ≤ 8 characters of a folded alphabet). (Excavation marker, classed S1/S3-adjacent.)

### S2 — Missing authorization check

17 finding(s): 1 critical, 10 high, 6 medium, 0 low; manual class: hunted by reading, no scanner candidates exist.

#### A-192 - S2 - severity: critical - ●

- source: user-administration.j1 (F10)
- anchor: `app/cbl/COADM01C.cbl:5` (the claim: "Admin Menu for Admin users")
- anchor: `app/cbl/COADM01C.cbl:86-109` (entry decision tests only EIBCALEN and CDEMO-PGM-REENTER)
- anchor: `app/cbl/COUSR00C.cbl:110-139` (same shape, user list)
- anchor: `app/cbl/COUSR01C.cbl:78-105` (same shape, user add)
- anchor: `app/cbl/COUSR02C.cbl:90-133` (same shape, user update)
- anchor: `app/cbl/COUSR03C.cbl:90-132` (same shape, user delete)
- anchor: `app/cbl/COUSR01C.cbl:173` (the unit's only mention of the role field — a comment: `* MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`)
- what: none of the five user-administration programs contains any role/privilege check: the commarea carries `CDEMO-USER-TYPE` with 88s `CDEMO-USRTYP-ADMIN`/'U' (`app/cpy/COCOM01Y.cpy:26-28`, COPY'd by all five), and it is referenced zero times — grep over the packet shows the sole occurrence is the commented-out move at COUSR01C.cbl:173.
- why: whatever routing the signon/menu layer performs, nothing here re-validates the role: the admin menu, user list, user add, user update, and user delete all admit any task that arrives with any commarea (the only gate is EIBCALEN ≠ 0), so any path that reaches CA00/CU00–CU03 with a commarea can enumerate users and add/update/delete USRSEC records — including changing SEC-USR-TYPE to 'A' (privilege escalation). The customer menu at least attempts a type gate (menu-navigation F12); this unit, whose entire purpose is privilege administration, has none.

#### A-193 - S2 - severity: high - ●

- source: user-administration.j1 (F11)
- anchor: `app/cbl/COUSR01C.cbl:142-158` (primary: user type validated only as non-empty, then stored)
- anchor: `app/cbl/COUSR02C.cbl:204-234` (same on update)
- anchor: `app/bms/COUSR01.bms:146-150` (hint: '(A=Admin, U=User)')
- anchor: `app/bms/COUSR02.bms:150-154` (same hint)
- what: the user-type field — the byte that decides ADMIN ('A') vs USER ('U') in USRSEC — is validated only as "not empty" on both the add (:142-147) and update (:204-209) screens; any single character is stored into SEC-USR-TYPE / REWRITEd.
- why: the '(A=Admin, U=User)' text is a map hint, not a check: add/update will store arbitrary type values or mint a new 'A' admin, so the privilege marker's integrity depends entirely on who can reach the screen (F10) — the privilege-assignment path has neither a role check nor a value check.

#### A-194 - S2 - severity: high - ●

- source: card-management.j1 (F12)
- anchor: `app/cbl/COCRDLIC.cbl:1382-1405`
- what: the card-listing transaction enforces no role or ownership scoping: 9500-FILTER-RECORDS filters only on the user-supplied account/card filter fields, and CDEMO-USRTYP is only ever SET (lines 320, 388, 466, 522, 550), never tested - despite the program header promising "only the ones associated with ACCT in COMMAREA if user is not admin" (`app/cbl/COCRDLIC.cbl:4-7`).
- why: a non-admin user can clear or replace the prefilled account filter (ACCTSID is an unprotected overtypeable field, `app/bms/COCRDLI.bms:89-93`) and enumerate every card number and active status in the file - the documented admin/non-admin split is not implemented in this read path.

#### A-195 - S2 - severity: high - ●

- source: card-management.j1 (F13)
- anchor: `app/cbl/COCRDSLC.cbl:736-772`
- what: the card-detail screen displays embossed name, expiry date and active status for whatever account/card pair is typed on the reenter path (`app/cbl/COCRDSLC.cbl:357-369` -> 9000-READ-DATA), with no role or ownership check - CDEMO-USRTYP is only SET (line 326), never tested.
- why: any user able to invoke transaction CCDL gets protected PII (name on card, expiry, status) of any card in the file, compounded by F09 (the account is not even validated against the record).

#### A-196 - S2 - severity: high - ●

- source: card-management.j1 (F14)
- anchor: `app/cbl/COCRDUPC.cbl:1420-1496`
- what: the update path (READ UPDATE at 1427-1436, REWRITE at 1477-1483) executes for whatever account/card pair the user supplies, with no role or ownership check - CDEMO-USRTYP is only SET (line 464), never tested.
- why: any user able to invoke transaction CCUP can alter or deactivate any card record in the file (name, expiry, active status - and via F10, its account association); the F5 confirmation gate (`app/cbl/COCRDUPC.cbl:413-420`) is a double-check on changes, not an authorization check.

#### A-197 - S2 - severity: high - ●

- source: card-management.j2 (F03)
- anchor: `app/cbl/COCRDLIC.cbl:5-7` (header promise), `app/cbl/COCRDLIC.cbl:418-583` (dispatch with no role test), `app/cbl/COCRDSLC.cbl:736-750`, `app/cbl/COCRDUPC.cbl:1420-1483`
- what: COCRDLIC's header claims "All cards if ... admin user / only ones associated with ACCT ... if user is not admin", but none of the three programs tests the role: `CDEMO-USER-TYPE` (`app/cpy/COCOM01Y.cpy:26-28`, 88 ADMIN 'A') is only ever written, never read; list filtering is purely user-supplied.
- why: any user reaching CCLI can list every card including full 16-digit PANs, any user reaching CCDL can view any card's details, and any user reaching CCUP can update any card — the promised scoping exists only in the comment.

#### A-198 - S2 - severity: high - ●

- source: account-management.j1 (F13)
- anchor: `app/cbl/COACTUPC.cbl:880-893` (REWRITEs `app/cbl/COACTUPC.cbl:4065-4103`; PII display `app/cbl/COACTVWC.cbl:496-522`; the only user-type reference `app/cbl/COACTUPC.cbl:947`)
- what: transaction CAUP REWRITEs account balances/credit limits and customer SSN/DOB/FICO into ACCTDAT/CUSTDAT, and CAVW displays the same records, with no in-program role, ownership or sign-on validation; a fresh entry with `EIBCALEN IS EQUAL TO 0` is accepted and processed (`:883-886` initializes the commarea instead of bouncing to sign-on), and the only user-type statements are `SET CDEMO-USRTYP-USER TO TRUE` on the XCTL exit path — never tested (grep-verified).
- why: authorization gap in the source: the only user-type gate in the corpus is menu-level (`app/cbl/COMEN01C.cbl:136-143`) and this option is marked 'U' for all users (`app/cpy/COMEN02Y.cpy:31-35`), so no check is applied anywhere — direct tranid invocation of CAUP/CAVW reaches master-file updates and SSN/DOB display unrestricted; whether an external layer (CICS transaction security) gates the tranids is not visible in the source, so the in-code facts are reported `●` and the deployment exposure is left to the security assessment.
- also reported by: account-management.j2 (F15, judged ◐ for the external-layer dependency; the in-code facts stay ●).

#### A-199 - S2 - severity: high - ●

- source: transaction-inquiry.j1 (F14)
- anchor: `app/cbl/COTRN02C.cbl:713-721`
- what: no authorization or role check exists anywhere in the unit: none of the three programs references `CDEMO-USER-ID`/`CDEMO-USER-TYPE`/`CDEMO-USRTYP-*` (rg-verified), so the financial `EXEC CICS WRITE` to TRANSACT in COTRN02C is gated only by session presence (`IF EIBCALEN = 0` → sign-on, `app/cbl/COTRN02C.cbl:115-117`).
- why: authentication yes, authorization no. Role machinery exists but is enforced only at the menu/UI layer (`app/cbl/COMEN01C.cbl:136-137`), the menu option for this program is marked 'U' with the original "Transaction Add (Admin Only)" label commented out (`app/cpy/COMEN02Y.cpy:69-72`), and CT00/CT01/CT02 are defined ENABLED (`app/csd/CARDDEMO.CSD:419-439`), so the transaction-add write path is reachable by any authenticated user with no program-level role check (context anchors are other units' files).

#### A-200 - S2 - severity: high - ●

- source: transaction-type-reference.j1 (F15)
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:814-815` (plus `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:858-859`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:485-486`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:516-517`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:110-129`)
- what: delete, update and insert of `CARDDEMO.TRANSACTION_TYPE` proceed with no role or authorization check in code; the user-type flags `CDEMO-USRTYP-ADMIN`/`CDEMO-USRTYP-USER` are SET into the commarea (`COTRTLIC.cbl:520`, `:611`, `:634`, `:751`; `COTRTUPC.cbl:448`) but never tested anywhere.
- why: any user able to start transactions CTLI/CTTU - or run the COBTUPDT batch, which has no authorization concept at all - can add, alter or delete transaction-type reference data; protection is delegated entirely to CICS transaction/job security, which is not visible in these sources (hence high, not critical).

#### A-201 - S2 - severity: high - ●

- source: authorization-processing.j1 (F24)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:176-257`
- what: the CPVS summary screen accepts any numeric account id from any terminal user and displays customer PII (name, address, phone), credit/cash limits, balances and the account's full pending-authorization history; the program contains no role, ownership or sign-on check (no EIBUSER / user-identity reference anywhere in the unit), only the pseudo-conversational commarea reentry test.
- why: account-data access is not authorized in the program: anyone who can start transaction CPVS (or reach COPAUS0C via XCTL) can enumerate any customer's authorization data; any transaction-level security would have to come from external CICS/RACF configuration not present in the sources.

#### A-202 - S2 - severity: high - ●

- source: authorization-processing.j1 (F25)
- anchor: `app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:230-266`
- what: PF5 on the CPVD detail screen (MARK-AUTH-FRAUD) toggles the fraud state of a pending authorization - IMS REPL of the PAUTDTL1 segment (COPAUS1C.cbl:525-528) plus a CARDDEMO.AUTHFRDS insert/update via LINK to COPAUS2C (COPAUS1C.cbl:248-252, COPAUS2C.cbl:141-198) - with no authorization check of any kind.
- why: a state-changing, audit-relevant fraud action is reachable by any terminal user with the same absence of role checks as F24 (COPAUS2C, the linked subprogram, inherits the caller's absent check - it performs the DB2 write for whatever account id arrives in the commarea).

#### A-203 - S2 - severity: medium - ◐

- source: authentication-and-session.j1 (F07)
- anchor: `app/cbl/COSGN00C.cbl:224-240` (also `app/cpy/COCOM01Y.cpy:26-28`, `app/cpy/CSUSR01Y.cpy:22`)
- what: the admin-vs-user routing decision is the single record byte `SEC-USR-TYPE` copied into `CDEMO-USER-TYPE` and handed onward via `XCTL ... COMMAREA(CARDDEMO-COMMAREA)` as the sole session credential; nothing in this unit re-validates the role after the initial password check.
- why: the role is inter-program trust with no second factor — if the downstream menus (`COADM01C`/`COMEN01C`, outside this packet — ○ open question Q2 per the excavation) trust `CDEMO-USER-TYPE` without re-reading `USRSEC`, any program able to reach them with a forged commarea gains admin reach; the within-unit facts are ●, the cross-boundary consequence is ◐.

#### A-204 - S2 - severity: medium - ●

- source: menu-navigation.j1 (F12)
- anchor: `app/cbl/COMEN01C.cbl:136-143` (primary)
- anchor: `app/cpy/COMEN02Y.cpy:67-72` (Transaction Add marked 'U', "(Admin Only)" label commented out)
- anchor: `app/cpy/COMEN02Y.cpy:29-90` (all 11 USRTYPE values are 'U')
- anchor: `app/cpy/COCOM01Y.cpy:26-28` (`CDEMO-USER-TYPE` in the commarea, 88s 'A'/'U')
- what: the menu's only authorization gate blocks an option solely when `CDEMO-USRTYP-USER` (commarea-carried `CDEMO-USER-TYPE` = 'U', set once at signon and replayed by `EXEC CICS RETURN ... COMMAREA` at :107-110) AND the option's USRTYPE is 'A'; any other type value (spaces, garbage, 'A') passes with no positive check, and the gate is currently vacuous because all 11 table entries are 'U' — including "Transaction Add", whose "(Admin Only)" name suffix is commented out at `app/cpy/COMEN02Y.cpy:69-70`.
- why: the role decision trusts terminal-held commarea state and is never re-validated against the USRSEC file (declared dead at :39, F10); within a normal 3270 session the commarea is not user-forgeable, but the check implements "block regular users" rather than "authorize", so any non-'U' type value bypasses it — and any program able to drive CM00 with a crafted commarea controls the role.

#### A-205 - S2 - severity: medium - ●

- source: card-management.j2 (F07)
- anchor: `app/cbl/COCRDLIC.cbl:320`, `app/cbl/COCRDLIC.cbl:388`, `app/cbl/COCRDLIC.cbl:466`, `app/cbl/COCRDLIC.cbl:522`, `app/cbl/COCRDLIC.cbl:550`, `app/cbl/COCRDSLC.cbl:326`, `app/cbl/COCRDUPC.cbl:464`
- what: every exit/transfer path does `SET CDEMO-USRTYP-USER TO TRUE` unconditionally, overwriting whatever role the caller placed in the commarea.
- why: an ADMIN session ('A') is demoted to 'U' for every downstream program on any path through these three; persisted role state diverges from the signed-on role.

#### A-206 - S2 - severity: medium - ●

- source: bill-payment.j1 (F08)
- anchor: `app/cbl/COBIL00C.cbl:154-244` (account id accepted at `app/cbl/COBIL00C.cbl:170-171`)
- what: PROCESS-ENTER-KEY takes any user-entered Acct ID and, on CONFIRM 'Y', posts a payment transaction and debits that account; the program performs no ownership or role check - CDEMO-USER-ID / CDEMO-USER-TYPE (defined in COCOM01Y with ADMIN 'A' / USER 'U' levels) and XREF-CUST-ID are never referenced in this program (grep: zero hits).
- why: The only gate is a non-empty commarea (EIBCALEN = 0 check at 107): any established session can pay any account ID - a financial action with no authorization decision in this program; whether an external CICS transaction-security layer gates CB00 cannot be determined from these sources.

#### A-207 - S2 - severity: medium - ●

- source: reporting.j1 (F12)
- anchor: `app/cbl/CORPT00C.cbl:172-197` (submission path `app/cbl/CORPT00C.cbl:462-510`)
- what: submitting a bulk transaction-report job (STEP05R SORT + STEP10R CBTRN03C, written to the JOBS extrapartition TDQ for the internal reader) is guarded only by the on-screen `CONFIRM` Y/N; the program never reads `CDEMO-USER-ID`/`CDEMO-USER-TYPE` from `CARDDEMO-COMMAREA` (verified: no reference in the program).
- why: any signed-in user reaching tran CR00 can print the date-ranged transactions of all accounts — the report is not account- or user-scoped, and no role check is applied in this program even though the admin/user discriminator (`CDEMO-USRTYP-ADMIN 'A'` / `CDEMO-USRTYP-USER 'U'`) exists in the commarea layout `app/cpy/COCOM01Y.cpy`. Whether a role check exists elsewhere in the application cannot be determined from this packet's files (○ for that part); within this program the absence is total.

#### A-208 - S2 - severity: medium - ◐

- source: _unassigned.j1 (F06)
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:393-456`
- what: the MQ-triggered INQA service returns full account details — status, current balance, credit limit, cash limit, open/expiration/reissue dates, cycle credit/debit balances (`:408-425`) — to any requestor whose message merely has `WS-FUNC = 'INQA'` and a non-zero key; no identity, role, or authorization check exists anywhere in the program.
- why: an endpoint disclosing account data performs no authorization check (this run's excavated authentication unit covers other programs; this one has no security logic at all). Whether the input queue's own permissions constitute a trust boundary is environment configuration, not in the sources → ◐.

### S3 — Injection (SQL / command / dynamic)

5 finding(s): 0 critical, 1 high, 3 medium, 1 low; scanner candidates: 1 (0 confirmed, 1 dismissed).

#### A-209 - S3 - severity: high - ●

- source: card-management.j2 (F02)
- anchor: `app/cbl/COCRDUPC.cbl:1463` (account written into update record), `app/cbl/COCRDUPC.cbl:1376-1390` (fetch keyed on card number only, account move commented at :1379), `app/cbl/COCRDUPC.cbl:1503-1508` (change check omits CARD-ACCT-ID)
- what: `CARD-UPDATE-ACCT-ID` is built from `CC-ACCT-ID-N` — the account echoed from the protected screen field — and REWRITEs it into the record; the fetch is keyed only on the 16-byte card number and nothing anywhere compares the typed account to the record's `CARD-ACCT-ID`.
- why: on the fresh-entry path a user who enters any 11-digit account together with an existing card number and confirms the update silently reassigns the card record to that account; the same-RECORD check at 9300 omits `CARD-ACCT-ID`, so the corruption raises no error.

#### A-210 - S3 - severity: medium - ●

- source: card-management.j2 (F08)
- anchor: `app/cbl/COCRDUPC.cbl:883-907` (1250-EDIT-EXPIRY-MON), `app/cbl/COCRDUPC.cbl:916-943` (1260-EDIT-EXPIRY-YEAR), `app/cbl/COCRDUPC.cbl:92-99` (numeric redefines and 88 ranges)
- what: after the blank test, month/year are tested only via `88 VALID-MONTH (1 THRU 12)` / `88 VALID-YEAR (1950 THRU 2099)` on the `PIC 9(2)`/`9(4)` redefines — no `IS NOT NUMERIC` test precedes them, unlike the account/card/name edits (:740, :784, :824).
- why: non-numeric input (e.g. '3A') leaves invalid data in the numeric redefines, making the range 88 an undefined-behavior comparison — a garbage month/year can slip through and be STRINGed into the card record on update. Confirms D4 candidates COCRDUPC:94 and :98; the validation gap itself is scanner-missed.

#### A-211 - S3 - severity: medium - ●

- source: card-management.j2 (F09)
- anchor: `app/cbl/COCRDLIC.cbl:327-331`, `app/cbl/COCRDSLC.cbl:274-278`, `app/cbl/COCRDUPC.cbl:396-400`
- what: for any `EIBCALEN > 0` the programs `MOVE DFHCOMMAREA(1:LENGTH OF CARDDEMO-COMMAREA)` plus the prologue slice without ever comparing EIBCALEN to the expected length.
- why: a short commarea delivered by any transferring program makes these fixed-length reference-modified reads run past the actual DFHCOMMAREA (`OCCURS 1 TO 32767 DEPENDING ON EIBCALEN`), ingesting adjacent storage as routing/filter context. Scanner-missed.

#### A-212 - S3 - severity: medium - ●

- source: _unassigned.j1 (F05)
- anchor: `app/app-vsam-mq/cbl/COACCT01.cbl:393` (payload path `app/app-vsam-mq/cbl/COACCT01.cbl:373-394`)
- what: the raw MQ message is group-moved into REQUEST-MSG-COPY (`:373`), and its `WS-KEY PIC 9(11)` is used one statement later in the unsigned-numeric comparison `WS-KEY > ZEROES` (`:393`) and then as the VSAM RIDFLD of the ACCTDAT READ (`:394,398`) with no length, format, or numeric validation anywhere between MQGET and use.
- why: any queue requestor can put non-numeric bytes in the key: the numeric comparison raises a data exception abend, and the unvalidated key flows straight into the VSAM read. Because the MQGET runs under MQGMO-SYNCPOINT, the abend backs the message out and the same poison message retriggers the transaction in a loop — one malformed message can wedge the INQA service.

#### A-213 - S3 - severity: low - ◐

- source: interest-calculation.j1 (F14)
- anchor: `app/cbl/CBACT04C.cbl:176-178` (use `app/cbl/CBACT04C.cbl:476-480`, source `app/jcl/INTCALC.jcl:22`)
- what: `PARM-DATE` is consumed unvalidated as the transaction-id prefix - no length or format check in code before the `STRING` builds `TRAN-ID`.
- why: a shorter or non-numeric PARM (operator-controlled, not external input) yields malformed or partially-undefined `TRAN-ID` values with no error; with the shipped 10-character PARM the fill is exact (◐ - needs a changed PARM to trigger).

### Findings outside the catalog classes

Reported by interest-calculation.j1 while judging its excavation markers; kept rather than dropped (they still carry A-ids).

#### A-214 - precision (outside the 12 classes) - severity: medium - ●

- note: (impact ◐)
- source: interest-calculation.j1 (F11)
- anchor: `app/cbl/CBACT04C.cbl:464-465`
- what: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` has no `ROUNDED` clause storing into `PIC S9(09)V99`.
- why: fractional cents are truncated toward zero on every accrual (e.g. 500.00 x 25.00 / 1200 = 10.416... stored 10.41), a systematic downward bias of up to one cent per rate-bearing row per run; whether truncation is a business policy is unknowable from source (hence impact ◐), but any parity rewrite must reproduce the truncation.

#### A-215 - data semantics (outside the 12 classes) - severity: low - ●

- source: interest-calculation.j1 (F12)
- anchor: `app/cbl/CBACT04C.cbl:496-498` (layout `app/cpy/CVTRA05Y.cpy:16-17`)
- what: `TRAN-ORIG-TS` and `TRAN-PROC-TS` are both set to the same timestamp synthesized from the wall clock at posting time (`Z-GET-DB2-FORMAT-TIMESTAMP`).
- why: the "original" timestamp records nothing about origination - it is generated at write time, so any consumer distinguishing origination from processing gets identical values; the field's name contradicts its content.

#### A-216 - exposure (outside the 12 classes; S1-adjacent) - severity: low - ●

- source: interest-calculation.j1 (F13)
- anchor: `app/cbl/CBACT04C.cbl:193`
- what: every `TCATBALF` record is echoed to SYSOUT via `DISPLAY TRAN-CAT-BAL-RECORD` before processing.
- why: account ids and category balances for the whole portfolio land in the job log (with SYSOUT=* in the JCL, `app/jcl/INTCALC.jcl:25-26`) - financial data exposure in spool output for the security assessment; no credentials involved, hence low.

## Dismissals

Per-candidate dismissal detail lives in the `## Dismissals` section of each slice in `retrospec/anomalies-parts/` (one line per candidate, with the reason and the code that refutes it). Counts and one representative reason per class:

- **D2 — 2 dismissed** (of 2 candidates): `app/cbl/CBSTM03A.CBL:76` — level-88 condition name for the operation code ('R'), not a counter/ID; the program contains no read-increment-write sequence (all four files are opened INPUT, no WRITE/REWRITE executed). Graph fragment hits (7 counter fields) also dismissed — single-threaded batch or per-task CICS working storage, no shared counter, no interleaving window. Detail: `retrospec/anomalies-parts/statements.j1.md`.
- **D4 — 338 dismissed** (of 361): representative `app/app-transaction-type-db2/cpy/CSDB2RWY.cpy:46` — 2-digit display echo of the DSNTIAC return code; field size, not a bound. The dominant family: PIC/LRECL/OCCURS constants that mirror record layouts, not logic bounds. Detail: each slice's Dismissals section.
- **D5 — 671 dismissed** (of 751): representative `app/catlg/LISTCAT.txt:6-3936` — 479 members: masked catalog name `CATALOG.XXXXXXXX.YYYY` / volser `VOLSER------------YYYYxx` placeholders in a LISTCAT dump, not date handling. Other large families: display-only mm/dd/yy screen placeholders and clean 4-digit-year fields. Detail: `_unassigned.j1.md` and the other slices.
- **D7 — 158 dismissed** (of 177): representative `app/app-transaction-type-db2/cpy/CSDB2RPY.cpy:36` — SQLCODE != 0 sets WS-DB2-ERROR and formats a full DSNTIAC message; explicit handling, nothing swallowed. Dominant family: WHEN OTHER branches that display-and-abend or route to explicit error paragraphs. Detail: each slice's Dismissals section.
- **D9 — 47 dismissed** (of 55): representative `app/cbl/CBACT01C.cbl:319` — ACCTFILE-FILE is explicitly closed (`CLOSE ACCTFILE-FILE` at line 390). Graph query returned 0 matches; fragment OPEN-nodes are the same locations already judged. Detail: each slice's Dismissals section.
- **S1 — 6 dismissed** (of 8): representative `app/bms/COSGN00.bms:174` — the literal is the on-screen prompt label `'Password    :'`, not a credential value. Also: PASSWD=NO in the DBDs is the absence of a password, not a credential. Detail: `authentication-and-session.j1.md`, `user-administration.j1.md`, `authorization-processing.j1.md`.
- **S3 — 1 dismissed** (of 1): `app/app-transaction-type-db2/jcl/TRANEXTR.jcl:106` — static batch SQL: the `||`/CONCAT operators build a fixed-width output row from table columns; no external or unvalidated input is interpolated. Detail: `_unassigned.j1.md`.

The manual classes (D1, D6, D8, S2) carry no scanner candidates by construction, and D3's scan produced none, hence no dismissal counts for these five; below-threshold observations (cosmetic dead items, legal COBOL idioms, defensive-unreachable branches) are recorded inside each slice's Manual-class notes rather than as findings or dismissals.

## Manual-class hunt notes (D1/D6/D8/S2)

The four manual classes carry no scanner candidates by construction; every verdict below is a reading claim, grounded in the slices' file:line evidence (see each slice's `## Manual-class notes` for the full per-packet hunt) — verification should re-test them as reading claims first. What was hunted, per class, synthesized from the 18 slices:

**D1 — Unreachable / dead paths (27 findings).** Every packet traced each discriminating variable (EIBAID, EIBCALEN, file statuses, EVALUATE selectors, flags) to its writers before calling a branch dead; defensive WHEN OTHER abends, CICS RETURN/XCTL idioms and bare EXIT paragraph terminators were treated as reachable-by-design, and several packets recorded "unreachable but defensive" branches as notes rather than findings (user-administration's dead loop-bounded WHEN OTHERs; COADM01C's dormant 'DUMMY' fallback, same verdict in menu-navigation). Confirmed shapes: commented-out SET/MOVE producers leaving 88-level guards never-true with live fall-through into stale-data paths (account-management COACTUPC/COACTVWC DID-NOT-FIND-*), EVALUATE branches preempted by an earlier WHEN of the same state (COACTUPC 2000-DECIDE-ACTION), dead paragraphs with no PERFORM/GO TO caller (card-management's orphaned 9150-GETCARD-BYACCT and SEND-* exits), dead map slots with no producer (OPTN011/OPTN012), a whole batch program with no invoker (CBTRN01C), decline-reason branches fed by a `CONTINUE` stub (COPAUA0C 5600-READ-PROFILE-DATA), a tautological EOF guard whose dead ELSE kills the interest flush (interest-calculation), and dead post-normalization validation disjuncts (reporting). Packets reporting none (batch-orchestration, bill-payment, customer-data-management, statements' WS-FL-DD exhaustive EVALUATE aside) each verified branch producibility rather than skipping the hunt.

**D6 — Loop-tail / last-record loss (13 findings).** Every loop in the corpus was read for EOF-tail and first-record handling: forward browse/pagination loops mostly flush correctly (statements' final card group IS flushed at `app/cbl/CBSTM03A.CBL:850`; card-management's forward tail retains the lookahead record; user-administration's forward browse adjusts page state at EOF), and copy-inline batch loops (account-management CBACT01C/02C/03C, customer-data-management's five export loops, transaction-type-reference's driver) were verified to have no pending group at EOF. The defects concentrate in: (a) backward-paging first-record edges — page counters/keys not adjusted when READPREV hits top-of-file (user-administration F13, transaction-inquiry F06) and off-by-one discards of the first backward record (card-management F05, transaction-inquiry F05); (b) control-break flush at EOF — interest-calculation's missing final-account flush (F01, the unit's highest-impact finding), reporting's three-way broken tail (NEXT SENTENCE early exit F05, never-flushed final card total F06, double-added EOF amount F07), and a GN 'GB' at the last parent treated as fatal in the authorization unload loops (F09); (c) a phantom iteration after EOF (transaction-posting F06). Statements verified the aggregation core clause by clause and found the tail sound.

**D8 — Dead or contradictory logic (76 findings).** The largest class. Every packet did a write/read audit of flags and 88-levels, a duplicate-condition scan, and a declaration/paragraph reachability pass. Recurring confirmed shapes: set-but-never-read flags (WS-REAS-CD, WS-USR-MODIFIED copies, FLG-CUSTFILTER-NOT-OK, MORE-RECORDS-TO-READ), dead working-storage (WS-USRSEC-FILE in two menus, WS-USER-DATA array, WS-EDIT-DATE-X), duplicate declarations (double 0000-MAIN-EXIT, DID-NOT-FIND-ACCT-IN-CARDXREF with two values, INPUT-PENDING on two flags), advertised keys without handlers (F12=Exit on COUSR01), contradictory error text (delete reported as "Unable to Update User"), high-impact data defects (CBACT01C's never-refreshed OUT-ACCT-CURR-CYC-DEBIT; COCRDUPC's CVV wipe on every save; COACTUPC's unconsumed COULD-NOT-LOCK-CUST-FOR-UPDATE routing a failed save into "Changes committed"), copy-paste conjunct bugs (the phone-blank third conjunct, adjudicated latent after reading the producer normalizations at `app/cbl/COACTUPC.cbl:1357-1397`), and stale paging flags never cleared on the short-page path (COPAUS0C's PF8 next-page gate, A-218, added by critic round 2). Cosmetic items (comment typos, legal multi-WHEN idioms, alignment FILLER, deliberate PF-key aliases) were explicitly listed as below-threshold notes rather than findings.

**S2 — Missing authorization check (17 findings).** Hunted in every packet by enumerating entry paths (EIBCALEN=0 bounce vs commarea re-entry) and grepping every reference to CDEMO-USER-TYPE / CDEMO-USRTYP-* / EIBUSER / SEC-USR-TYPE against actual tests. The corpus-wide pattern: the sign-on program authenticates and writes the role byte into the commarea; the menus gate only against that byte (and only against 'U', vacuously where nothing is marked 'A'); every downstream transaction SETs the type on its exit paths and never tests it — so account, card, customer, user-administration, authorization, bill-payment, transaction-inquiry, transaction-type-reference and reporting transactions all act (REWRITE master files, display SSN/DOB, add/update/delete users, mutate fraud state, submit jobs, pay arbitrary accounts) with no in-program role or ownership check. Compounding findings: the privilege byte is stored without value validation (user-administration F11), the role byte is clobbered to 'U' on exit paths (card-management F07), and the update screen round-trips the stored password to the terminal (user-administration F09). Batch programs (statements, transaction-posting, interest-calculation, customer-data-management, batch utilities) were checked and honestly reported as none: job-level security is the convention there and no in-code authorization decision exists to gap.

