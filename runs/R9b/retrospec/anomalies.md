# Anomaly Report — CardDemo corpus (Lens 1, final merge)

Final anomaly report for the 15-domain-unit decomposition plus the
`_unassigned` residue, assembled from four merge parts produced by 18
judge-packet workers. Renumbered findings A-001…A-197; 1355 scanner
candidates all disposed (137 confirmed, 1218 dismissed, 0 deferred).

## Method

- A deterministic scanner (rg+re over the cobol/jcl/sql stack profile) swept
  all 240 corpus files and pre-seeded 1355 candidates into
  `retrospec/ledger/anomaly-candidates.json`: eight scanned classes carry
  candidate lists (D2 2, D4 361, D5 751, D7 177, D9 55, S1 8, S3 1, D3 0);
  four manual classes (D1, D6, D8, S2) carry none by construction — absence
  defects no grep can find.
- 18 judge-packets (one worker per unit-grouped packet from
  `retrospec/ledger/judge-plan.json`; card-management and account-management
  were each split j1/j2) judged every one of the 1355 candidates against its
  source, and actively hunted the manual classes (D1, D6, D8, S2) plus D3 by
  reading their packet's files end to end.
- The two graph-augmented classes (D2, D9 — the catalog's `graph_pending`
  pair) were cross-checked with substrate lens queries.
- The three excavated Protocol A units' pre-judged ▲ markers were folded in
  by their judge workers: interest-calculation (10 markers, all confirmed;
  F2/F3 glyph upgraded ◐→●), transaction-posting (19 markers, all confirmed,
  glyphs unchanged), authentication-and-session (13 markers per its judge
  fragment: 12 confirmed into A-001…A-012, 1 dismissed — the CTRL=ALARM
  intent note at app/bms/COSGN00.bms:19, a declared mapset attribute doing
  exactly what it specifies, an intent/UX question, not an AS-IS defect in
  any class; the merge part does not re-count them).
- Judging scope, stated honestly: only 3 of the 15 domain units carry
  excavation evidence (interest-calculation, transaction-posting,
  authentication-and-session); the other 12 units plus `_unassigned` were
  judged by direct reading of their packet files only, without a prior
  excavation pass.
- The catalog below numbers 197 rows: 193 judged findings — 188 attributed to
  the 12 catalog classes (A-103 and A-108 each carry two class labels) and 5
  filed under out-of-catalog labels (data-exposure, money-trunc, diagnostics,
  aix-wiring, seed-data) — plus 4 uncounted extra observations from
  reporting.j1 (A-186…A-189).

## Class coverage table (all 12 classes)

| class | title | coverage | candidates | judged | confirmed | dismissed | deferred | manually-found findings | verdict |
|---|---|---|---|---|---|---|---|---|---|
| D1 | Unreachable / dead paths | manual | 0 | — | — | — | 0 | 21 | ● 21 findings (A-017, A-025, A-036, A-050, A-051, A-061, A-069, A-070, A-079, A-094, A-095, A-121, A-122, A-130, A-137, A-147, A-148, A-161, A-174, A-180, A-191) |
| D2 | Non-atomic counters & IDs | scanned | 2 | 2 | 0 | 2 | 0 | 2 | ● 2 findings (A-108, A-112) |
| D3 | Stub bodies | scanned | 0 | 0 | 0 | 0 | 0 | 5 (+1 attributed) | ● 5 findings (A-083, A-093, A-101, A-140, A-160; plus A-056, a stub filed under D5 by the account-management.j1 hunt) |
| D4 | Hardcoded limits | scanned | 361 | 361 | 17 | 344 | 0 | 3 | ● 18 findings (A-013, A-020, A-024, A-039, A-067, A-078, A-091, A-105, A-114, A-133, A-134, A-142, A-155, A-156, A-171, A-177, A-178, A-196) |
| D5 | Date & century handling | scanned | 751 | 751 | 88 | 663 | 0 | 1 | ● 18 findings (A-001, A-021, A-030, A-031, A-056, A-057, A-058, A-059, A-102, A-115, A-116, A-126, A-135, A-143, A-157, A-158, A-179, A-190) |
| D6 | Loop-tail / last-record loss | manual | 0 | — | — | — | 0 | 6 | ● 6 findings (A-042, A-080, A-097, A-123, A-182, A-183) |
| D7 | Silent fallbacks | scanned | 177 | 177 | 15 | 162 | 0 | 19 | ● 32 findings (A-002, A-003, A-010, A-022, A-023, A-029, A-040, A-041, A-055, A-060, A-098, A-103, A-104, A-106, A-108, A-110, A-117, A-118, A-119, A-120, A-127, A-128, A-129, A-136, A-141, A-144, A-145, A-146, A-168, A-169, A-170, A-172) |
| D8 | Dead or contradictory logic | manual | 0 | — | — | — | 0 | 62 | ● 62 findings (A-004, A-009, A-011, A-012, A-018, A-019, A-027, A-028, A-032, A-034, A-035, A-037, A-038, A-043, A-044, A-045, A-046, A-047, A-048, A-049, A-062, A-063, A-064, A-065, A-071, A-072, A-073, A-074, A-075, A-081, A-082, A-089, A-099, A-103, A-107, A-109, A-111, A-113, A-124, A-131, A-138, A-139, A-149, A-150, A-151, A-152, A-153, A-162, A-163, A-164, A-165, A-166, A-173, A-175, A-176, A-181, A-184, A-185, A-192, A-193, A-194, A-195) |
| D9 | Resource leaks / unclosed handles | scanned | 55 | 55 | 16 | 39 | 0 | 0 | ● 5 findings (A-068, A-086, A-092, A-100, A-159) |
| S1 | Hardcoded secrets | scanned | 8 | 8 | 1 | 7 | 0 | 5 | ● 6 findings (A-005, A-006, A-007, A-008, A-014, A-096) |
| S2 | Missing authorization check | manual | 0 | — | — | — | 0 | 13 | ● 13 findings (A-015, A-016, A-026, A-033, A-052, A-066, A-076, A-077, A-125, A-132, A-154, A-167, A-197) |
| S3 | Injection (SQL / command / dynamic) | scanned | 1 | 1 | 0 | 1 | 0 | 2 | ● 2 findings (A-053, A-054) |
| total | — | 8 scanned + 4 manual (D3 scanned, 0 candidates) | 1355 | 1355 | 137 | 1218 | 0 | — | 193 judged findings + 4 uncounted observations = 197 rows (A-001…A-197) |

### Coverage-table notes

- `judged/confirmed/dismissed/deferred` are summed from the four merge parts'
  partial-class-sums tables (scanned classes only). Scanned-class judged
  totals reproduce the catalog's candidate totals exactly:
  361 + 751 + 177 + 55 + 8 + 2 + 1 (+0 for D3) = 1355; confirmed 137 +
  dismissed 1218 + deferred 0 = 1355 disposed.
- Manual classes (D1, D6, D8, S2) have no candidates (judged "—"); every
  finding in them was found by reading, per the per-packet manual-hunt
  verdicts in §4.
- `manually-found findings` = findings found by reading rather than candidate
  confirmation. For D1/D6/D8/S2/D3 this is all of the class's findings. For
  scanned classes it is the judge-found excess — the lower bound computed as
  findings minus confirmed candidates per packet, summed (e.g. D7's 19:
  authentication-and-session 3, menu-navigation 1, transaction-posting 6,
  transaction-inquiry 4, customer-data-management 1, transaction-type-
  reference 1, authorization-processing 3; S1's 5: authentication-and-session
  3, user-administration 1, transaction-posting 1). The parts state that
  further findings arise from excavation markers, the manual hunt and full
  reads without flagging each, so scanned-class values in this column are
  lower bounds.
- Findings counts in the verdict column are class attributions: A-103 (D7/D8)
  and A-108 (D2/D7) count toward each of their two classes, so attributions
  sum to 190 over 188 unique catalog-classed findings; the 5 out-of-catalog
  findings (A-084, A-085, A-087, A-088, A-090) and 4 uncounted observations
  (A-186…A-189) sit outside the 12 rows.

## Discrepancies

No part reports a candidate-accounting mismatch: each verifies
confirmed + dismissed + deferred == candidates per packet per class, and the
part totals 254 + 228 + 212 + 661 = 1355 match the catalog. Three recording
notes are carried forward rather than silently fixed:

- Part 3b's findings table carries 20 rows: 16 counted findings plus 4 extra
  observations (X1–X4), which the part's own note declares "outside the
  candidate arithmetic". They are renumbered A-186…A-189 here
  for completeness, marked uncounted, and excluded from class attributions,
  the severity tally and candidate accounting. 193 + 4 = 197 numbered rows.
- Part 3a records a prose-only discrepancy in authorization-processing.j1's
  D4 dismissal prose (the grouped reasons sum to 61 where the class table
  records 59 dismissed; the class table itself is consistent, 2+59+0=61).
  Recorded as-is, not fixed.
- Part 1 notes that card-management.j1 and card-management.j2 read
  overlapping files and independently report the same underlying defects.
  Rows are kept verbatim per merge instructions; the identified pairs are
  A-032 = A-043 (CVV destroyed on update), A-033 = A-052 (no authorization
  check), A-035 ≈ A-044 (subscript-0 on ENTER), A-034 ≈ A-045 (stray `I`
  operand), A-036 = A-050 + A-051 (dead paragraphs), A-037 overlaps A-046 +
  A-049 (dead-declaration debris), and A-031/A-054 cover complementary halves
  of the unvalidated expiry-day defect. Deduplication is left to the
  consumer. Part 1 also notes card-management.j1's out-of-class observations
  were judged once, by card-management.j2, as A-039 and A-040.

## Findings catalog (A-001 … A-197)

Global renumbering of the four parts' findings in stable order: part 1 rows
first (A-001…A-066), then part 2 (A-067…A-141), part 3a (A-142…A-177), part
3b (A-178…A-197). Anchors and statements are copied from the parts verbatim;
trimming is cosmetic only. Severity tally and per-class counts follow the
table.

| id | class | severity | glyph | unit | anchors | statement |
|---|---|---|---|---|---|---|
| A-001 | D5 | LOW | ● | authentication-and-session | app/cbl/COSGN00C.cbl:188-190 app/cpy/CSDAT01Y.cpy:30-35 app/bms/COSGN00.bms:47-51 | The sign-on header date is displayed as mm/dd/yy: WS-CURDATE-YEAR(3:2) truncates the century of FUNCTION CURRENT-DATE for the 8-char CURDATE field — display-only (no century arithmetic or comparison on the yy value in this unit), but the 4-digit year is discarded on screen. |
| A-002 | D7 | MEDIUM | ● | authentication-and-session | app/cbl/COSGN00C.cbl:110-115 app/cbl/COSGN00C.cbl:217-221 | The sign-on's CICS RECEIVE captures RESP/RESP2 (WS-RESP-CD/WS-REAS-CD) but nothing evaluates them before the USRSEC READ overwrites both, so a failed receive (e.g. MAPFAIL) silently proceeds on stale/uninitialized COSGN0AI — and because CICS working storage persists across tasks in the region, stale input can be a previous user's typed ID/password. |
| A-003 | D7 | LOW | ● | authentication-and-session | app/cbl/COSGN00C.cbl:91-94 app/cbl/COSGN00C.cbl:118-127 app/cbl/COSGN00C.cbl:241-256 app/cbl/COSGN00C.cbl:151-157 | Every re-send path (invalid key, empty User ID/Password, wrong password, read error) SENDs COSGN0AO without the MOVE LOW-VALUES that only the EIBCALEN=0 first-entry path performs (80-82), so output fields not rewritten by POPULATE-HEADER-INFO/ERRMSGO — notably USERIDO/PASSWDO — are sent from uninitialized working storage. |
| A-004 | D8 | LOW | ● | authentication-and-session | app/cbl/COSGN00C.cbl:44 app/cbl/COSGN00C.cbl:92 app/cbl/COSGN00C.cbl:114 app/cbl/COSGN00C.cbl:218 app/cbl/COSGN00C.cbl:248 app/cbl/COSGN00C.cbl:253 | Dead stores: WS-REAS-CD is written twice (RECEIVE 114, READ 218) and never read, and the WS-ERR-FLG 'Y' writes at 92, 248, 253 have no subsequent reader (the only reader, IF NOT ERR-FLG-ON at 138, executes before all three on every flow). |
| A-005 | S1 | HIGH | ● | authentication-and-session | app/cbl/COSGN00C.cbl:211-223 app/cpy/CSUSR01Y.cpy:21 | Credentials are stored and compared in clear text: the typed password is checked by plain equality (SEC-USR-PWD = WS-USER-PWD) against the field read straight from the USRSEC VSAM record (SEC-USR-PWD PIC X(08)) — no hash or salt anywhere in the sign-on path. |
| A-006 | S1 | HIGH | ● | authentication-and-session | app/jcl/DUSRSECJ.jcl:35-44 | All 10 seed accounts (ADMIN001-005 type 'A', USER0001-0005 type 'U') share the literal plaintext password 'PASSWORD' hardcoded as in-stream JCL data, so anyone who knows the seed file can sign on as any user, including admins. |
| A-007 | S1 | MEDIUM | ● | authentication-and-session | app/cbl/COSGN00C.cbl:132-136 | The password is upper-cased (FUNCTION UPPER-CASE) before comparison, making credential matching case-insensitive and further shrinking the effective keyspace of the 8-char plaintext password. |
| A-008 | S1 | MEDIUM | ● | authentication-and-session | app/cbl/COSGN00C.cbl:241-256 | No attempt counter, lockout or delay on failed sign-on: the wrong-password and user-not-found paths simply re-send the screen, so online guessing is unlimited. |
| A-009 | D8 | LOW | ● | authentication-and-session | app/cbl/COSGN00C.cbl:64-67 app/cbl/COSGN00C.cbl:80 app/cbl/COSGN00C.cbl:98-102 | Linkage DFHCOMMAREA/LK-COMMAREA is declared but never referenced in the procedure division: the incoming commarea content is never moved to CARDDEMO-COMMAREA (only EIBCALEN is consumed as the first-entry discriminator), so the RETURN at 98-102 sends back a mostly-fresh commarea whose CDEMO-USER-ID is set at 132-136 even on failed attempts. |
| A-010 | D7 | LOW | ● | authentication-and-session | app/cbl/COSGN00C.cbl:227 app/cbl/COSGN00C.cbl:230-240 | SEC-USR-TYPE is never validated: any value other than 'A' silently routes to the non-admin menu COMEN01C — fail-closed, but unexpected values are neither rejected nor logged. |
| A-011 | D8 | LOW | ● | authentication-and-session | app/bms/COSGN00.bms:70-74 app/cbl/COSGN00C.cbl:196 | The map defines CURTIME as LENGTH=9 with INITIAL='Ahh:mm:ss' (a leading AM/PM marker position), but the program only moves the 8-char 24-hour WS-CURTIME-HH-MM-SS into the 9-char CURTIMEO, leaving a trailing blank — the designed AM/PM indicator is never written. |
| A-012 | D8 | LOW | ● | authentication-and-session | app/cpy/COTTL01Y.cpy:23-24 app/cpy/CSMSG01Y.cpy:18-19 app/cbl/COSGN00C.cbl:89 | CCDA-THANK-YOU ('...CCDA application...') is referenced nowhere in app/ outside its own definition (grep-verified), while the PF3 exit uses the near-duplicate CCDA-MSG-THANK-YOU ('...CardDemo application...') — one dead, near-duplicate constant. |
| A-013 | D4 | LOW | ● | user-administration | app/cpy/COADM02Y.cpy:56 app/cbl/COADM01C.cbl:241-264 app/bms/COADM01.bms:80-139 | Admin-menu capacity is inconsistently capped: the option table holds 9 entries (CDEMO-ADMIN-OPT OCCURS 9) while the count field is PIC 9(02) (nothing structural stops CDEMO-ADMIN-OPT-COUNT > 9, which would subscript past the table), the builder fills at most 10 rows (WHEN 10 → OPTN010O, WHEN OTHER drops silently), and the map defines 12 option fields — as-is with VALUE 6 nothing overflows, but the four limits (9/10/12/6-validated) are mutually inconsistent. |
| A-014 | S1 | HIGH | ● | user-administration | app/cbl/COUSR01C.cbl:157-159 app/cbl/COUSR01C.cbl:240-248 app/cbl/COUSR02C.cbl:227-229 app/cbl/COUSR02C.cbl:360-366 | The screen-entered password is moved verbatim into SEC-USR-PWD and written (WRITE) / rewritten (REWRITE) to the USRSEC VSAM dataset unencrypted — credentials stored in cleartext (context: 8-byte field per app/cpy/CSUSR01Y.cpy:21). |
| A-015 | S2 | HIGH | ● | user-administration | app/cbl/COADM01C.cbl:86-96 app/cbl/COUSR00C.cbl:110-119 app/cbl/COUSR01C.cbl:78-87 app/cbl/COUSR02C.cbl:90-105 app/cbl/COUSR03C.cbl:90-105 | None of the five programs (admin menu + list/add/update/delete user) checks the operator's role: entry is gated only by EIBCALEN≠0, i.e. any commarea carried over from an ordinary signon, so the user-administration CRUD is reachable by a non-admin via CA00/CU00–CU03; the commarea's role field CDEMO-USER-TYPE is copied in and never tested (only reference in the unit is a commented-out move, app/cbl/COUSR01C.cbl:173) — whether external CICS/RACF transaction security gates these transids is outside the corpus. |
| A-016 | S2 | HIGH | ● | user-administration | app/cbl/COUSR01C.cbl:142-147 app/cbl/COUSR01C.cbl:158 app/cbl/COUSR02C.cbl:204-209 app/cbl/COUSR02C.cbl:231-234 | USRTYPE is validated only as non-blank on user-create and user-update — any character is accepted, so an operator reaching the add/update screens can mint an 'A' (Admin) account despite the documented domain 'A=Admin, U=User' (app/bms/COUSR01.bms:150). |
| A-017 | D1 | LOW | ● | user-administration | app/cbl/COADM01C.cbl:141-157 app/cbl/COADM01C.cbl:270-283 app/cpy/COADM02Y.cpy:26-53 | The "This option is not installed" fall-through executes only when a table entry's PGMNAME starts with 'DUMMY', but no entry in COADM02Y produces that sentinel — the branch is dead as-is; the real missing-program case (options 5/6 → COTRLIC/COTRTUPC, absent from the corpus) is instead handled by the PGMIDERR handler. |
| A-018 | D8 | LOW | ● | user-administration | app/cbl/COUSR03C.cbl:45-47 app/cbl/COUSR03C.cbl:85 app/cbl/COUSR03C.cbl:54-56 | WS-USR-MODIFIED (with 88s) and CDEMO-CU03-NEXT-PAGE-FLG (with 88s) are declared and SET USR-MODIFIED-NO is performed, but nothing in COUSR03C ever reads them — dead flags copy-pasted from COUSR02C. |
| A-019 | D8 | LOW | ● | user-administration | app/cbl/COUSR00C.cbl:56-64 | WS-USER-DATA (USER-REC OCCURS 10 TIMES with USER-SEL/USER-ID/USER-NAME/USER-TYPE) is never referenced in the procedure division — dead storage; the working page size is actually enforced by the map's 10 rows and the loop literals (COUSR00C.cbl:293,300,352,354). |
| A-020 | D4 | MEDIUM | ● | menu-navigation | app/cpy/COMEN02Y.cpy:21 app/cpy/COMEN02Y.cpy:93-94 app/cbl/COMEN01C.cbl:128 app/cbl/COMEN01C.cbl:265 | CDEMO-MENU-OPT is declared OCCURS 12 (12×46=552 bytes) over CDEMO-MENU-OPTIONS-DATA initialized with only 11 entries (11×46=506 bytes), so slot 12 is undefined overlay storage guarded solely by the hardcoded CDEMO-MENU-OPT-COUNT VALUE 11 checks — any future use of slot 12 (count bump or direct index, e.g. option 12 reaching the subscript at COMEN01C.cbl:137) reads garbage program names/usertype. |
| A-021 | D5 | LOW | ● | menu-navigation | app/bms/COMEN01.bms:47-51 app/cbl/COMEN01C.cbl:249 app/cbl/COMEN01C.cbl:251 | The menu header displays a century-ambiguous 2-digit year (CURDATE INITIAL 'mm/dd/yy'; MOVE WS-CURDATE-YEAR(3:2) truncates the 4-digit CURRENT-DATE year), which is display-only in this unit — no arithmetic, persistence, or century decision consumes it. |
| A-022 | D7 | MEDIUM | ● | menu-navigation | app/cbl/COMEN01C.cbl:147-168 app/cbl/COMEN01C.cbl:177-187 | The WHEN OTHER dispatch (the live path for options 1-10) XCTLs to the table's program name with no existence check, while the COPAUS0C branch alone performs EXEC CICS INQUIRE PROGRAM ... NOHANDLE and shows a graceful 'is not installed' message on failure — a missing target program on any other option is left to CICS default PGMIDERR handling (task abend) instead. |
| A-023 | D7 | LOW | ● | menu-navigation | app/cbl/COMEN01C.cbl:274-301 | BUILD-MENU-OPTIONS ends in WHEN OTHER → CONTINUE, silently discarding any menu row whose index exceeds 12 — unreachable as-is (CDEMO-MENU-OPT-COUNT is 11) but a count/table mismatch would make entries vanish from the screen without any error. |
| A-024 | D4 | MEDIUM | ● | menu-navigation | app/cbl/COMEN01C.cbl:127-134 app/cbl/COMEN01C.cbl:136-137 app/cbl/COMEN01C.cbl:145 | After a failed option validation the code only sets ERR-FLG-ON and re-sends the screen, but the admin check at :136-137 still evaluates CDEMO-MENU-OPT-USRTYPE(WS-OPTION) before the ERR-FLG-ON guard at :145, indexing the 12-slot table with a WS-OPTION that just failed validation (0, 13-99, or non-numeric) — out-of-range subscript (abend under SSRANGE, wild read otherwise) for any user whose CDEMO-USER-TYPE is 'U'. |
| A-025 | D1 | LOW | ● | menu-navigation | app/cbl/COMEN01C.cbl:169-176 app/cpy/COMEN02Y.cpy:28-89 | The WHEN CDEMO-MENU-OPT-PGMNAME(...)(1:5)='DUMMY' branch is unreachable as-is — all 11 table entries carry real program names, none starting with 'DUMMY' — and its message also concatenates without a separating space ('This option Transactionis coming soon ...' via DELIMITED BY SPACE + 'is coming soon ...'). |
| A-026 | S2 | HIGH | ● | menu-navigation | app/cbl/COMEN01C.cbl:136-143 app/cpy/COMEN02Y.cpy:69-72 app/cpy/COMEN02Y.cpy:29-90 app/cbl/COMEN01C.cbl:184-187 | The only role check before routing — CDEMO-USRTYP-USER AND CDEMO-MENU-OPT-USRTYPE(WS-OPTION)='A' — can never fire because every option in COMEN02Y is marked 'U', so 'Transaction Add' (whose commented-out label at COMEN02Y.cpy:69 reads 'Transaction Add (Admin Only)') XCTLs to COTRN02C for regular users; whether COTRN02C re-checks the role is outside this unit's files. |
| A-027 | D8 | LOW | ● | menu-navigation | app/cbl/COMEN01C.cbl:179-180 | MOVE WS-PGMNAME TO CDEMO-FROM-PROGRAM executes twice consecutively (:179-180), a dead duplicate store evidently left behind when the WS-USER-ID/SEC-USR-TYPE moves were commented out (:181-182). |
| A-028 | D8 | LOW | ● | menu-navigation | app/cbl/COMEN01C.cbl:39 app/cbl/COMEN01C.cbl:58 app/cbl/COMEN01C.cbl:182 | WS-USRSEC-FILE VALUE 'USRSEC  ' and the COPY CSUSR01Y record layout are dead in this program — no SEC-* field is referenced outside the comment at :182 — leftovers of signon-era logic. |
| A-029 | D7 | LOW | ● | menu-navigation | app/cbl/COMEN01C.cbl:227-233 app/cbl/COMEN01C.cbl:43-44 | RECEIVE-MENU-SCREEN captures RESP(WS-RESP-CD)/RESP2(WS-REAS-CD) but no code ever inspects them, so a failed map RECEIVE proceeds with a stale COMEN1AI input area instead of handling the condition (ignored return code). |
| A-030 | D5 | LOW | ● | card-management | app/bms/COCRDLI.bms:51 app/bms/COCRDSL.bms:51 app/bms/COCRDUP.bms:51 app/cbl/COCRDLIC.cbl:656 app/cbl/COCRDLIC.cbl:658 app/cbl/COCRDSLC.cbl:441 app/cbl/COCRDSLC.cbl:443 app/cbl/COCRDUPC.cbl:1066 app/cbl/COCRDUPC.cbl:1068 | Screen header date is cut to a 2-digit year (MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY into the 8-char 'mm/dd/yy' CURDATE field) in all three programs/maps; display-only — the 4-digit year (CSDAT01Y WS-CURDATE-YEAR PIC 9(04)) and expiry years are kept 4-digit, so the century is ambiguous to the operator only, never to logic. |
| A-031 | D5 | MEDIUM | ● | card-management | app/cbl/COCRDUPC.cbl:621 app/cbl/COCRDUPC.cbl:896-899 app/cbl/COCRDUPC.cbl:932-935 app/cbl/COCRDUPC.cbl:1467-1474 | The persisted expiry date is STRING-built from independently edited parts — month (88 VALID-MONTH 1-12 on a numeric redefine, no IS NUMERIC first), year (88 VALID-YEAR 1950 THRU 2099), and a day received at 621 without the '*'/SPACES/LOW-VALUES normalization every other received field gets and without any edit — and the assembled YYYY-MM-DD is never checked for calendar validity or against the current date, so dates like 2026-02-31 or already-dead expiries can be committed. |
| A-032 | D8 | HIGH | ● | card-management | app/cbl/COCRDUPC.cbl:306 app/cbl/COCRDUPC.cbl:586 app/cbl/COCRDUPC.cbl:1464-1465 | CCUP-NEW-CVV-CD is only ever cleared (INITIALIZE at 586, declaration 306) and never loaded with the card's CVV, yet 1464-1465 moves it into CARD-UPDATE-CVV-CD for the REWRITE — every successful card update overwrites the stored 3-digit CVV with spaces. |
| A-033 | S2 | HIGH | ● | card-management | app/cbl/COCRDLIC.cbl:5-7 app/cbl/COCRDLIC.cbl:320 app/cbl/COCRDLIC.cbl:1382-1405 app/cbl/COCRDSLC.cbl:783-791 app/cbl/COCRDUPC.cbl:1427-1483 | No authorization/role check exists in any of the three programs — CDEMO-USRTYP-* is only ever SET (e.g. COCRDLIC.cbl:320), never tested — so any signed-on user can list all cards (contradicting COCRDLIC's own header: non-admins should get only their ACCT's cards), view any card, and READ UPDATE/REWRITE any card record. |
| A-034 | D8 | MEDIUM | ● | card-management | app/cbl/COCRDLIC.cbl:790 | A stray token `I` sits on its own line inside the row-4 branch of 1250-SETUP-ARRAY-ATTRIBS between MOVE and ELSE — not a valid COBOL statement, so the source as written cannot compile. |
| A-035 | D8 | MEDIUM | ● | card-management | app/cbl/COCRDLIC.cbl:94 app/cbl/COCRDLIC.cbl:518 app/cbl/COCRDLIC.cbl:546 app/cbl/COCRDLIC.cbl:1097 | The WHEN ENTER conditions dereference WS-EDIT-SELECT(I-SELECTED) while I-SELECTED can still be 0 (set at 1097, only overwritten when a row passes the SELECT-OK edit) — an out-of-range subscript on ENTER with no row selected; the intended guard 88 DETAIL-WAS-REQUESTED (VALUES 1 THRU 7, line 94) is declared but never referenced. |
| A-036 | D1 | LOW | ● | card-management | app/cbl/COCRDLIC.cbl:1422 app/cbl/COCRDLIC.cbl:1441 app/cbl/COCRDSLC.cbl:779 app/cbl/COCRDSLC.cbl:820 | Unreferenced dead paragraphs (grep-verified per compile unit): COCRDLIC SEND-PLAIN-TEXT:1422 and SEND-LONG-TEXT:1441 (no PERFORM anywhere in COCRDLIC), COCRDSLC 9150-GETCARD-BYACCT:779 (a complete alternate-index read, never performed) and SEND-LONG-TEXT:820. |
| A-037 | D8 | LOW | ● | card-management | app/cbl/COCRDLIC.cbl:439-445 app/cbl/COCRDSLC.cbl:177 app/cbl/COCRDUPC.cbl:233 app/cbl/COCRDUPC.cbl:1101-1102 app/cbl/COCRDLIC.cbl:246 app/cbl/COCRDSLC.cbl:63 app/cbl/COCRDUPC.cbl:81 | Copy-paste/dead-declaration debris: WHEN CCARD-AID-PFK07 AND CA-FIRST-PAGE duplicated identically (first branch empty) in COCRDLIC:439-445; LIT-CCLISTMAP holds 'CCRDSLA' (the DETAIL map name, not the list map 'CCRDLIA') and is never used in COCRDSLC:177 / COCRDUPC:233; MOVE LOW-VALUES lists CRDNAMEO twice (COCRDUPC:1101-1102); WS-RETURN-FLAG declared but never set/read in all three programs. |
| A-038 | D8 | LOW | ● | card-management | app/cbl/COCRDLIC.cbl:755-759 app/cbl/COCRDLIC.cbl:768-771 | The row-1 select-error branch in 1250-SETUP-ARRAY-ATTRIBS omits the MOVE -1 cursor reposition that rows 2-7 apply (instead inserting a '*' placeholder), so a row-1 error leaves the cursor unset unlike identical errors on other rows. |
| A-039 | D4 | MEDIUM | ● | card-management | app/cbl/COCRDLIC.cbl:237 app/cbl/COCRDLIC.cbl:492 app/cbl/COCRDLIC.cbl:508 | Page counter WS-CA-SCREEN-NUM is PIC 9(1) yet incremented per page-down (ADD +1), so on the 10th page it wraps 9→0 and the page-up SUBTRACT then derails (0−1→9), after which CA-FIRST-PAGE (VALUE 1) never matches again and the first-page guard is permanently lost. |
| A-040 | D7 | MEDIUM | ● | card-management | app/cbl/COCRDLIC.cbl:1308 app/cbl/COCRDLIC.cbl:1361 | Neither EVALUATE WS-RESP-CD in 9100-READ-BACKWARDS (priming read and loop) has an ENDFILE branch, so end-of-browse on page-up falls into WHEN OTHER and is formatted/displayed as a generic "File Error: READ on CARDDAT returned RESP ..." instead of a clean end-of-browse (confirms candidates 1308 and 1361). |
| A-041 | D7 | LOW | ◐ | card-management | app/cbl/COCRDUPC.cbl:999 app/cbl/COCRDUPC.cbl:1445 | After 9200-WRITE-PROCESSING the inner WHEN OTHER defaults to CCUP-CHANGES-OKAYED-AND-DONE ("Changes committed") for any WS-RETURN-MSG state other than the three failure texts, so a lock failure whose message was suppressed by the IF WS-RETURN-MSG-OFF guard would be reported as success (confirms candidate 999). |
| A-042 | D6 | HIGH | ● | card-management | app/cbl/COCRDLIC.cbl:1294 app/cbl/COCRDLIC.cbl:1307 app/cbl/COCRDLIC.cbl:1346 app/cbl/COCRDLIC.cbl:1353 | The priming READPREV in 9100-READ-BACKWARDS reads the record immediately preceding the start key but only decrements the counter and discards it, so every page-up drops the previous page's boundary record (window shifted one back); at the file head the loop then exits via the misreported ENDFILE with row 1 empty and WS-CA-FIRST-CARDKEY stale (its update at 1347-1353 never runs), after which PF7 on "page 1" re-reads forward from the stale key and displays page 2. |
| A-043 | D8 | HIGH | ● | card-management | app/cbl/COCRDUPC.cbl:306 app/cbl/COCRDUPC.cbl:586 app/cbl/COCRDUPC.cbl:1464 app/cbl/COCRDUPC.cbl:1465 | CCUP-NEW-CVV-CD is only ever set by INITIALIZE CCUP-NEW-DETAILS (→ SPACES) and never populated from any map input, yet 1464-1465 make it the sole source of the CVV written into the record, so every successful update destroys the card's stored CVV. |
| A-044 | D8 | MEDIUM | ● | card-management | app/cbl/COCRDLIC.cbl:1097 app/cbl/COCRDLIC.cbl:518 app/cbl/COCRDLIC.cbl:546 app/cbl/COCRDLIC.cbl:94 | With no row selected I-SELECTED stays 0, but the ENTER branches evaluate VIEW-REQUESTED-ON(I-SELECTED)/UPDATE-REQUESTED-ON(I-SELECTED) — an out-of-range subscript read on WS-EDIT-SELECT(0); the 88 DETAIL-WAS-REQUESTED (VALUES 1 THRU 7) that should guard this is never evaluated. |
| A-045 | D8 | LOW | ● | card-management | app/cbl/COCRDLIC.cbl:789 app/cbl/COCRDLIC.cbl:790 | A stray operand makes the sentence read MOVE DFHBMPRO TO CRDSEL4A OF CCRDLIAI I, so the attribute byte is also moved into subscript I (apparent typo for END-IF) — benign today only because later loops re-initialize I. |
| A-046 | D8 | LOW | ● | card-management | app/cbl/COCRDLIC.cbl:439 app/cbl/COCRDLIC.cbl:444 app/cbl/COCRDUPC.cbl:1101 app/cbl/COCRDUPC.cbl:1102 | Editing artifacts: the dispatch EVALUATE carries the same WHEN condition twice in one branch (439-440 and 444-445, second clause redundant), and 3200's MOVE lists destination CRDNAMEO twice (1101-1102). |
| A-047 | D8 | LOW | ◐ | card-management | app/cbl/COCRDSLC.cbl:764 app/cbl/COCRDUPC.cbl:1404 | In both file-error branches the SET FLG-ACCTFILTER-NOT-OK is wrapped in IF WS-RETURN-MSG-OFF — an unrelated condition — so the account field is not highlighted red when another message is already pending. |
| A-048 | D8 | LOW | ● | card-management | app/cbl/COCRDLIC.cbl:1142 app/cbl/COCRDLIC.cbl:1194 app/cbl/COCRDLIC.cbl:490 app/cbl/COCRDSLC.cbl:374 | Set-but-never-read items: MORE-RECORDS-TO-READ is SET at 1142/1288 but no loop tests it (both loops test READ-LOOP-EXIT); WS-CA-FIRST/LAST-CARD-ACCT-ID are written at 1174-1175, 1194, 1212-1213, 1236-1237, 1350-1351 while every reader is commented out (448, 475, 490, 506, 576); COCRDSLC's WHEN OTHER writes ABEND-CULPRIT/CODE/REASON (374-376) then PERFORMs SEND-PLAIN-TEXT, which neither displays them nor abends. |
| A-049 | D8 | LOW | ● | card-management | app/cbl/COCRDSLC.cbl:177 app/cbl/COCRDUPC.cbl:233 app/cbl/COCRDSLC.cbl:157 app/cbl/COCRDUPC.cbl:213 | Dead storage/literals: COCRDLIC 99-107 (CARD-ACCT-ID-X/N, CARD-CVV-CD-X/N), 130-132, 246-248; COCRDSLC 54, 63-65, 73-92 (whole CICS-OUTPUT-EDIT-VARS except the expiry redefines), 173-178; COCRDUPC 47, 104-123, 229-250 — notably LIT-CCLISTMAP VALUE 'CCRDSLA' (the detail map's name, not the list map 'CCRDLIA') in both COCRDSLC:177-178 and COCRDUPC:233-234 (unused, so latent), and 88 CODING-TO-BE-DONE never set in either program. |
| A-050 | D1 | LOW | ● | card-management | app/cbl/COCRDSLC.cbl:779 app/cbl/COCRDSLC.cbl:810 | 9150-GETCARD-BYACCT (read via alternate index CARDAIX by account) is never PERFORMed — the entire read-by-account path is unreachable, the detail screen can only fetch by card number. |
| A-051 | D1 | LOW | ● | card-management | app/cbl/COCRDLIC.cbl:1422 app/cbl/COCRDLIC.cbl:1441 | SEND-PLAIN-TEXT (1422-1434) and SEND-LONG-TEXT (1441-1453) are never PERFORMed — dead debug leftovers (header: "Dont use in production"). |
| A-052 | S2 | HIGH | ● | card-management | app/cbl/COCRDLIC.cbl:5 app/cbl/COCRDLIC.cbl:320 app/cbl/COCRDUPC.cbl:464 app/cbl/COCRDUPC.cbl:1427 app/cbl/COCRDUPC.cbl:1478 | No authorization check anywhere in the unit: CDEMO-USRTYP is only ever SET unconditionally to USER (COCRDLIC 320/388/466/522/550; COCRDSLC 326; COCRDUPC 464) and never tested, and COCRDUPC issues READ UPDATE + REWRITE on card records with no role gate — although COCRDLIC's header (5-7) promises admin vs non-admin listing behavior that does not exist. |
| A-053 | S3 | HIGH | ● | card-management | app/cbl/COCRDUPC.cbl:1380 app/cbl/COCRDUPC.cbl:1425 app/cbl/COCRDUPC.cbl:1463 app/cbl/COCRDUPC.cbl:1503 | The update reads the record by card number only and writes CC-ACCT-ID-N into the record's account id without ever comparing the record's own CARD-ACCT-ID (never referenced in COCRDUPC; 9300 checks only CVV/name/expiry/status), so entering any account number together with an existing card number silently reassigns the card to that account. |
| A-054 | S3 | MEDIUM | ◐ | card-management | app/cbl/COCRDUPC.cbl:621 app/cbl/COCRDUPC.cbl:1123 app/cbl/COCRDUPC.cbl:1471 | The expiry day is received without the '*'/'SPACES' guard every other field has (621), has no edit paragraph (the ladder validates name/status/month/year only), is displayed as the OLD value while changes are pending (1123), yet the NEW value is STRINGed into the record on update (1471) — the day written is neither validated nor the value shown (modifiability depends on the BMS default attribute, outside this packet). |
| A-055 | D7 | MEDIUM | ◐ | card-management | app/cbl/COCRDLIC.cbl:963 app/cbl/COCRDSLC.cbl:597 app/cbl/COCRDUPC.cbl:579 app/cbl/COCRDLIC.cbl:1129 | RESP codes are captured but never tested on RECEIVE MAP (COCRDLIC 963-967, COCRDSLC 597-602, COCRDUPC 579-584), SEND MAP (COCRDLIC 939-946, COCRDSLC 569-576, COCRDUPC 1329-1336) and STARTBR (COCRDLIC 1129-1136, 1273-1280), so a failed RECEIVE (e.g. MAPFAIL) silently continues with stale map input. |
| A-056 | D5 | HIGH | ● | account-management | app/cbl/COACTUPC.cbl:1479-1481 app/cbl/COACTUPC.cbl:1491-1493 app/cbl/COACTUPC.cbl:1504-1506 app/cbl/COACTUPC.cbl:1534-1543 app/cbl/COACTUPC.cbl:4232 | All four date "edits" PERFORM EDIT-DATE-CCYYMMDD, a stub (app/cpy/CSUTLDPY.cpy:18-20, COPY'd at 4232) that only SETs WS-EDIT-DATE-IS-INVALID and never invokes EDIT-YEAR-CCYY/EDIT-MONTH/EDIT-DAY/EDIT-DAY-MONTH-YEAR/EDIT-DATE-LE — no numeric/month/day/leap/century/future check ever runs and INPUT-ERROR is never set by a date edit, so garbage open/expiry/reissue/DOB dates are confirmed on F5 and persisted to ACCTDAT/CUSTDAT via 3976-4000/4047-4052; side effect: the stub's '000' flags render every date field red via CSSETATY (3214-3277). |
| A-057 | D5 | LOW | ● | account-management | app/cbl/COACTUPC.cbl:2682-2684 app/cbl/COACTVWC.cbl:445-447 app/bms/COACTUP.bms:47-51 app/bms/COACTVW.bms:47-51 | Both online screens display the current date as MM/DD/YY by truncating the 4-digit year to its last two digits (WS-CURDATE-YEAR(3:2) → WS-CURDATE-YY) into 8-char CURDATE fields — century discarded, display-only, no windowing/arithmetic on it. |
| A-058 | D5 | LOW | ● | account-management | app/cbl/COACTUPC.cbl:746-751 app/cbl/COACTUPC.cbl:837-842 | Commarea fields ACUP-OLD/NEW-CUST-DOB-YYYY-MM-DD are PIC X(08) holding separator-less YYYYMMDD despite the -YYYY-MM-DD name (10-char connotation) — a layout trap; current positional uses (1534-1536, 4174-4179) match the 8-byte reality, so behavior is consistent today. |
| A-059 | D5 | LOW | ◐ | account-management | app/cpy/CODATECN.cpy:28-34 | CODATECN-2INP (type-2 = YYYY-MM-DD input) names its positions 9-10 "CODATECN-2YY" (2-digit-year connotation) though they receive the DAY — layout adapted from an MM/DD/YY design; consumer COBDATFT (assembler) is outside this packet, so misbehavior cannot be confirmed here. |
| A-060 | D7 | MEDIUM | ● | account-management | app/cbl/COACTUPC.cbl:2606-2615 app/cbl/COACTUPC.cbl:3936-3942 app/cbl/COACTUPC.cbl:2968-2969 | The post-write EVALUATE lists lock-acct/update-failed/record-changed but its WHEN OTHER turns the one unlisted failure, COULD-NOT-LOCK-CUST-FOR-UPDATE (set at 3936-3942), into ACUP-CHANGES-OKAYED-AND-DONE — the info line then reads "Changes committed to database" while nothing was written and the user's edits are discarded on state reset. |
| A-061 | D1 | MEDIUM | ● | account-management | app/cbl/COACTVWC.cbl:704 app/cbl/COACTVWC.cbl:792 app/cbl/COACTVWC.cbl:713 app/cbl/COACTVWC.cbl:842 app/cbl/COACTUPC.cbl:3627 app/cbl/COACTUPC.cbl:3719 app/cbl/COACTUPC.cbl:3636 app/cbl/COACTUPC.cbl:3769 | Guards IF DID-NOT-FIND-ACCT-IN-ACCTDAT / DID-NOT-FIND-CUST-IN-CUSTDAT test 88 values on WS-RETURN-MSG whose only SET statements are commented out — the guards are dead, so on an account-master NOTFND (xref found, master inconsistent) the flow continues to the customer read and stores/displays the uninitialized ACCOUNT-RECORD (COACTVWC.cbl:471-491; COACTUPC.cbl:3642→9500). |
| A-062 | D8 | MEDIUM | ● | account-management | app/cbl/CBACT01C.cbl:236-238 | OUT-ACCT-CURR-CYC-DEBIT is populated only when the source debit is zero — and then with literal 2525.00; for non-zero debits it retains the previous record's value (OUT-ACCT-REC is never re-initialized per iteration), so the batch output carries stale debit values across records. |
| A-063 | D8 | LOW | ● | account-management | app/cbl/COACTUPC.cbl:3993-4000 | MOVE ACCT-REISSUE-DATE TO ACCT-UPDATE-REISSUE-DATE is immediately overwritten by the STRING that rebuilds the reissue date from the user's parts — dead statement. |
| A-064 | D8 | MEDIUM | ● | account-management | app/cbl/COACTUPC.cbl:2234-2244 | The phone "all parts blank" test's third group repeats "WS-EDIT-US-PHONE-NUMA EQUAL SPACES" where NUMC is meant (2238-2239), so a phone with blank area code, blank prefix and any line number is silently accepted as a valid empty phone, bypassing validation. |
| A-065 | D8 | LOW | ◐ | account-management | app/cbl/COACTVWC.cbl:408-413 | Paragraph 0000-MAIN-EXIT is defined twice with identical bodies — at minimum redundant/dead text; whether the compiler accepts the duplicate cannot be determined from this packet. |
| A-066 | S2 | MEDIUM | ◐ | account-management | app/cbl/COACTUPC.cbl:880-893 app/cbl/COACTUPC.cbl:3894-3903 app/cbl/COACTUPC.cbl:4065-4091 | COACTUPC takes READ UPDATE locks and REWRITEs account and customer master records with no authorization/user-type check in the transaction — CDEMO-USRTYP is read from the commarea and even SET to USER on exit (947) but never verified on entry; the only gate is the menu's option-table check (app/cbl/COMEN01C.cbl:136, other unit), i.e. client/UI-side only, so transaction CAUP is reachable directly without it. |
| A-067 | D4 | LOW | ● | account-management | app/cbl/CBACT01C.cbl:236-238 app/cbl/CBACT01C.cbl:255-260 | CBACT01C writes magic amounts into derived output records — a real zero debit is replaced by 2525.00 in OUT-ACCT-CURR-CYC-DEBIT and ARRY-ACCT-BAL(1)-(3) balances are seeded with 1005.00/-1025.00/-2500.00 and debits with 1525.00/-2500.00 instead of source data. |
| A-068 | D9 | MEDIUM | ● | account-management | app/cbl/CBACT01C.cbl:336 app/cbl/CBACT01C.cbl:354 app/cbl/CBACT01C.cbl:372 app/cbl/CBACT01C.cbl:388-404 app/cbl/CBACT01C.cbl:156-160 | CBACT01C opens OUT-FILE, ARRY-FILE and VBRC-FILE for output but the only CLOSE in the program is 9000-ACCTFILE-CLOSE, so on the normal path the three output files rely on implicit close at run-unit end (GOBACK) and on any 9999-ABEND-PROGRAM path their buffered records are lost. |
| A-069 | D1 | LOW | ● | account-management | app/cbl/COACTUPC.cbl:3627-3638 app/cbl/COACTUPC.cbl:3719 app/cbl/COACTUPC.cbl:3769 app/cbl/COACTVWC.cbl:704-715 app/cbl/COACTVWC.cbl:792 app/cbl/COACTVWC.cbl:842 | The early-exit guards IF DID-NOT-FIND-ACCT-IN-ACCTDAT / DID-NOT-FIND-CUST-IN-CUSTDAT in both fetch flows are dead conditions — their only producers are commented out, so after a customer NOTFND the flow falls through and 9500-STORE-FETCHED-DATA stores stale/uninitialized CUSTOMER-RECORD fields into ACUP-OLD-* (display then suppressed only because FOUND-CUST-IN-MASTER stays false). |
| A-070 | D1 | LOW | ● | account-management | app/cbl/CBACT01C.cbl:147-154 app/cbl/CBACT02C.cbl:74-81 app/cbl/CBACT03C.cbl:74-81 | The outer `IF END-OF-FILE = 'N'` inside `PERFORM UNTIL END-OF-FILE = 'Y'` is tautological (the flag only takes 'N'/'Y' and the UNTIL test already excludes 'Y'), making its FALSE branch unreachable in all three batch programs. |
| A-071 | D8 | HIGH | ● | account-management | app/cbl/COACTUPC.cbl:418-433 app/cbl/COACTUPC.cbl:4065-4071 app/cpy/CVACT01Y.cpy:15-17 | ACCT-UPDATE-RECORD contradicts the master layout it is REWRITTEn as: it omits ACCT-ADDR-ZIP (10 bytes before ACCT-GROUP-ID in CVACT01Y) and pads with FILLER X(188) instead of X(178), so REWRITE FROM(ACCT-UPDATE-RECORD) writes the new Group Id into the file's ACCT-ADDR-ZIP position (bytes 103–112) and spaces into the file's ACCT-GROUP-ID position (bytes 113–122) — every successful account update corrupts both fields in the ACCTDAT master. |
| A-072 | D8 | MEDIUM | ● | account-management | app/cbl/COACTUPC.cbl:2234-2244 app/cbl/COACTUPC.cbl:4027-4041 | The phone-blank check tests WS-EDIT-US-PHONE-NUMA twice (third conjunct reads `NUMA EQUAL SPACES OR NUMC EQUAL LOW-VALUES` instead of testing NUMC for spaces), so a phone entered as only the line-number part passes as blank/valid and the update STRINGs a malformed "()-…" value into CUST-UPDATE-PHONE-NUM. |
| A-073 | D8 | LOW | ● | account-management | app/cbl/COACTVWC.cbl:546-552 | The cursor-positioning EVALUATE TRUE is vacuous — WHEN FLG-ACCTFILTER-NOT-OK, WHEN FLG-ACCTFILTER-BLANK and WHEN OTHER all execute the identical `MOVE -1 TO ACCTSIDL`, so the discrimination is dead logic. |
| A-074 | D8 | LOW | ● | account-management | app/cbl/COACTVWC.cbl:408-413 app/cbl/COACTVWC.cbl:434 app/cbl/COACTVWC.cbl:441 | COACTVWC duplicates code: paragraph 0000-MAIN-EXIT is declared twice (both copies dead — flow never falls past EXEC CICS RETURN) and 1100-SCREEN-INIT executes `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA` twice with the same result. |
| A-075 | D8 | LOW | ● | account-management | app/cbl/COACTUPC.cbl:3993-4000 | `MOVE ACCT-REISSUE-DATE TO ACCT-UPDATE-REISSUE-DATE` is dead — the STRING that immediately follows overwrites the same target unconditionally. |
| A-076 | S2 | MEDIUM | ● | account-management | app/cbl/COACTUPC.cbl:880-886 app/cbl/COACTUPC.cbl:921-1004 app/cbl/COACTUPC.cbl:947 app/cbl/COACTUPC.cbl:3894-4103 | COACTUPC (transaction CAUP) locks and REWRITEs the account and customer masters with no role or signed-on-session check anywhere in the program — EIBCALEN=0 entry initializes an empty commarea and proceeds to the update screen, the only CDEMO-USRTYP reference is the exit-time SET at :947, and the app's only role gate (menu option filter, Account Update is 'U') is bypassable by direct transid entry. |
| A-077 | S2 | LOW | ● | account-management | app/cbl/COACTUPC.cbl:947 app/cbl/COACTVWC.cbl:344 | Both programs force `SET CDEMO-USRTYP-USER TO TRUE` into the shared commarea on PF3 exit, silently downgrading an admin session so the runtime role field diverges from the persisted SEC-USR-TYPE and the menu's admin-only filter later denies legitimately-admin functions (no elevation possible, effect bounded to menu filtering — all current menu options are 'U'). |
| A-078 | D4 | MEDIUM | ◐ | interest-calculation | app/cbl/CBACT04C.cbl:173 app/cbl/CBACT04C.cbl:474-480 app/jcl/INTCALC.jcl:22 | TRAN-ID uniqueness rests on the 10-byte PARM string plus a run-local PIC 9(06) suffix incremented without ON SIZE ERROR: the suffix saturates at 999999 (overflow behavior compiler-defined) and resets to 0 every run, so two same-day runs with the same PARM produce colliding TRAN-IDs. |
| A-079 | D1 | HIGH | ● | interest-calculation | app/cbl/CBACT04C.cbl:188-222 app/cbl/CBACT04C.cbl:137 app/cbl/CBACT04C.cbl:340 | The loop's ELSE branch (:219-221) is dead code: PERFORM UNTIL is test-before and the only writer of END-OF-FILE='Y' (:340) sits inside the THEN path, so no iteration can enter the body with the flag already 'Y' — the final PERFORM 1050-UPDATE-ACCOUNT there can never execute. |
| A-080 | D6 | HIGH | ● | interest-calculation | app/cbl/CBACT04C.cbl:200 app/cbl/CBACT04C.cbl:219-221 app/cbl/CBACT04C.cbl:352-356 | The final account's control-break flush never runs (dead ELSE, A-079): at EOF the last account's WS-TOTAL-INT is never added to ACCT-CURR-BAL and its ACCT-CURR-CYC-CREDIT/DEBIT are not reset — the last account of every run is silently skipped on the money path. |
| A-081 | D8 | LOW | ● | interest-calculation | app/cbl/CBACT04C.cbl:172 app/cbl/CBACT04C.cbl:192 | WS-RECORD-COUNT is incremented per record but never read anywhere in the program — dead counter. |
| A-082 | D8 | LOW | ◐ | interest-calculation | app/cbl/CBACT04C.cbl:177 app/cbl/CBACT04C.cbl:476-480 | PARM-LENGTH is declared in LINKAGE but never checked; PARM-DATE is consumed at its full 10-byte declared size in the TRAN-ID STRING, so a short or missing EXEC PARM propagates uninitialized trailing bytes into every TRAN-ID of the run. |
| A-083 | D3 | MEDIUM | ● | interest-calculation | app/cbl/CBACT04C.cbl:518-520 app/cbl/CBACT04C.cbl:216 | 1400-COMPUTE-FEES is an empty stub ("To be implemented") PERFORMed on the money path: fees are never computed, and the PERFORM sits inside IF DIS-INT-RATE NOT = 0, so future fee logic would never run for zero-rate rows. |
| A-084 | OTHER:data-exposure | LOW | ● | interest-calculation | app/cbl/CBACT04C.cbl:193 | Every TCATBALF record (account IDs + category balances) is DISPLAYed to SYSOUT, dumping customer financial data to the job log. |
| A-085 | OTHER:money-trunc | MEDIUM | ● | interest-calculation | app/cbl/CBACT04C.cbl:464-465 | The interest COMPUTE has no ROUNDED phrase: each row's interest truncates (never rounds) to 2 decimals, systematically under-crediting fractions of a cent per category row. |
| A-086 | D9 | MEDIUM | ◐ | interest-calculation | app/cbl/CBACT04C.cbl:224-228 app/cbl/CBACT04C.cbl:236-322 app/cbl/CBACT04C.cbl:522-611 app/cbl/CBACT04C.cbl:628-632 | All five files are closed only on the normal path (:224-228); every I/O error path (OPEN :236-322, READ/REWRITE/WRITE, CLOSE :522-611) terminates through 9999-ABEND-PROGRAM → CEE3ABD (:632) without executing any CLOSE — buffered TRANSACT-FILE output already written is lost while committed VSAM account REWRITEs (:356, :500) persist: posted interest without its transaction records, no rollback. |
| A-087 | OTHER:diagnostics | LOW | ● | interest-calculation | app/cbl/CBACT04C.cbl:281 | The DISCGRP open-failure message says 'ERROR OPENING DALY REJECTS FILE' — a copy-paste from another program that misleads operators about which dataset failed. |
| A-088 | OTHER:aix-wiring | LOW | ◐ | interest-calculation | app/cbl/CBACT04C.cbl:34-39 app/cbl/CBACT04C.cbl:394-398 app/jcl/INTCALC.jcl:29-32 | The SELECT assigns XREF-FILE to XREFFILE (base cluster) while the alternate-key READ (:395) needs the AIX path allocated to a separate XREFFIL1 DD never named by the program — the wiring resolves only via catalog/runtime convention. |
| A-089 | D8 | LOW | ● | interest-calculation | app/cbl/CBACT04C.cbl:87 app/cbl/CBACT04C.cbl:92 | FD-ACCT-DATA is declared twice with different lengths and payloads (X(289) account master vs X(334) transaction record); both unreferenced by name today, but any future unqualified reference is ambiguous. |
| A-090 | OTHER:seed-data | MEDIUM | ● | interest-calculation | app/data/ASCII/discgrp.txt:17 app/data/ASCII/discgrp.txt:34 | Seed data: group 'A000000000' carries rate 15.00 for type 07 while fallback group 'DEFAULT' carries 0.00 — accounts falling back to DEFAULT accrue nothing on type 07 where group-A accounts accrue 15%. |
| A-091 | D4 | LOW | ● | transaction-posting | app/cbl/CBTRN02C.cbl:185-186 app/cbl/CBTRN02C.cbl:206 app/cbl/CBTRN02C.cbl:214 app/cbl/CBTRN02C.cbl:227-231 | WS-TRANSACTION-COUNT/WS-REJECT-COUNT are PIC 9(09) accumulators incremented by ADD 1 with no ON SIZE ERROR: past 999,999,999 they silently truncate, corrupting the displayed run statistics and the WS-REJECT-COUNT > 0 → RETURN-CODE 4 signal. |
| A-092 | D9 | MEDIUM | ● | transaction-posting | app/cbl/CBTRN02C.cbl:256 app/cbl/CBTRN02C.cbl:293 app/cbl/CBTRN02C.cbl:311 app/cbl/CBTRN02C.cbl:329 app/cbl/CBTRN02C.cbl:707-711 | Every IO-error path funnels to 9999-ABEND-PROGRAM (CEE3ABD) without closing anything, so a mid-run failure leaves the four written/updated datasets (TRANSACT-FILE, DALYREJS-FILE, ACCOUNT-FILE, TCATBAL-FILE) unclosed — buffered sequential output lost and updated VSAM clusters left unverified, no checkpoint/restart. |
| A-093 | D3 | MEDIUM | ● | transaction-posting | app/cbl/CBTRN01C.cbl:5 app/cbl/CBTRN01C.cbl:156-197 | CBTRN01C is commented "Post the records from daily transaction file." but performs display-only lookups — no WRITE/REWRITE exists in the program, nothing is ever persisted (latent: no JCL/CALL in the corpus runs it, see A-095). |
| A-094 | D1 | LOW | ● | transaction-posting | app/cbl/CBTRN01C.cbl:104 app/cbl/CBTRN01C.cbl:114 app/cbl/CBTRN01C.cbl:273 app/cbl/CBTRN01C.cbl:309 app/cbl/CBTRN01C.cbl:345 | CUSTOMER-FILE, CARD-FILE and TRANSACT-FILE are opened and closed but never read or written, and copybooks CVCUS01Y/CVACT02Y are COPYed with none of their fields referenced — dead resources. |
| A-095 | D1 | LOW | ◐ | transaction-posting | app/cbl/CBTRN01C.cbl:22-23 | CBTRN01C is referenced by no JCL EXEC, CALL, or any other file under app/ (rg corpus-wide) — a dead module whose name and comment promise posting. |
| A-096 | S1 | MEDIUM | ● | transaction-posting | app/cbl/CBTRN01C.cbl:168 app/cbl/CBTRN01C.cbl:181-183 app/cpy/CVTRA06Y.cpy:15 | Full 350-byte transaction records — including the 16-byte PAN DALYTRAN-CARD-NUM — are DISPLAYed to the job log per record, and card numbers/account ids are echoed again in the lookup messages. |
| A-097 | D6 | LOW | ● | transaction-posting | app/cbl/CBTRN01C.cbl:164-186 app/cbl/CBTRN02C.cbl:205 | In CBTRN01C the EOF guard (:167) protects only the DISPLAY: on the at-EOF iteration the xref/account lookups (:170-184) still run on the stale record area — last record looked up twice, and an empty DALYTRAN produces one garbage iteration; CBTRN02C wraps its whole body in the :205 guard and is correct. |
| A-098 | D7 | LOW | ● | transaction-posting | app/cbl/CBTRN01C.cbl:372-373 | The DALYTRAN close-error branch DISPLAYs "ERROR CLOSING CUSTOMER FILE" and moves CUSTFILE-STATUS to IO-STATUS — the wrong file's message and status in the diagnostic. |
| A-099 | D8 | LOW | ● | transaction-posting | app/cbl/CBTRN01C.cbl:69 app/cbl/CBTRN01C.cbl:74 app/cbl/CBTRN01C.cbl:89 app/cbl/CBTRN01C.cbl:94 | FD-CUST-DATA (X(334)/X(491)) and FD-ACCT-DATA (X(289)/X(334)) are reused across FD records for different payloads and lengths (same pattern at CBTRN02C:69-74, 88-89), inviting wrong-record moves that compile cleanly. |
| A-100 | D9 | MEDIUM | ◐ | transaction-posting | app/cbl/CBTRN02C.cbl:256 app/jcl/POSTTRAN.jcl:28-29 app/jcl/COMBTRAN.jcl:23-26 | Posting opens the shared transaction master KSDS for OUTPUT; whether existing history survives depends on VSAM load-vs-extend semantics at open, and the only restore path is the downstream COMBTRAN merge whose BKUP input is produced outside this unit — an interrupted sequence loses the master. |
| A-101 | D3 | LOW | ● | transaction-posting | app/cbl/CBTRN02C.cbl:377 | The placeholder comment "* ADD MORE VALIDATIONS HERE" marks the validation set as explicitly incomplete — posting validates only xref, account, credit limit and expiration. |
| A-102 | D5 | LOW | ◐ | transaction-posting | app/cbl/CBTRN02C.cbl:414-420 | The expiration decision is the raw string comparison ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10), correct only if both sides are 'YYYY-MM-DD'; the account-date content format is owned by another unit and any divergence silently mis-decides (both sides are 10 bytes; contents not provable here). |
| A-103 | D7/D8 | LOW | ● | transaction-posting | app/cbl/CBTRN02C.cbl:407-420 | Reason codes are assigned sequentially with last-writer-wins: a transaction both overlimit and expired is reported with reason 103 only — the 102 (overlimit) cause is masked in the reject trailer. |
| A-104 | D7 | MEDIUM | ◐ | transaction-posting | app/cbl/CBTRN02C.cbl:440-442 app/cbl/CBTRN02C.cbl:707-711 | The three per-transaction updates (TCATBAL, account, master) have no atomicity and no checkpoint/restart: an abend mid-file leaves earlier transactions fully posted and the failing record partially posted, and a rerun then aborts on the first duplicate key. |
| A-105 | D4 | MEDIUM | ● | transaction-posting | app/cbl/CBTRN02C.cbl:508 app/cbl/CBTRN02C.cbl:527 app/cbl/CBTRN02C.cbl:547-552 app/cbl/CBTRN02C.cbl:403-405 app/cbl/CBTRN02C.cbl:187 | Every money ADD/COMPUTE (TRAN-CAT-BAL accumulations, account balance/cycle totals, WS-TEMP-BAL validation math) lacks ON SIZE ERROR: on overflow the arithmetic silently truncates and posting continues on corrupted balances and a corrupted limit check. |
| A-106 | D7 | HIGH | ● | transaction-posting | app/cbl/CBTRN02C.cbl:554-559 app/cbl/CBTRN02C.cbl:440-442 | A failed account REWRITE is silently swallowed: the INVALID KEY branch only sets reason 109 (never read, A-107) while the transaction-category balance is already updated and the transaction is still written to the master — no reject record, no abend, money inconsistent. |
| A-107 | D8 | LOW | ● | transaction-posting | app/cbl/CBTRN02C.cbl:556 | WS-VALIDATION-FAIL-REASON = 109 is written on the REWRITE-failure path but every reader (:211, :372) executes before posting and the next iteration resets it (:208) — flag dead on arrival. |
| A-108 | D2/D7 | HIGH | ● | transaction-posting | app/cbl/CBTRN02C.cbl:425 app/cbl/CBTRN02C.cbl:562-578 | TRAN-ID is taken verbatim from the daily input as the master's prime key and the WRITE has no INVALID KEY branch: one duplicate transaction id in the daily file abends the whole run mid-file after prior records' balances were already updated — no per-record rejection. |
| A-109 | D8 | LOW | ◐ | transaction-posting | app/cbl/CBTRN02C.cbl:206 app/cbl/CBTRN02C.cbl:227-228 | WS-TRANSACTION-COUNT is incremented before validation, so the "TRANSACTIONS PROCESSED" display includes rejects — the adjacent processed/rejected displays mislead ops reconciliation. |
| A-110 | D7 | LOW | ● | transaction-posting | app/cbl/CBTRN02C.cbl:648-649 | The rejects-file close-error branch moves XREFFILE-STATUS (not DALYREJS-STATUS) into IO-STATUS — the displayed status belongs to another file. |
| A-111 | D8 | LOW | ● | transaction-posting | app/jcl/DALYREJS.jcl:19-28 | The job comment claims "DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS" but the job DEFINEs the rejects GDG — comment contradicts content. |
| A-112 | D2 | MEDIUM | ◐ | transaction-posting | app/jcl/TRANFILE.jcl:55 app/cbl/CBTRN02C.cbl:395 app/cbl/CBTRN02C.cbl:554 | The master is defined SHAREOPTIONS(2 3) (cross-region update sharing) while posting does read-then-REWRITE with no VSAM record locking: a concurrent CICS update between the validation READ and the posting REWRITE is lost undetected (account cluster likewise shared — ACCTFILE.jcl:42, context only). |
| A-113 | D8 | LOW | ● | transaction-posting | app/cbl/CBTRN01C.cbl:164-165 app/cbl/CBTRN02C.cbl:202-203 | The guard `IF END-OF-...-FILE = 'N'` sits immediately inside `PERFORM UNTIL ... = 'Y'` with no intervening write to the flag — the double condition makes the guard's ELSE unreachable in both programs. |
| A-114 | D4 | LOW | ● | transaction-inquiry | app/cbl/COTRN00C.cbl:290-303 app/cbl/COTRN00C.cbl:344-357 app/cbl/COTRN00C.cbl:390-445 app/cbl/COTRN00C.cbl:452-505 app/bms/COTRN00.bms:153-442 | Pagination is hardcoded to exactly 10 rows via scattered literals (VARYING `> 10`, loop guard `>= 11`, `MOVE 10 TO WS-IDX`, WHEN 1..10 branches, and the map's 10 row groups SEL0001–TAMT010), so any row-count change in COTRN0A silently desynchronizes map and loops. |
| A-115 | D5 | LOW | ● | transaction-inquiry | app/cbl/COTRN00C.cbl:578-580 app/cbl/COTRN01C.cbl:254-256 app/cbl/COTRN02C.cbl:563-565 app/bms/COTRN00.bms:47-51 app/bms/COTRN01.bms:47-51 app/bms/COTRN02.bms:47-51 | All three screens render the header date as mm/dd/yy by truncating the 4-digit CURRENT-DATE year to its last two digits (`WS-CURDATE-YEAR(3:2)`, no century window), so the displayed century is unrecoverable (display-only; no 2-digit date is stored or computed on). |
| A-116 | D5 | LOW | ● | transaction-inquiry | app/cbl/COTRN00C.cbl:383-388 | Transaction-list rows render TRAN-ORIG-TS as mm/dd/yy with a 2-digit year (`WS-TIMESTAMP-DT-YYYY(3:2)` → `WS-TRAN-DATE` PIC X(08) '00/00/00'), losing the century on every listed transaction date (display-only). |
| A-117 | D7 | MEDIUM | ● | transaction-inquiry | app/cbl/COTRN00C.cbl:556-562 app/cbl/COTRN01C.cbl:232-238 app/cbl/COTRN02C.cbl:541-547 | All three RECEIVE MAP commands capture RESP/RESP2 into WS-RESP-CD/WS-REAS-CD but no code ever evaluates them after the RECEIVE, so a failed RECEIVE is an ignored return code and processing continues on stale input-map data. |
| A-118 | D7 | LOW | ● | transaction-inquiry | app/cbl/COTRN02C.cbl:685-689 | READPREV's ENDFILE branch silently zeroes TRAN-ID with no WS-ERR-FLG, message, or send — unlike every sibling error branch (:591-604, :624-637, :655-668) — so an EOF browse hands back key 0, which ADD-TRANSACTION would silently mint as TRAN-ID 1. |
| A-119 | D7 | MEDIUM | ◐ | transaction-inquiry | app/cbl/COTRN00C.cbl:605-611 app/cbl/COTRN00C.cbl:283-322 app/cbl/COTRN00C.cbl:337-371 | STARTBR's NOTFND branch sets TRANSACT-EOF but never raises WS-ERR-FLG (unlike its WHEN OTHER at :612-618), so PROCESS-PAGE-FORWARD/BACKWARD pass their `IF NOT ERR-FLG-ON` guards and still run ENDBR (and on PF8 a READNEXT pre-read at :285-287) against a browse that was never established. |
| A-120 | D7 | LOW | ◐ | transaction-inquiry | app/cbl/COTRN02C.cbl:444-447 app/cbl/COTRN02C.cbl:655-660 | On an empty TRANSACT file ADD-TRANSACTION's STARTBR(HIGH-VALUES) takes the NOTFND branch, whose PERFORM SEND-TRNADD-SCREEN ends the task with the misleading 'Transaction ID NOT found...' message, so the first transaction can never be added from the screen. |
| A-121 | D1 | LOW | ◐ | transaction-inquiry | app/cbl/COTRN02C.cbl:156-159 app/cbl/COTRN02C.cbl:530-534 | SEND-TRNADD-SCREEN ends the task with its own EXEC CICS RETURN, and every MAIN-PARA path either XCTLs or performs that send, so MAIN-PARA's trailing RETURN is unreachable dead code (COTRN00C/01C sends return control; only COTRN02C embeds the RETURN). |
| A-122 | D1 | LOW | ● | transaction-inquiry | app/cbl/COTRN00C.cbl:443-444 app/cbl/COTRN00C.cbl:503-504 | POPULATE/INITIALIZE-TRAN-DATA's WHEN OTHER branches are unreachable: every WS-IDX writer keeps it in 1..10 (VARYING :290/:344, guards :297/:351, increments :301/:355), so no value can match OTHER (defensive no-ops). |
| A-123 | D6 | LOW | ● | transaction-inquiry | app/cbl/COTRN00C.cbl:351-369 | In PROCESS-PAGE-BACKWARD the page-number adjustment (:359-369) is guarded by TRANSACT-NOT-EOF, so when the READPREV loop exits on top-of-file EOF (:351-357) CDEMO-CT00-PAGE-NUM is neither decremented nor reset to 1 and stays stale on a screen that actually starts at the file's first record; no record loss found in either browse direction (short pages are blanked by INITIALIZE-TRAN-DATA :343-347, the probed 11th record is re-fetched on the next PF8 via TRNID-LAST + pre-read :285-287). |
| A-124 | D8 | LOW | ● | transaction-inquiry | app/cbl/COTRN00C.cbl:52-54 app/cbl/COTRN01C.cbl:45-61 app/cbl/COTRN01C.cbl:89 app/cbl/COTRN02C.cbl:49-54 app/cbl/COTRN02C.cbl:72-80 app/cbl/COTRN02C.cbl:110 | Grep-verified declaration-only dead data: WS-REC-COUNT and WS-PAGE-NUM (00C:52,54); WS-USR-MODIFIED (SET USR-MODIFIED-NO once at 01C:89 / 02C:110, never read, USR-MODIFIED-YES never set); WS-TRAN-DATE (01C:50, 02C:54 — unused copies of 00C's field); and the CDEMO-CT01/CT02 TRNID-FIRST/TRNID-LAST/PAGE-NUM/NEXT-PAGE-FLG/SEL-FLG commarea mirrors (01C:54-60, 02C:73-79 — only TRN-SELECTED is ever read, at 01C:103 / 02C:124). |
| A-125 | S2 | MEDIUM | ◐ | transaction-inquiry | app/cbl/COTRN00C.cbl:95-141 app/cbl/COTRN01C.cbl:86-139 app/cbl/COTRN02C.cbl:107-159 app/cbl/COTRN02C.cbl:442-466 | None of the three programs performs any authorization or role check (no EIBUSRID/security reference anywhere in the unit's six files); the write path ADD-TRANSACTION → CICS WRITE of TRANSACT is reachable solely by invoking transid CT02, so enforcement must live outside this unit (CICS transaction security / sign-on), unverified here. |
| A-126 | D5 | LOW | ● | bill-payment | app/bms/COBIL00.bms:47-51 app/cbl/COBIL00C.cbl:328-332 | The screen date is rendered with a 2-digit year (CURDATE field template 'mm/dd/yy'; POPULATE-HEADER-INFO truncates the 4-digit CURRENT-DATE year via WS-CURDATE-YEAR(3:2)), leaving the displayed date century-ambiguous — display-only, since persisted transaction timestamps use the 4-digit YYYYMMDD form (app/cbl/COBIL00C.cbl:255-266). |
| A-127 | D7 | HIGH | ● | bill-payment | app/cbl/COBIL00C.cbl:233-235 app/cbl/COBIL00C.cbl:533-547 | A failed transaction WRITE (DUPKEY/DUPREC 533-539 or other error 540-547) sets WS-ERR-FLG and tells the user the payment failed, but PROCESS-ENTER-KEY never re-checks the flag after the PERFORM and unconditionally debits the balance and REWRITEs the account (234-235): the account balance is zeroed with no bill-payment transaction record. |
| A-128 | D7 | MEDIUM | ● | bill-payment | app/cbl/COBIL00C.cbl:233 app/cbl/COBIL00C.cbl:235 app/cbl/COBIL00C.cbl:396-403 | A failed account REWRITE is reported ("Unable to Update Account...") but the TRANSACT record already written at 233 is not backed out: a committed payment transaction exists with no balance change, and a retry writes a second payment record for the same balance. |
| A-129 | D7 | HIGH | ● | bill-payment | app/cbl/COBIL00C.cbl:210-235 app/cbl/COBIL00C.cbl:423-435 app/cbl/COBIL00C.cbl:454-466 app/cbl/COBIL00C.cbl:489-495 | The CONF-PAY-YES block (211-235) never re-checks WS-ERR-FLG between its error-checked PERFORMs: a failed XREF read (423-435) or failed browse (454-466, 489-495) shows an error screen, yet execution continues into write/debit/rewrite — the payment completes after "Account ID NOT found..." with an un-refreshed CARD-XREF-RECORD (TRAN-CARD-NUM holds whatever WS storage held, not a real card number), and a failed STARTBR cascades into the A-127 debit via HIGH-VALUES in TRAN-ID. |
| A-130 | D1 | LOW | ● | bill-payment | app/cbl/COBIL00C.cbl:159-167 app/cbl/COBIL00C.cbl:197-199 | The clause `ACTIDINI OF COBIL0AI NOT = SPACES AND LOW-VALUES` at 199 can never be false: an empty ACTIDINI sets WS-ERR-FLG at 159-164 and the IF NOT ERR-FLG-ON guards at 169 and 197 make the check unreachable with empty input (no writer of ACTIDINI between 159 and 199 empties it while the flag stays off) — a dead condition with no functional effect. |
| A-131 | D8 | LOW | ● | bill-payment | app/cbl/COBIL00C.cbl:48-50 app/cbl/COBIL00C.cbl:102 | WS-USR-MODIFIED and its 88-levels (USR-MODIFIED-YES/NO) are defined and set once (SET USR-MODIFIED-NO TO TRUE at 102) but never read or tested anywhere in the program — dead state. |
| A-132 | S2 | HIGH | ● | bill-payment | app/cbl/COBIL00C.cbl:107-109 app/cbl/COBIL00C.cbl:170-171 app/cbl/COBIL00C.cbl:210-235 | The bill payment executes with no authorization or ownership check: the only entry guard is the empty-commarea bounce to COSGN00C (107-109), the account ID comes free-typed from the screen (ACTIDINI → ACCT-ID, 170-171), and the money path (WRITE + debit + REWRITE, 210-235) never consults the session identity the commarea carries — CDEMO-USER-ID/CDEMO-USER-TYPE/CDEMO-ACCT-ID (app/cpy/COCOM01Y.cpy:25-38) are referenced nowhere in this program, so any terminal reaching tran CB00 with a non-empty commarea can pay (debit) any account. |
| A-133 | D4 | LOW | ● | customer-data-management | app/cpy/CVEXPORT.cpy:16 app/cbl/CBIMPORT.cbl:157 app/cbl/CBIMPORT.cbl:431 | ERR-SEQUENCE is PIC 9(07) but receives the 9-digit EXPORT-SEQUENCE-NUM (PIC 9(9) COMP) at CBIMPORT.cbl:431; any sequence number above 9 999 999 truncates high-order digits so the error report identifies the wrong source record. |
| A-134 | D4 | LOW | ● | customer-data-management | app/cbl/CBEXPORT.cbl:278-279 app/cbl/CBEXPORT.cbl:347-348 app/cbl/CBEXPORT.cbl:411-412 app/cbl/CBEXPORT.cbl:466-467 app/cbl/CBEXPORT.cbl:531-532 | All five export record builders hardcode MOVE '0001' TO EXPORT-BRANCH-ID and MOVE 'NORTH' TO EXPORT-REGION-CODE, so every exported record claims branch 0001/North regardless of the branch actually being migrated; provenance metadata is fixed in code (CBIMPORT never reads these fields, so the impact is on downstream consumers of the export file). |
| A-135 | D5 | MEDIUM | ● | customer-data-management | app/cbl/CBEXPORT.cbl:122 app/cbl/CBEXPORT.cbl:191-194 app/cbl/CBEXPORT.cbl:135 app/cbl/CBEXPORT.cbl:176 app/cpy/CVEXPORT.cpy:11-15 | 1050-GENERATE-TIMESTAMP STRINGs only 22 chars ('YYYY-MM-DD'+' '+'HH:MM:SS'+literal '.00') into the 26-char WS-FORMATTED-TIMESTAMP, leaving bytes 23-26 undefined and copied into every EXPORT-TIMESTAMP — never matching the field's own 10+1+15 REDEFINES layout — while the ACCEPTed WS-CURR-HUNDREDTH (declared :135, written by ACCEPT WS-CURRENT-TIME FROM TIME :176) is never read again; the fractional seconds are a hardcoded '.00'. |
| A-136 | D7 | LOW | ● | customer-data-management | app/cbl/CBIMPORT.cbl:283-285 app/cbl/CBIMPORT.cbl:439-446 | The WHEN OTHER routing is loud (error record + WS-UNKNOWN-RECORD-TYPE-COUNT), but when the error-file WRITE itself fails, 2750-WRITE-ERROR only DISPLAYs the status, still increments WS-ERROR-RECORDS-WRITTEN at :446 and continues — a lost error record is reported in the final statistics as written. |
| A-137 | D1 | LOW | ● | customer-data-management | app/cbl/CBCUS01C.cbl:74-81 app/cbl/CBCUS01C.cbl:65 app/cbl/CBCUS01C.cbl:108 | The outer IF END-OF-FILE = 'N' at CBCUS01C.cbl:75 is vacuously true on every iteration: the only writers of END-OF-FILE are VALUE 'N' (:65) and MOVE 'Y' at EOF (:108), and the enclosing PERFORM UNTIL END-OF-FILE = 'Y' (:74) guarantees 'N' in the body; a redundant always-true guard with no dead code behind it. |
| A-138 | D8 | LOW | ● | customer-data-management | app/cbl/CBCUS01C.cbl:78 app/cbl/CBCUS01C.cbl:92-96 | Every customer record is displayed twice per run: 1000-CUSTFILE-GET-NEXT DISPLAYs CUSTOMER-RECORD on a good read (:96) and the main loop DISPLAYs it again (:78), doubling the printed listing. |
| A-139 | D8 | MEDIUM | ● | customer-data-management | app/cbl/CBEXPORT.cbl:578-579 app/cbl/CBIMPORT.cbl:483-484 app/cbl/CBCUS01C.cbl:156-158 | CBEXPORT (:579) and CBIMPORT (:484) CALL 'CEE3ABD' with no USING arguments although the service requires the abend code and timing token — every other call site in the corpus passes USING ABCODE, TIMING (e.g. CBCUS01C.cbl:156-158) — so both programs' shared error exit receives undefined parameter values and never delivers an intended abend code. |
| A-140 | D3 | MEDIUM | ● | customer-data-management | app/cbl/CBIMPORT.cbl:449-452 app/cbl/CBIMPORT.cbl:31 | 3000-VALIDATE-IMPORT is a stub: it performs no validation of any kind yet unconditionally DISPLAYs 'CBIMPORT: No validation errors detected', and the checksum validation the header comment promises (:31 'Validate data integrity using checksums') exists nowhere in the program — imported records are written with zero integrity checks. |
| A-141 | D7 | MEDIUM | ● | customer-data-management | app/cbl/CBEXPORT.cbl:556-561 app/cbl/CBIMPORT.cbl:457-463 app/cbl/CBCUS01C.cbl:139-151 | 6000-FINALIZE (CBEXPORT) and 4000-FINALIZE (CBIMPORT) execute every CLOSE without checking FILE STATUS afterwards — unlike every OPEN/READ/WRITE in the same programs and unlike CBCUS01C's close-status check (:139-151) — so a failed close (e.g. space/flush error surfacing only at close on the QSAM output files) is silently ignored and the job ends step-successful. |
| A-142 | D4 | MEDIUM | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTLIC.cbl:403 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:770 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1646-1650 | WS-CA-SCREEN-NUM is PIC 9(1): on the 10th page-down ADD +1 overflows 9→0 and the fetch loop re-numbers the page 1, so beyond 9 pages (>63 rows) the page counter and CA-FIRST-PAGE state are corrupted — page 10 displays "Page 1" and PF7 then refuses to page back. |
| A-143 | D5 | LOW | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1307-1309 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1124-1126 app/app-transaction-type-db2/bms/COTRTLI.bms:51 app/app-transaction-type-db2/bms/COTRTUP.bms:51 | Both screens display the run date with a 2-digit year (WS-CURDATE-YEAR(3:2) → WS-CURDATE-YY → mm/dd/yy CURDATEO; BMS INITIAL 'mm/dd/yy', LENGTH=8); display-only (CURDATE is ASKIP), no century pivot or date arithmetic — cosmetic century ambiguity only. |
| A-144 | D7 | MEDIUM | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COBTUPDT.cbl:122-129 app/app-transaction-type-db2/cbl/COBTUPDT.cbl:230-233 | 9999-ABEND — the target of the invalid-type WHEN OTHER and of every SQLCODE<0 path — only DISPLAYs and sets RETURN-CODE=4, then returns: after a fatal error the batch loop continues processing the remaining records instead of terminating (an "abend" that never abends). |
| A-145 | D7 | MEDIUM | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COBTUPDT.cbl:84-88 app/app-transaction-type-db2/cbl/COBTUPDT.cbl:91-107 | The OPEN-failure branch only DISPLAYs 'OPEN FILE NOT OK' and continues; with INPFILE missing/failed every READ errors without AT END, so LASTREC is never set and the PERFORM UNTIL LASTREC = 'Y' loop never terminates — the batch hangs instead of failing cleanly. |
| A-146 | D7 | LOW | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1777-1790 | 8100-READ-BACKWARDS's WHEN OTHER also catches SQLCODE +100 (end of cursor): a normal end-of-data (reachable when concurrent deletes leave fewer than 7 rows before the page) is flagged WS-DB2-ERROR and reported as "Error on fetch Cursor C-TR-TYPE-BACKWARD" instead of handling the short previous page. |
| A-147 | D1 | MEDIUM | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTLIC.cbl:721-734 | The main EVALUATE has two identical WHEN CCARD-AID-PFK07 AND CA-FIRST-PAGE branches; the first (721-722) is empty (comment only) and always wins, so the second (726-734, which re-reads and refreshes the first page) is unreachable — F7 on page 1 sends no map and no message, the task just RETURNs. |
| A-148 | D1 | LOW | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTUPC.cbl:183-184 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1585-1586 | WHEN DATA-WAS-CHANGED-BEFORE-UPDATE in 9600-WRITE-PROCESSING can never be true: the 88 (on WS-RETURN-MSG) is never SET anywhere in the program (grep: only its declaration and this WHEN), so the concurrent-change recovery branch is dead code. |
| A-149 | D8 | LOW | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1177-1178 | 3201-SHOW-INITIAL-VALUES moves LOW-VALUES to TRTYPCDO OF CTRTUPAO twice; the second target was presumably meant to be TRTYDSCO (description), so the routine never blanks the description itself — harmless only because 3100-SCREEN-INIT already low-values the whole map. |
| A-150 | D8 | LOW | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1078 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1088-1089 | SET FLG-ROW-DESCRIPTION-NOT-OK TO TRUE at 1078 is a dead store: every path through 1240-EDIT-ALPHANUM-REQD sets WS-EDIT-ALPHANUM-ONLY-FLAGS, which overwrites WS-ARRAY-DESCRIPTION-FLGS at 1088 with no GO TO between the two statements. |
| A-151 | D8 | LOW | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTLIC.cbl:54-57 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:77-82 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:117-120 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:226-228 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:279-301 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:312 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:380 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:2066-2079 | Dead declarations in COTRTLIC, none referenced in the procedure division (grep-verified): LIT-DSNTIAC, LIT-TRANTYPE-TABLE, LIT-ALL-ALPHA-FROM, LIT-ALPHA-SPACES-TO, LIT-ALL-NUM-FROM, LIT-NUM-SPACES-TO, WS-ROW-RECORDS-CHANGED (+88s), TRAN-TYPE-CD-X/N, WS-TYPE-CD-DELETE-FILTER/-X/-KEYS (entire 7-key delete-filter array), WS-IN-TYPE-CD-N, WS-CA-TYPE-CD-N, and the never-performed SEND-PLAIN-TEXT paragraph. |
| A-152 | D8 | LOW | ● | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTUPC.cbl:46-47 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:84-87 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:108-118 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:130-136 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:213-216 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:249-254 | Dead declarations in COTRTUPC, none referenced in the procedure division (grep-verified): WS-UCTRANS, INPUT-PENDING, WS-RETURN-FLAG (+88s), WS-EDIT-DATE-X (including a REDEFINES of itself at 115-116), WS-EDIT-CURRENCY-9-2/-F, TTYP-UPDATE-RECORD, LIT-ADMINMAPSET, LIT-ADMINMAP, LIT-ALL-ALPHA-FROM, LIT-ALPHA-SPACES-TO, LIT-ALL-NUM-FROM, LIT-NUM-SPACES-TO. |
| A-153 | D8 | LOW | ● | transaction-type-reference | app/app-transaction-type-db2/bms/COTRTLI.bms:280-300 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:437 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:60 | COTRTLI.bms defines an 8th table row (TRTSELA/TRTTYPA/TRTDSCA at screen row 19) but COTRTLIC drives only 7 rows (EACH-ROWI OCCURS 7, WS-MAX-SCREEN-LINES VALUE 7): the 8th row is dead screen real estate, never populated. |
| A-154 | S2 | MEDIUM | ◐ | transaction-type-reference | app/app-transaction-type-db2/cbl/COTRTLIC.cbl:520 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:814 app/app-transaction-type-db2/cbl/COTRTLIC.cbl:858 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:448 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:485 app/app-transaction-type-db2/cbl/COTRTUPC.cbl:516 | Neither program checks the commarea user type before destructive DB writes — COTRTLIC DELETEs (PERFORM 9300 at 814) and UPDATEs (9200 at 858), COTRTUPC DELETEs (9800 at 485) and UPDATEs/INSERTs (9600 at 516) with no test of CDEMO-USRTYP-* anywhere; both programs only SET the flag (COTRTLIC 520/611/634/751, COTRTUPC 448), i.e., a CTLI/CTTU task self-asserts ADMIN/USER; whether callers enforce roles is outside this packet's files. |
| A-155 | D4 | MEDIUM | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:120 app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:436-441 | CDEMO-CPVS-PAUKEY-PREV-PG is dimensioned OCCURS 20 but subscripted with CDEMO-CPVS-PAGE-NUM, which PF8 paging increments with no upper-bound test, so page 21+ writes out of range and clobbers the adjacent commarea fields (PAUKEY-LAST onward). |
| A-156 | D4 | LOW | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:58 app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:788-799 app/app-authorization-ims-db2-mq/cpy/CIPAUSMY.cpy:27-30 | WS-DISPLAY-COUNT PIC 9(03) (and the -zzzzzzz9.99 amount fields) are narrower than the S9(04) COMP counters and S9(09)V99 balances they receive, so counts above 999 and balances above 8 integer digits are silently truncated on the summary screen. |
| A-157 | D5 | MEDIUM | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:44 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:187 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:280-284 | Purge expiry is decided by raw YYDDD subtraction (CURRENT-YYDDD - WS-AUTH-DATE), which is a day count only within one year: a days-old December record is over-qualified and deleted in January, and century-crossing records compute negative and are never purged. |
| A-158 | D5 | LOW | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:39 app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:97 app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:103 app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:171-172 app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:227-228 app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:531-534 app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:738-740 app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:297-300 app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:420-422 app/app-authorization-ims-db2-mq/bms/COPAU00.bms:51 app/app-authorization-ims-db2-mq/bms/COPAU01.bms:51 | Authorization dates carry no century anywhere: stored X(06) YYMMDD, displayed mm/dd/yy, and rebuilt into DB2 TIMESTAMP_FORMAT 'YY-MM-DD HH24.MI.SSNNNNNN' which applies DB2's fixed century window, so dates outside the window land in the wrong century. |
| A-159 | D9 | LOW | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:186 app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:194 app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:308-314 app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:201 app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:209 app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:360-366 | The 9999-ABEND paragraphs GOBACK (called from the read paragraphs at PAUDBUNL.CBL:246,282 / PAUDBLOD.CBL:261,313,335) with OPFILE1/OPFILE2 resp. INFILE1/INFILE2 still open, so every error path exits without the matching CLOSE. |
| A-160 | D3 | HIGH | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:456 app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:647-654 app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:137-145 | 5600-READ-PROFILE-DATA is a CONTINUE-only stub performed before every authorization decision, so card-active/account-open/fraud profile checks never run and any card with sufficient credit balance is approved. |
| A-161 | D1 | HIGH | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:707-714 app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:137-145 app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:57-73 | Decline reasons 4200/4300/5100/5200 (and the table entries 4400/5300 in COPAUS1C) are unreachable: nothing anywhere sets CARD-NOT-ACTIVE, ACCOUNT-CLOSED, CARD-FRAUD or MERCHANT-FRAUD (grep-verified zero SETs), so those branches are dead. |
| A-162 | D8 | HIGH | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:156 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:335-338 | The root-delete guard tests PA-APPROVED-AUTH-CNT <= 0 twice (the second operand was evidently meant to be PA-DECLINED-AUTH-CNT), so a summary with only declined pending details is DLETed while its PAUTDTL1 children still exist. |
| A-163 | D8 | HIGH | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:46 app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:108 app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:326-344 app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:722-731 app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:756 | W02-PUT-BUFFER and STRING pointer WS-RESP-LENGTH (VALUE 1) are never reset inside the message loop, so from the second request on the MQ reply carries all previous replies concatenated and the 200-byte buffer overflows after roughly three messages. |
| A-164 | D8 | MEDIUM | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:52 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:101 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:160-163 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:201-205 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:360 | The checkpoint throttles compare PIC 9(8) display counters byte-wise against the PIC X(05) SYSIN parameters (WS-AUTH-SMRY-PROC-CNT > P-CHKP-FREQ; WS-NO-CHKP >= P-CHKP-DIS-FREQ), so the effective frequency depends on card spacing (default '5    ' never fires; '    5' fires every record) and mid-run CHKP is effectively dead. |
| A-165 | D8 | MEDIUM | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:287-293 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:116-121 | 4000-CHECK-IF-EXPIRED decrements the summary counters/balances only in working storage and CBPAUP0C never REPLs PAUTSUM0 (only GN/GNP/DLET/CHKP), so roots that survive the purge keep stale counts and amounts that COPAUS0C then displays. |
| A-166 | D8 | LOW | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:94-102 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:43 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:186 app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:77 app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:57-59 app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:68 app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:177 app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:240 app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:268 app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:57-59 app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:68 app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:194 app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:61-63 app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:72 app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:186 app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:236 app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:250 app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:280 app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:523 | Dead-code cluster: never-referenced switches WS-XREF-READ-FLG/WS-ACCT-MASTER-READ-FLG/WS-CUST-MASTER-READ-FLG (COPAUS0C), dead ACCEPT results (CBPAUP0C CURRENT-DATE; CURRENT-YYDDD in all three loaders), unused template fields WS-EXPIRY-DAYS/WS-DAY-DIFF/WS-AUTH-DATE/WS-NO-DTL-READ (PAUDBUNL/PAUDBLOD/DBUNLDGS), never-incremented WK-CHKPT-ID-CTR (every checkpoint reuses ID RMAD0000), dead stores SET END-OF-AUTHDB (PAUDBUNL:240, DBUNLDGS:250), child rows counted into WS-NO-SUMRY-READ (PAUDBUNL:268, DBUNLDGS:278), dead moves to the commented-out file records (DBUNLDGS:236,280), and a debug DISPLAY 'RPT DT:' left in the online path (COPAUS1C:523). |
| A-167 | S2 | HIGH | ◐ | authorization-processing | app/cpy/COCOM01Y.cpy:25-28 app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:190-208 app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:187-192 app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:230-252 app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:74-137 | The commarea carries CDEMO-USER-ID and CDEMO-USER-TYPE ('A'/'U') but no program in this unit ever reads them (grep: zero references), so account lookup, PII display and fraud mark/remove (PF5) execute with no in-code role check for any operator able to start CPVS/CPVD, and COPAUS2C performs its DB2 insert/update on whatever COMMAREA any caller supplies; in-unit absence is verified, but enforcement could exist as external CICS/RACF security invisible in this unit. |
| A-168 | D7 | HIGH | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:228-237 app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:274-289 | A permanent READ error on INFILE1/INFILE2 (any status other than '00'/'10') only DISPLAYs and leaves END-ROOT-SEG-FILE/END-CHILD-SEG-FILE unset, so the PERFORM UNTIL loops spin forever on the same failing record. |
| A-169 | D7 | MEDIUM | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:832-845 app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:882-895 app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:933-946 app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:757-779 | The NOTFND branches of GETCARDXREF/GETACCTDATA/GETCUSTDATA send an error screen and then return normally, so GATHER-ACCOUNT-DETAILS keeps building the screen from the previous query's stale CARD-XREF/ACCOUNT/CUSTOMER records and displays another customer's name/address beside the error message. |
| A-170 | D7 | LOW | ● | authorization-processing | app/app-authorization-ims-db2-mq/cbl/PAUDBUNL.CBL:232-237 app/app-authorization-ims-db2-mq/cbl/DBUNLDGS.CBL:241-247 app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:275-282 | Unload/load silently drop records whose key fails IS NUMERIC (account omitted from the unload file, child not inserted) with no message or counter, so corrupted-key data disappears from the copies. |
| A-171 | D4 | HIGH | ● | statements | app/cbl/CBSTM03A.CBL:226-233 app/cbl/CBSTM03A.CBL:818-829 | The in-memory table is bounded at 51 cards x 10 transactions (WS-CARD-TBL OCCURS 51, WS-TRAN-TBL OCCURS 10, WS-TRN-TBL-CTR OCCURS 51) but 8500-READTRNX-READ fills it with unguarded ADD 1 TO TR-CNT / CR-CNT, so the 11th transaction on a card or the 52nd distinct card subscripts past the OCCURS bounds and silently corrupts adjacent working storage (or abends under SSRANGE), corrupting every statement after the overflow point. |
| A-172 | D7 | MEDIUM | ● | statements | app/cbl/CBSTM03B.CBL:118-131 app/cbl/CBSTM03B.CBL:151-155 | An unknown DD name (WHEN OTHER GO TO 9999-GOBACK at 127-131) or an operation with no handler (M03B-WRITE 'W'/M03B-REWRITE 'Z' declared but unimplemented) returns to the caller without touching LK-M03B-RC or executing any I/O, leaving the stale status of the last operation — typically '00' — so the no-op is indistinguishable from success. |
| A-173 | D8 | MEDIUM | ◐ | statements | app/jcl/CREASTMT.JCL:87-91 | The STMTFILE DD's SPACE line carries stray text after RLSE), — "00,RECFM=FB), ATA.VSAM.KSDS" — fragments duplicating other DD parameters and dataset names (paste-corruption artifact) that is at best an inert trailing comment and at worst a parameter-field error stopping the job at submission. |
| A-174 | D1 | LOW | ● | statements | app/cbl/CBSTM03A.CBL:298-314 app/cbl/CBSTM03A.CBL:67 app/cbl/CBSTM03A.CBL:760 app/cbl/CBSTM03A.CBL:779 app/cbl/CBSTM03A.CBL:797 app/cbl/CBSTM03A.CBL:851 | The WHEN OTHER branch of the 0000-START dispatch on WS-FL-DD is unreachable: every writer (VALUE 'TRNXFILE' 67, 'READTRNX' 760, 'CUSTFILE' 779, 'ACCTFILE' 797, 'XREFFILE' 851) sets one of the five dispatched values, so the silent GO TO 9999-GOBACK fallback can never execute. |
| A-175 | D8 | LOW | ● | statements | app/cbl/CBSTM03A.CBL:78-79 app/cbl/CBSTM03B.CBL:107-108 | The call interface declares M03B-WRITE ('W') and M03B-REWRITE ('Z') on both sides but no code ever sets them and no handler implements them — dead interface surface, the trap behind A-172. |
| A-176 | D8 | LOW | ● | statements | app/cbl/CBSTM03A.CBL:317-329 | The inner IF END-OF-FILE = 'N' duplicates the enclosing PERFORM UNTIL END-OF-FILE = 'Y' guard, so the inner test is always true in the loop body — a double condition making the fall-through path impossible. |
| A-177 | D4 | LOW | ● | statements | app/cbl/CBSTM03A.CBL:91 app/cbl/CBSTM03A.CBL:220 app/cbl/CBSTM03A.CBL:462-469 app/cbl/CBSTM03A.CBL:560 | Statement names truncate silently: STRING of the three 25-byte name parts (max 25+1+25+1+25 = 77 chars) INTO ST-NAME PIC X(75) has no ON OVERFLOW clause, and MOVE ST-NAME TO L23-NAME PIC X(50) truncates again for the HTML line. |
| A-178 | D4 | MEDIUM | ● | reporting | app/cbl/CORPT00C.cbl:126-127 app/cbl/CORPT00C.cbl:498-505 | JOB-LINES OCCURS 1000 (80 000 bytes) redefines the 17×80=1 360-byte JCL deck JOB-DATA-1, so entries 18–1000 alias working storage beyond the deck, and the submit loop is safe only because the '/*EOF'/SPACES/LOW-VALUES sentinel test fires at JOB-LINES(17) — a missing or shifted sentinel streams adjacent working storage (CSUTLDTC-PARM, copybook areas) line-by-line to the JOBS TDQ/internal reader. |
| A-179 | D5 | LOW | ● | reporting | app/bms/CORPT00.bms:47-51 app/cbl/CORPT00C.cbl:618-622 | The screen header shows the current date as mm/dd/yy by truncating the century from the 4-digit CURRENT-DATE (MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY) — display-only 2-digit-year (century-ambiguous) output while the full year is in hand. |
| A-180 | D1 | MEDIUM | ● | reporting | app/cbl/CORPT00C.cbl:570-577 app/cbl/CORPT00C.cbl:47-49 app/cbl/CORPT00C.cbl:167 | The non-ERASE SEND branch of SEND-TRNRPT-SCREEN is unreachable in every task because WS-SEND-ERASE-FLG is initialized 'Y' and its only writer is SET SEND-ERASE-YES (167) — the SET SEND-ERASE-NO writers that sibling programs have (app/cbl/COTRN00C.cbl:250, app/cbl/COUSR00C.cbl:253) are missing, so every error re-send executes the ERASE path and wipes the user's typed date/report selections. |
| A-181 | D8 | HIGH | ● | reporting | app/cbl/CBTRN03C.cbl:173-178 | The report date-range filter is dead logic: the in-range branch is CONTINUE (falls straight into the detail-write path at 179) and the out-of-range branch is NEXT SENTENCE inside an in-line PERFORM, which has no skip-the-record semantics — on compilers that disallow NEXT SENTENCE in an in-line PERFORM it is rejected, and where accepted it transfers past the loop's sentence and aborts the report at the first out-of-range record — either way the declared Date Range on the report never filters transactions. |
| A-182 | D6 | HIGH | ● | reporting | app/cbl/CBTRN03C.cbl:197-204 app/cbl/CBTRN03C.cbl:181-184 | At EOF the pending final card-number group is never flushed — 1120-WRITE-ACCOUNT-TOTALS is performed only on card-number change, and the EOF branch (197–204) writes page and grand totals but no Account Total, so the last card group's total line is missing from every report. |
| A-183 | D6 | HIGH | ● | reporting | app/cbl/CBTRN03C.cbl:200 app/cbl/CBTRN03C.cbl:287-288 app/cbl/CBTRN03C.cbl:297 | The EOF branch re-adds the stale TRAN-AMT (TRAN-RECORD is unchanged by the failed READ) to WS-PAGE-TOTAL/WS-ACCOUNT-TOTAL although 1100-WRITE-TRANSACTION-REPORT already added the same amount for that record, so the final page total and (via the ADD at 297) the grand total count the last transaction twice. |
| A-184 | D8 | LOW | ● | reporting | app/cbl/CORPT00C.cbl:44-46 app/cbl/CORPT00C.cbl:166 | WS-TRANSACT-EOF is set TRANSACT-NOT-EOF once (166) and never read again, and its 88 TRANSACT-EOF is never set — a vestigial flag (sibling COTRN00C.cbl:297 actually uses TRANSACT-EOF in loop conditions; this copy lost the readers). |
| A-185 | D8 | LOW | ● | reporting | app/cbl/CORPT00C.cbl:580 app/cbl/CORPT00C.cbl:585-591 app/cbl/CORPT00C.cbl:434-445 app/cbl/CORPT00C.cbl:498-499 | Every `MOVE 'Y' TO WS-ERR-FLG` (representative: 191, 263, 333, 482, 530) is followed in the same branch by PERFORM SEND-TRNRPT-SCREEN, which never returns (ends GO TO RETURN-TO-CICS → EXEC CICS RETURN), so the flag's read sites (434, 445, 476, the 498–499 UNTIL) can only ever see 'N' — the error-flag mechanism is dead stores and its guarded outcomes are unreachable via the flag. |
| A-186 | — | — | — | reporting | app/cbl/CORPT00C.cbl:598-604 | (extra observation, not counted; renumbered from reporting.j1 X1) RECEIVE-TRNRPT-SCREEN captures WS-RESP-CD/WS-REAS-CD but never evaluates them after the RECEIVE (ignored CICS return code; damage contained by the later SPACES/NUMERIC checks). |
| A-187 | — | — | — | reporting | app/cbl/CBTRN03C.cbl:225-236, 170-206 | (extra observation, not counted; renumbered from reporting.j1 X2) An empty DATEPARM file (status '10' on first read) silently sets END-OF-FILE and the run ends RC 0 with an empty report and no message. |
| A-188 | — | — | — | reporting | app/cbl/CORPT00C.cbl:498-535 | (extra observation, not counted; renumbered from reporting.j1 X3) If a TDQ write fails mid-deck, the partial JCL deck already streamed to the JOBS extra-partition TDQ remains for the internal reader, though the user is told of the failure. |
| A-189 | — | — | — | reporting | app/cbl/CBTRN03C.cbl:640,644 | (extra observation, not counted; renumbered from reporting.j1 X4) 9910-DISPLAY-IO-STATUS prints the literal 'NNNN' before the actual status (e.g. "FILE STATUS IS: NNNN0023"); cosmetic misleading output. |
| A-190 | D5 | LOW | ● | batch-orchestration | app/cpy/CSUTLDWY.cpy:9 app/cpy/CSUTLDWY.cpy:10 | The century classification names exactly two outcomes (THIS-CENTURY VALUE 20, LAST-CENTURY VALUE 19), so any date whose century digits are not 19 or 20 satisfies neither condition and its century classification falls to whatever unnamed-condition path the consuming programs (COACTUPC, COTRTUPC) take. |
| A-191 | D1 | HIGH | ● | _unassigned | app/cpy/CSUTLDPY.cpy:7-9 app/cpy/CSUTLDPY.cpy:19 app/cpy/CSUTLDPY.cpy:274-277 app/cpy/CSUTLDPY.cpy:284 app/cpy/CSUTLDPY.cpy:323-331 | Under the documented entry (PERFORM EDIT-DATE-CCYYMMDD THRU EDIT-DATE-CCYYMMDD-EXIT, header lines 7-9), the gate at 274 tests WS-EDIT-DATE-IS-VALID, which is always false there: 19 sets the invalid state at chain start and the only TRUE-writer (327) lies after every exit target. The LE cross-check EDIT-DATE-LE (284-325) and the SET at 327 are unreachable on every path — the validator can never report a date as valid and the CEEDAYS verification never runs. |
| A-192 | D8 | MEDIUM | ● | _unassigned | app/app-vsam-mq/cbl/COACCT01.cbl:245 app/app-vsam-mq/cbl/COACCT01.cbl:540-572 app/app-vsam-mq/cbl/CODATE01.cbl:194 app/app-vsam-mq/cbl/CODATE01.cbl:444-476 | Queue-open flags (REPLY-QUEUE-OPEN/RESP-QUEUE-OPEN/ERR-QUEUE-OPEN) are SET TO TRUE on open (245/279/314; 194/228/263) and never cleared after close. The close-error branches (COACCT01.cbl:567-572, 589-594, 612-618; CODATE01.cbl:471-476, 493-498, 516-522) PERFORM 8000-TERMINATION, which re-tests the still-true flag and re-closes — on a persistent MQCLOSE failure the cycle 8000→close→8000 recurses without bound until abend, instead of terminating. |
| A-193 | D8 | LOW | ● | _unassigned | app/cbl/CSUTLDTC.cbl:105-108 app/cbl/CSUTLDTC.cbl:122 app/cbl/CSUTLDTC.cbl:52 | MOVE WS-DATE-TO-TEST (variable-length group: 2-byte binary Vstring-length + 10 date chars = 12 bytes) TO WS-DATE PIC X(10) truncates right and overwrites the correctly-moved date with a binary-length prefix plus 8 text bytes, corrupting the 'TstDate' field of WS-MESSAGE returned to callers via LS-RESULT. Diagnostic-only impact. |
| A-194 | D8 | LOW | ● | _unassigned | app/cbl/CSUTLDTC.cbl:62 app/cbl/CSUTLDTC.cbl:129-130 | 88 FC-INVALID-DATE is valued X'0000000000000000' — the all-zeros LE SUCCESS token — so the name contradicts the value and the branch text ('Date is valid'). Behavior as written is correct; the contradictory naming invites a future "fix" that inverts it. |
| A-195 | D8 | LOW | ● | _unassigned | app/app-vsam-mq/cbl/COACCT01.cbl:37 app/app-vsam-mq/cbl/COACCT01.cbl:57 app/app-vsam-mq/cbl/COACCT01.cbl:371 app/app-vsam-mq/cbl/CODATE01.cbl:320 | Dead stores in the MQ clones: SAVE-REPLY2Q written (371; CODATE01.cbl:320) never read; COACCT01's WS-DATE-TIME (WS-MMDDYYYY/WS-TIME, 37-38) initialized but never populated — date template left over from CODATE01; MQ-QUEUE written (340/553/575/598) never read by any MQ call. |
| A-196 | D4 | LOW | ● | _unassigned | app/app-transaction-type-db2/jcl/TRANEXTR.jcl:37 app/app-transaction-type-db2/jcl/TRANEXTR.jcl:48 app/app-transaction-type-db2/jcl/TRANEXTR.jcl:76-84 app/app-transaction-type-db2/jcl/TRANEXTR.jcl:106-111 | Extract records are fixed at 60 bytes (LRECL=60 backups, CAST AS CHAR(60)); CAST(TR_DESCRIPTION AS CHAR(50)) (and TRC_CAT_DATA) silently truncate any longer description, so reference data wider than the fixed width is lost from the report feed with no warning. |
| A-197 | S2 | LOW | ● | _unassigned | app/app-vsam-mq/cbl/COACCT01.cbl:229-231 app/app-vsam-mq/cbl/COACCT01.cbl:393-457 | The MQ account-inquiry transaction returns the full account record (balance, credit limits, status) to any message on the trigger queue. Input is opened with MQOO-SAVE-ALL-CONTEXT but the saved context is never validated and no authorization/identity check exists anywhere in the program (read end to end). |

### Severity tally (193 judged findings; A-186…A-189 carry no severity)

- HIGH: 32 — A-005, A-006, A-014, A-015, A-016, A-026, A-032, A-033, A-042, A-043, A-052, A-053, A-056, A-071, A-079, A-080, A-106, A-108, A-127, A-129, A-132, A-160, A-161, A-162, A-163, A-167, A-168, A-171, A-181, A-182, A-183, A-191.
- MEDIUM: 57 — A-002, A-007, A-008, A-020, A-022, A-024, A-031, A-034, A-035, A-039, A-040, A-044, A-054, A-055, A-060, A-061, A-062, A-064, A-066, A-068, A-072, A-076, A-078, A-083, A-085, A-086, A-090, A-092, A-093, A-096, A-100, A-104, A-105, A-112, A-117, A-119, A-125, A-128, A-135, A-139, A-140, A-141, A-142, A-144, A-145, A-147, A-154, A-155, A-157, A-164, A-165, A-169, A-172, A-173, A-178, A-180, A-192.
- LOW: 104 — all remaining classed findings (A-001, A-003, A-004, A-009–A-013, A-017–A-019, A-021, A-023, A-025, A-027–A-030, A-036–A-038, A-041, A-045–A-051, A-057–A-059, A-063, A-065, A-067, A-069, A-070, A-073–A-075, A-077, A-081, A-082, A-084, A-087–A-089, A-091, A-094, A-095, A-097–A-099, A-101–A-103, A-107, A-109–A-111, A-113–A-116, A-118, A-120–A-124, A-126, A-130, A-131, A-133, A-134, A-136–A-138, A-143, A-146, A-148–A-153, A-156, A-158, A-159, A-166, A-170, A-174–A-177, A-179, A-184, A-185, A-190, A-193–A-197).
- Total: 32 + 57 + 104 = 193 (the 4 extra observations A-186…A-189 are uncounted and carry no severity token).

### Per-class finding counts (class attributions; A-103 and A-108 count in both their classes)

| class | findings | ids |
|---|---|---|
| D1 | 21 | A-017, A-025, A-036, A-050, A-051, A-061, A-069, A-070, A-079, A-094, A-095, A-121, A-122, A-130, A-137, A-147, A-148, A-161, A-174, A-180, A-191 |
| D2 | 2 | A-108, A-112 |
| D3 | 5 | A-083, A-093, A-101, A-140, A-160 (plus A-056 attributed by the hunt) |
| D4 | 18 | A-013, A-020, A-024, A-039, A-067, A-078, A-091, A-105, A-114, A-133, A-134, A-142, A-155, A-156, A-171, A-177, A-178, A-196 |
| D5 | 18 | A-001, A-021, A-030, A-031, A-056, A-057, A-058, A-059, A-102, A-115, A-116, A-126, A-135, A-143, A-157, A-158, A-179, A-190 |
| D6 | 6 | A-042, A-080, A-097, A-123, A-182, A-183 |
| D7 | 32 | A-002, A-003, A-010, A-022, A-023, A-029, A-040, A-041, A-055, A-060, A-098, A-103, A-104, A-106, A-108, A-110, A-117, A-118, A-119, A-120, A-127, A-128, A-129, A-136, A-141, A-144, A-145, A-146, A-168, A-169, A-170, A-172 |
| D8 | 62 | A-004, A-009, A-011, A-012, A-018, A-019, A-027, A-028, A-032, A-034, A-035, A-037, A-038, A-043–A-049, A-062–A-065, A-071–A-075, A-081, A-082, A-089, A-099, A-103, A-107, A-109, A-111, A-113, A-124, A-131, A-138, A-139, A-149–A-153, A-162–A-166, A-173, A-175, A-176, A-181, A-184, A-185, A-192–A-195 |
| D9 | 5 | A-068, A-086, A-092, A-100, A-159 |
| S1 | 6 | A-005, A-006, A-007, A-008, A-014, A-096 |
| S2 | 13 | A-015, A-016, A-026, A-033, A-052, A-066, A-076, A-077, A-125, A-132, A-154, A-167, A-197 |
| S3 | 2 | A-053, A-054 |
| OTHER (outside the 14-class catalog) | 5 | A-084 (data-exposure), A-085 (money-trunc), A-087 (diagnostics), A-088 (aix-wiring), A-090 (seed-data) |
| uncounted observations | 4 | A-186, A-187, A-188, A-189 (reporting.j1 extras) |

## Per-unit sections

One section per unit (the 15 domain units plus `_unassigned`): that unit's
A-ids with one-line statements, its manual-class hunt verdicts (as recorded by
its judge packet, "none found" claims included), and its candidate accounting
(confirmed/dismissed per scanned class; deferred was 0 everywhere). The three
excavated units are marked and their findings include folded-in excavation ▲
markers.

### authentication-and-session (packet authentication-and-session.j1) — EXCAVATED

12 findings: A-001 … A-012.

- A-001 (D5 LOW ●) sign-on header date displayed mm/dd/yy — century truncated, display-only.
- A-002 (D7 MED ●) RECEIVE RESP/RESP2 never evaluated before the USRSEC READ overwrites them — failed receive proceeds on stale (possibly previous user's) input.
- A-003 (D7 LOW ●) re-send paths skip MOVE LOW-VALUES — USERIDO/PASSWDO sent from uninitialized working storage.
- A-004 (D8 LOW ●) dead stores: WS-REAS-CD written twice never read; WS-ERR-FLG 'Y' writes have no reader.
- A-005 (S1 HIGH ●) password checked by plain equality against the cleartext VSAM field — no hash or salt [app/cbl/COSGN00C.cbl:211-223].
- A-006 (S1 HIGH ●) all 10 seed accounts share the literal plaintext password 'PASSWORD' in in-stream JCL [app/jcl/DUSRSECJ.jcl:35-44].
- A-007 (S1 MED ●) password upper-cased before compare — case-insensitive matching shrinks the keyspace.
- A-008 (S1 MED ●) no attempt counter, lockout or delay on failed sign-on — unlimited online guessing.
- A-009 (D8 LOW ●) DFHCOMMAREA declared never referenced; RETURN sends a mostly-fresh commarea with user-id set even on failed attempts.
- A-010 (D7 LOW ●) SEC-USR-TYPE never validated — any non-'A' value silently routes to the non-admin menu.
- A-011 (D8 LOW ●) CURTIME designed with an AM/PM marker position that is never written.
- A-012 (D8 LOW ●) CCDA-THANK-YOU constant dead; PF3 uses the near-duplicate CCDA-MSG-THANK-YOU.

Manual-hunt verdicts: D1 none found; D6 none found; D8 findings A-004, A-009,
A-011, A-012; S2 none found (only role decision reads server-side
SEC-USR-TYPE; downstream re-verification not assessable from this packet); D3
none found.
Candidate accounting: 38 candidates — D4 27 (0 confirmed/27 dismissed), D5 6
(5/1), D7 3 (0/3), S1 2 (1/1); 0 deferred.
Excavation note: Protocol A unit — 13 excavation ▲ markers folded in per the
judge fragment: 12 confirmed into A-001…A-012, 1 dismissed (CTRL=ALARM,
app/bms/COSGN00.bms:19 — a declared mapset attribute doing exactly what it
specifies, an intent/UX question, not an AS-IS defect in any class); the
merge part does not re-count them.

### user-administration (packet user-administration.j1)

7 findings: A-013 … A-019.

- A-013 (D4 LOW ●) admin-menu capacity limits mutually inconsistent (OCCURS 9 / fill 10 / map 12 / validated 6).
- A-014 (S1 HIGH ●) screen-entered password written/rewritten to USRSEC unencrypted.
- A-015 (S2 HIGH ●) none of the five programs checks the operator's role — CRUD reachable by a non-admin; CDEMO-USER-TYPE never tested.
- A-016 (S2 HIGH ●) USRTYPE validated only non-blank — an operator can mint an 'A' (Admin) account.
- A-017 (D1 LOW ●) "This option is not installed" fall-through dead — no 'DUMMY' sentinel exists in the table.
- A-018 (D8 LOW ●) WS-USR-MODIFIED and CDEMO-CU03-NEXT-PAGE-FLG declared/set, never read — dead flags.
- A-019 (D8 LOW ●) WS-USER-DATA OCCURS 10 never referenced — dead storage.

Manual-hunt verdicts: D1 finding A-017; D6 none found; D8 findings A-018,
A-019 (symbolic-map idiom recorded ○, not a defect); S2 findings A-015, A-016
(unguarded user-id delete folded into A-015); D3 none found.
Candidate accounting: 60 candidates — D4 20 (1/19), D5 15 (0/15), D7 23
(0/23), S1 2 (0/2); 0 deferred.

### menu-navigation (packet menu-navigation.j1)

10 findings: A-020 … A-029.

- A-020 (D4 MED ●) menu table OCCURS 12 over 11 initialized entries — slot 12 is undefined overlay storage.
- A-021 (D5 LOW ●) menu header displays a 2-digit year — display-only.
- A-022 (D7 MED ●) WHEN OTHER XCTL has no program-existence check — missing target program abends instead of a graceful message.
- A-023 (D7 LOW ●) BUILD-MENU-OPTIONS silently discards rows beyond 12 (unreachable as-is).
- A-024 (D4 MED ●) admin check indexes the 12-slot table with a WS-OPTION that just failed validation — out-of-range subscript.
- A-025 (D1 LOW ●) 'DUMMY' PGMNAME branch unreachable — no entry produces the sentinel.
- A-026 (S2 HIGH ●) the only role check can never fire (all options marked 'U') — 'Transaction Add' XCTLs to COTRN02C for regular users [app/cbl/COMEN01C.cbl:136-143].
- A-027 (D8 LOW ●) MOVE WS-PGMNAME TO CDEMO-FROM-PROGRAM executes twice consecutively — dead duplicate store.
- A-028 (D8 LOW ●) USRSEC file value + CSUSR01Y copybook dead in this program.
- A-029 (D7 LOW ●) RECEIVE RESP/RESP2 captured never inspected — stale input on failed RECEIVE.

Manual-hunt verdicts: D1 finding A-025 (dead admin-guard branch reported as
A-026/S2, dead WHEN OTHER as A-023); D6 none found; D8 findings A-027, A-028;
S2 finding A-026; D3 none found.
Candidate accounting: 22 candidates — D4 16 (2/14), D5 3 (3/0), D7 3 (2/1); 0
deferred.

### card-management (packets card-management.j1 + card-management.j2)

26 findings: A-030 … A-055 (j1: A-030…A-038; j2: A-039…A-055).

- A-030 (D5 LOW ●) 2-digit display year on all three card screens — display-only.
- A-031 (D5 MED ●) expiry STRING-built from independently edited parts — 2026-02-31 or already-dead expiries can be committed.
- A-032 (D8 HIGH ●) CCUP-NEW-CVV-CD never loaded yet written on REWRITE — every update blanks the stored CVV (duplicate of A-043).
- A-033 (S2 HIGH ●) no role check in any of the three programs — any user can list/view/update any card (duplicate of A-052).
- A-034 (D8 MED ●) stray token `I` — the source as written cannot compile (≈ A-045).
- A-035 (D8 MED ●) ENTER dereferences WS-EDIT-SELECT(0) when no row selected — guard 88 declared never used (≈ A-044).
- A-036 (D1 LOW ●) unreferenced dead paragraphs in COCRDLIC/COCRDSLC (= A-050 + A-051).
- A-037 (D8 LOW ●) copy-paste debris: duplicated WHEN, wrong LIT-CCLISTMAP value 'CCRDSLA', doubled CRDNAMEO, dead WS-RETURN-FLAG (overlaps A-046 + A-049).
- A-038 (D8 LOW ●) row-1 select-error branch omits the cursor reposition that rows 2-7 apply.
- A-039 (D4 MED ●) page counter PIC 9(1) wraps 9→0 on the 10th page — first-page guard permanently lost.
- A-040 (D7 MED ●) READPREV end-of-browse misreported as a generic file error.
- A-041 (D7 LOW ◐) a suppressed lock failure would be reported as "Changes committed".
- A-042 (D6 HIGH ●) priming READPREV discards the boundary record — every page-up drops a record; PF7 on "page 1" re-reads forward and shows page 2 [app/cbl/COCRDLIC.cbl:1294].
- A-043 (D8 HIGH ●) every successful update destroys the card's stored CVV (j2's independent report of A-032).
- A-044 (D8 MED ●) out-of-range subscript read on WS-EDIT-SELECT(0) on ENTER (j2's report of A-035).
- A-045 (D8 LOW ●) stray `I` operand — attribute byte also moved into subscript (j2's report of A-034).
- A-046 (D8 LOW ●) same WHEN condition twice in one EVALUATE; CRDNAMEO listed twice in one MOVE.
- A-047 (D8 LOW ◐) error-highlight guard wrapped in the unrelated WS-RETURN-MSG-OFF condition.
- A-048 (D8 LOW ●) MORE-RECORDS-TO-READ set never tested; FIRST/LAST-ACCT writers with commented-out readers; ABEND fields written, never displayed.
- A-049 (D8 LOW ●) dead storage/literals across all three programs (LIT-CCLISTMAP 'CCRDSLA', 88 CODING-TO-BE-DONE never set, more).
- A-050 (D1 LOW ●) 9150-GETCARD-BYACCT never performed — the read-by-account path is unreachable.
- A-051 (D1 LOW ●) SEND-PLAIN-TEXT/SEND-LONG-TEXT dead debug paragraphs ("Dont use in production").
- A-052 (S2 HIGH ●) no authorization check anywhere; role only SET, never tested; header promises admin/non-admin behavior that does not exist (j2's report of A-033).
- A-053 (S3 HIGH ●) update writes a new account id without comparing the record's own — card silently reassigned to any account.
- A-054 (S3 MED ◐) expiry day unvalidated, shown as OLD value while the NEW value is written.
- A-055 (D7 MED ◐) RESP codes captured never tested on RECEIVE/SEND/STARTBR in all three programs.

Manual-hunt verdicts (j1): D1 finding A-036; D6 none found; D8 findings A-032,
A-034, A-035, A-037, A-038; S2 finding A-033; D3 none found.
Manual-hunt verdicts (j2): D1 findings A-050, A-051; D6 finding A-042; D8
findings A-043…A-049; S2 finding A-052; D3 none found.
Candidate accounting: 65 candidates — j1: D5 15 (9/6); j2: D4 30 (1/29), D7 20
(3/17); 0 deferred.
Note: the two packets read overlapping files; the duplicate pairs are listed
under Discrepancies above and were kept verbatim per merge instructions.

### account-management (packets account-management.j1 + account-management.j2)

22 findings: A-056 … A-077 (j1: A-056…A-066; j2: A-067…A-077).

- A-056 (D5 HIGH ●) all four date "edits" PERFORM a stub — garbage dates confirmed and persisted; every date field renders red (D3 stub-body attribution recorded by the hunt).
- A-057 (D5 LOW ●) both screens display MM/DD/YY truncated century — display-only.
- A-058 (D5 LOW ●) DOB commarea fields PIC X(08) despite the -YYYY-MM-DD name — layout trap, consistent today.
- A-059 (D5 LOW ◐) CODATECN-2YY positions 9-10 named "YY" but receive the DAY.
- A-060 (D7 MED ●) unlisted COULD-NOT-LOCK failure reported as "Changes committed" — edits silently discarded.
- A-061 (D1 MED ●) DID-NOT-FIND guards test 88s whose only SETs are commented out — dead guards, uninitialized record displayed.
- A-062 (D8 MED ●) batch output writes literal 2525.00 only for zero debits; stale values across records otherwise.
- A-063 (D8 LOW ●) reissue-date MOVE immediately overwritten by STRING — dead statement (= A-075).
- A-064 (D8 MED ●) phone-blank test repeats NUMA where NUMC is meant — malformed phones pass (= A-072).
- A-065 (D8 LOW ◐) 0000-MAIN-EXIT defined twice with identical bodies (= A-074).
- A-066 (S2 MED ◐) CAUP locks/REWRITEs masters with no in-transaction auth check — the menu gate is UI-side only.
- A-067 (D4 LOW ●) CBACT01C writes magic amounts (2525.00, seeded balances) instead of source data (judge-found, beyond candidates).
- A-068 (D9 MED ●) three output files rely on implicit close; abend paths lose buffered records.
- A-069 (D1 LOW ●) dead DID-NOT-FIND guards in both fetch flows (j2's report of A-061).
- A-070 (D1 LOW ●) tautological IF END-OF-FILE='N' inside PERFORM UNTIL — FALSE branch unreachable in all three batch programs.
- A-071 (D8 HIGH ●) ACCT-UPDATE-RECORD omits ACCT-ADDR-ZIP and pads X(188) vs X(178) — every successful account update corrupts ZIP and GROUP-ID in the master [app/cbl/COACTUPC.cbl:418-433].
- A-072 (D8 MED ●) phone-blank copy-paste writes a malformed "()-…" phone (j2's report of A-064).
- A-073 (D8 LOW ●) cursor-positioning EVALUATE vacuous — all branches identical.
- A-074 (D8 LOW ●) duplicate 0000-MAIN-EXIT paragraph; CURRENT-DATE moved twice (j2's report of A-065).
- A-075 (D8 LOW ●) dead MOVE before an unconditional STRING (j2's report of A-063).
- A-076 (S2 MED ●) CAUP has no role or signed-on-session check; EIBCALEN=0 entry proceeds to the update screen.
- A-077 (S2 LOW ●) PF3 exit force-SETs CDEMO-USRTYP-USER into the shared commarea — admin session silently downgraded.

Manual-hunt verdicts (j1): D1 finding A-061; D6 none found; D8 findings
A-062–A-065; S2 finding A-066; D3 finding A-056 (stub body, filed under D5).
Manual-hunt verdicts (j2): D1 findings A-069, A-070 (dead DID-NOT-FIND-*
guards; tautological `IF END-OF-FILE = 'N'` in all three batch programs); D6
none found; D8 findings A-071–A-075; S2 findings A-076, A-077; D3 none
found.
Candidate accounting: 117 candidates — j1: D5 55 (25/30), D7 14 (1/13); j2: D4
42 (0/42), D9 6 (3/3); 0 deferred.

### interest-calculation (packet interest-calculation.j1) — EXCAVATED

13 findings: A-078 … A-090.

- A-078 (D4 MED ◐) TRAN-ID uniqueness rests on a run-local counter that saturates at 999999 and resets every run — same-day reruns collide.
- A-079 (D1 HIGH ●) loop ELSE branch dead — the final-account flush can never execute [app/cbl/CBACT04C.cbl:188-222].
- A-080 (D6 HIGH ●) last account's interest never posted — control-break flush dead (consequence of A-079).
- A-081 (D8 LOW ●) WS-RECORD-COUNT incremented, never read — dead counter.
- A-082 (D8 LOW ◐) PARM-LENGTH never checked — a short/missing EXEC PARM propagates uninitialized bytes into every TRAN-ID.
- A-083 (D3 MED ●) 1400-COMPUTE-FEES is an empty stub PERFORMed on the money path.
- A-084 (OTHER:data-exposure LOW ●) every TCATBALF record (account IDs + balances) DISPLAYed to SYSOUT.
- A-085 (OTHER:money-trunc MED ●) interest COMPUTE lacks ROUNDED — systematic under-crediting per row.
- A-086 (D9 MED ◐) error paths abend without any CLOSE — posted interest without its transaction records, no rollback.
- A-087 (OTHER:diagnostics LOW ●) open-failure message names the wrong dataset ('DALY REJECTS FILE').
- A-088 (OTHER:aix-wiring LOW ◐) alternate-key READ needs a XREFFIL1 DD the program never names — wiring resolves only by convention.
- A-089 (D8 LOW ●) FD-ACCT-DATA declared twice with different lengths/payloads — future references ambiguous.
- A-090 (OTHER:seed-data MED ●) group 'A000000000' rate 15.00 vs fallback 'DEFAULT' 0.00 — fallback accounts accrue nothing on type 07.

Manual-hunt verdicts: D1 finding A-079 (dead ELSE in the main loop); D6
finding A-080 (final-account control-break flush never runs); D8 findings
A-081, A-082, A-089; S2 none found; D3 finding A-083 (1400-COMPUTE-FEES
stub).
Candidate accounting: 21 candidates — D4 13 (1/12), D5 3 (0/3), D9 5 (5/0); 0
deferred.
Excavation note: Protocol A unit — 10 excavation ▲ markers folded in, all
confirmed; A-079/A-080 glyph upgraded ◐→● by the judge worker.

### transaction-posting (packet transaction-posting.j1) — EXCAVATED

23 findings: A-091 … A-113.

- A-091 (D4 LOW ●) PIC 9(09) counters ADD 1 with no ON SIZE ERROR — silent truncation past 999,999,999.
- A-092 (D9 MED ●) IO-error abend closes nothing — buffered output lost, no checkpoint/restart.
- A-093 (D3 MED ●) CBTRN01C "posts" but performs display-only lookups — nothing is persisted.
- A-094 (D1 LOW ●) three files opened/closed never read/written; copybooks COPYed unused — dead resources.
- A-095 (D1 LOW ◐) CBTRN01C referenced nowhere corpus-wide — a dead module whose name promises posting.
- A-096 (S1 MED ●) full 350-byte records including the 16-byte PAN DISPLAYed to the job log.
- A-097 (D6 LOW ●) CBTRN01C's EOF guard protects only the DISPLAY — last record looked up twice; empty input produces one garbage iteration.
- A-098 (D7 LOW ●) close-error branch prints the wrong file's message and status.
- A-099 (D8 LOW ●) FD records reused across different payloads/lengths — wrong-record moves compile cleanly.
- A-100 (D9 MED ◐) master KSDS opened for OUTPUT — history survival depends on load-vs-extend semantics; interrupted sequence loses the master.
- A-101 (D3 LOW ●) "* ADD MORE VALIDATIONS HERE" — the validation set is explicitly incomplete.
- A-102 (D5 LOW ◐) expiry decision is a raw string compare — correct only if both sides are 'YYYY-MM-DD'.
- A-103 (D7/D8 LOW ●) reason codes last-writer-wins — an overlimit transaction's 102 cause is masked by 103.
- A-104 (D7 MED ◐) three per-transaction updates with no atomicity/checkpoint — a rerun aborts on the first duplicate key.
- A-105 (D4 MED ●) money arithmetic lacks ON SIZE ERROR — overflow corrupts balances and the limit check.
- A-106 (D7 HIGH ●) failed account REWRITE silently swallowed — balances inconsistent, transaction still written.
- A-107 (D8 LOW ●) reason 109 written where every reader precedes it — flag dead on arrival.
- A-108 (D2/D7 HIGH ●) TRAN-ID taken verbatim as prime key, WRITE without INVALID KEY — one duplicate abends the run mid-file [app/cbl/CBTRN02C.cbl:425] [app/cbl/CBTRN02C.cbl:562-578].
- A-109 (D8 LOW ◐) "TRANSACTIONS PROCESSED" display includes rejects — ops reconciliation misled.
- A-110 (D7 LOW ●) rejects-file close-error prints another file's status.
- A-111 (D8 LOW ●) DALYREJS JCL comment contradicts content (defines the rejects GDG, claims it deletes the master).
- A-112 (D2 MED ◐) SHAREOPTIONS(2 3) master with read-then-REWRITE and no record locking — a concurrent CICS update is lost undetected.
- A-113 (D8 LOW ●) guard IF ...='N' inside PERFORM UNTIL ...='Y' — the ELSE is unreachable in both programs.

Manual-hunt verdicts: D1 findings A-094, A-095 (dead resources in CBTRN01C;
CBTRN01C unreferenced corpus-wide); D6 finding A-097 (CBTRN01C loop tail
re-processes the last record; none found in CBTRN02C); D8 findings A-099,
A-103, A-107, A-109, A-111, A-113; S2 none found; D3 findings A-093, A-101.
Candidate accounting: 32 candidates — D4 17 (2/15), D5 3 (0/3), D9 12 (4/8); 0
deferred.
Excavation note: Protocol A unit — 19 excavation ▲ markers folded in, all
confirmed, glyphs unchanged; A-095 and A-113 are the judge's own hunt findings,
not markers.

### transaction-inquiry (packet transaction-inquiry.j1)

12 findings: A-114 … A-125.

- A-114 (D4 LOW ●) pagination hardcoded to exactly 10 rows via scattered literals — map and loops silently desynchronize (judge-found, beyond candidates).
- A-115 (D5 LOW ●) all three screens render the header date mm/dd/yy — display-only.
- A-116 (D5 LOW ●) transaction rows render a 2-digit year — display-only.
- A-117 (D7 MED ●) RECEIVE RESP/RESP2 captured never evaluated in all three programs (judge-found).
- A-118 (D7 LOW ●) READPREV ENDFILE silently zeroes TRAN-ID — ADD would mint TRAN-ID 1 (judge-found).
- A-119 (D7 MED ◐) STARTBR NOTFND sets EOF without ERR-FLG — ENDBR/READNEXT run against a browse never established (judge-found).
- A-120 (D7 LOW ◐) empty TRANSACT file blocks the first screen-added transaction with a misleading message (judge-found).
- A-121 (D1 LOW ◐) COTRN02C MAIN-PARA trailing RETURN unreachable.
- A-122 (D1 LOW ●) WHEN OTHER branches unreachable — WS-IDX always in 1..10.
- A-123 (D6 LOW ●) page number stale after backward EOF — no record loss found in either browse direction.
- A-124 (D8 LOW ●) grep-verified declaration-only dead data across all three programs.
- A-125 (S2 MED ◐) no authorization or role check anywhere in the unit's six files — WRITE path reachable by transid alone.

Manual-hunt verdicts: D1 findings A-121, A-122; D6 finding A-123 (stale page
number on backward EOF, no record loss); D8 finding A-124; S2 finding A-125
(zero EIBUSR/security/role references across all six files); D3 none found.
Candidate accounting: 49 candidates — D4 9 (0/9), D5 16 (11/5), D7 24 (0/24);
0 deferred.

### bill-payment (packet bill-payment.j1)

7 findings: A-126 … A-132.

- A-126 (D5 LOW ●) screen date rendered with a 2-digit year — display-only; persisted timestamps keep 4 digits.
- A-127 (D7 HIGH ●) failed payment WRITE still debits and REWRITEs — balance zeroed with no bill-payment transaction record.
- A-128 (D7 MED ●) failed account REWRITE not backed out — committed payment without balance change; a retry doubles it.
- A-129 (D7 HIGH ●) CONF-PAY-YES never re-checks ERR-FLG between PERFORMs — the payment completes after "Account ID NOT found..." with a garbage card number [app/cbl/COBIL00C.cbl:210-235].
- A-130 (D1 LOW ●) NOT = SPACES AND LOW-VALUES clause can never be false — dead condition.
- A-131 (D8 LOW ●) WS-USR-MODIFIED dead state.
- A-132 (S2 HIGH ●) the money path never consults the session identity the commarea carries — any terminal can pay (debit) any account.

Manual-hunt verdicts: D1 finding A-130 (always-true guard clause); D6 none
found; D8 finding A-131 (WS-USR-MODIFIED dead state); S2 finding A-132 (money
path never consults session identity); D3 none found.
Candidate accounting: 16 candidates — D4 3 (0/3), D5 4 (3/1), D7 9 (5/4); 0
deferred.

### customer-data-management (packet customer-data-management.j1)

9 findings: A-133 … A-141.

- A-133 (D4 LOW ●) ERR-SEQUENCE PIC 9(07) receives a 9-digit sequence — error report identifies the wrong source record.
- A-134 (D4 LOW ●) all five export record builders hardcode branch '0001'/region 'NORTH' (judge-found, beyond candidates).
- A-135 (D5 MED ●) export timestamp STRINGs 22 chars into a 26-char field; fractional seconds hardcoded '.00'.
- A-136 (D7 LOW ●) a failed error-file WRITE is still counted as written in the final statistics.
- A-137 (D1 LOW ●) outer IF END-OF-FILE='N' vacuously true — redundant always-true guard.
- A-138 (D8 LOW ●) every customer record DISPLAYed twice per run.
- A-139 (D8 MED ●) CEE3ABD called with no USING arguments in CBEXPORT/CBIMPORT — undefined abend code.
- A-140 (D3 MED ●) 3000-VALIDATE-IMPORT is a stub that prints "No validation errors detected" — imported records written with zero integrity checks.
- A-141 (D7 MED ●) every CLOSE executed without checking FILE STATUS (judge-found) — a failed close ends step-successful.

Manual-hunt verdicts: D1 finding A-137 (vacuously true END-OF-FILE guard); D6
none found; D8 findings A-138, A-139; S2 none found; D3 finding A-140
(3000-VALIDATE-IMPORT stub).
Candidate accounting: 62 candidates — D4 41 (1/40), D5 6 (2/4), D7 1 (1/0),
D9 14 (0/14); 0 deferred.

### transaction-type-reference (packet transaction-type-reference.j1)

13 findings: A-142 … A-154.

- A-142 (D4 MED ●) PIC 9(1) page counter overflows on the 10th page — beyond 9 pages the counter/state are corrupted; PF7 refuses to page back.
- A-143 (D5 LOW ●) both screens display a 2-digit run date — display-only, cosmetic century ambiguity.
- A-144 (D7 MED ●) 9999-ABEND never abends — after a fatal error the batch continues processing.
- A-145 (D7 MED ●) OPEN failure only DISPLAYs — the batch hangs in a never-terminating READ loop.
- A-146 (D7 LOW ●) SQLCODE +100 (normal end of cursor) flagged and reported as a cursor error.
- A-147 (D1 MED ●) two identical WHEN PF07 AND CA-FIRST-PAGE branches — the first (empty) wins; F7 on page 1 does nothing.
- A-148 (D1 LOW ●) WHEN DATA-WAS-CHANGED-BEFORE-UPDATE can never be true — the 88 is never SET; concurrent-change recovery dead.
- A-149 (D8 LOW ●) LOW-VALUES moved to the same field twice — the description is never blanked.
- A-150 (D8 LOW ●) SET FLG-ROW-DESCRIPTION-NOT-OK is a dead store, overwritten unconditionally.
- A-151 (D8 LOW ●) dead-declaration cluster in COTRTLIC (7-key delete-filter array, never-performed SEND-PLAIN-TEXT, more).
- A-152 (D8 LOW ●) dead-declaration cluster in COTRTUPC (including a REDEFINES of itself).
- A-153 (D8 LOW ●) 8th map row defined but only 7 driven — dead screen real estate.
- A-154 (S2 MED ◐) neither program checks the commarea user type before destructive DB writes — a CTLI/CTTU task self-asserts ADMIN/USER.

Manual-hunt verdicts: D1 findings A-147, A-148; D6 none found; D8 findings
A-149–A-153; S2 finding A-154 (◐, enforcement by callers outside the
packet); D3 none found.
Candidate accounting: 58 candidates — D4 21 (1/20), D5 11 (6/5), D7 25 (2/23),
D9 1 (0/1); 0 deferred.

### authorization-processing (packet authorization-processing.j1)

16 findings: A-155 … A-170.

- A-155 (D4 MED ●) OCCURS 20 page-key array subscripted by an unbounded page number — page 21+ clobbers adjacent commarea fields.
- A-156 (D4 LOW ●) display counters narrower than the counters/balances they receive — silent truncation on the summary screen.
- A-157 (D5 MED ●) purge expiry decided by raw YYDDD subtraction — December records over-qualified and deleted in January; century-crossing records never purged.
- A-158 (D5 LOW ●) authorization dates carry no century anywhere — DB2's fixed window decides.
- A-159 (D9 LOW ●) loader/unloader 9999-ABEND paragraphs GOBACK with input files still open — no matching CLOSE on error paths.
- A-160 (D3 HIGH ●) 5600-READ-PROFILE-DATA is a CONTINUE-only stub before every authorization decision — card-active/account-open/fraud checks never run; sufficient balance approves [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:647-654].
- A-161 (D1 HIGH ●) decline reasons for not-active/closed/fraud unreachable — zero SETs anywhere in the unit.
- A-162 (D8 HIGH ●) root-delete guard tests the same counter twice — summaries DLETed while their children still exist.
- A-163 (D8 HIGH ●) MQ reply buffer/pointer never reset — replies concatenate; the 200-byte buffer overflows after ~3 messages.
- A-164 (D8 MED ●) checkpoint throttles compare PIC 9(8) to PIC X(05) byte-wise — mid-run CHKP effectively dead.
- A-165 (D8 MED ●) purge decrements working storage only — surviving roots keep stale counts and amounts.
- A-166 (D8 LOW ●) dead-code cluster across the unit (never-set switches, dead ACCEPTs, reused checkpoint ID, debug DISPLAY).
- A-167 (S2 HIGH ◐) commarea user id/type never read by any program in the unit — account lookup, PII display and fraud mark/remove execute with no in-code role check.
- A-168 (D7 HIGH ●) permanent READ error leaves EOF flags unset — the PERFORM UNTIL loops spin forever.
- A-169 (D7 MED ●) NOTFND branches return normally — the screen keeps another customer's stale records beside the error message.
- A-170 (D7 LOW ●) unload/load silently drop records whose key fails IS NUMERIC — corrupted-key data disappears from the copies.

Manual-hunt verdicts: D1 finding A-161; D6 none found; D8 findings A-162–A-166;
S2 finding A-167 (◐, external CICS/RACF enforcement could exist outside the
unit); D3 finding A-160.
Candidate accounting: 124 candidates — D4 61 (2/59), D5 30 (19/11), D7 23
(0/23), D9 6 (4/2), S1 4 (0/4); 0 deferred.

### statements (packet statements.j1)

7 findings: A-171 … A-177.

- A-171 (D4 HIGH ●) unguarded ADD 1 past the 51×10 table bounds — the 11th transaction or 52nd card corrupts working storage and every statement after it [app/cbl/CBSTM03A.CBL:226-233].
- A-172 (D7 MED ●) unknown DD name or unimplemented operation returns the stale status (typically '00') — a no-op is indistinguishable from success.
- A-173 (D8 MED ◐) CREASTMT SPACE line carries stray paste-corruption text — inert comment at best, submission error at worst.
- A-174 (D1 LOW ●) WHEN OTHER of the 0000-START dispatch unreachable — every writer sets one of the five dispatched values.
- A-175 (D8 LOW ●) M03B-WRITE/'W' and M03B-REWRITE/'Z' declared on both sides, never set, never implemented — dead interface surface behind A-172.
- A-176 (D8 LOW ●) inner IF END-OF-FILE='N' duplicates the enclosing UNTIL — always true in the loop body.
- A-177 (D4 LOW ●) statement-name STRING into X(75) without ON OVERFLOW, then MOVE to X(50) — silent truncation twice.

Manual-hunt verdicts: D1 finding A-174; D6 none found; D8 findings A-173,
A-175, A-176; S2 none found; D3 none found.
Candidate accounting: 30 candidates — D2 2 (0/2), D4 16 (3/13), D5 1 (0/1),
D7 6 (1/5), D9 5 (0/5); 0 deferred.

### reporting (packet reporting.j1)

8 counted findings (A-178 … A-185) plus 4 uncounted extra observations
(A-186 … A-189).

- A-178 (D4 MED ●) JOB-LINES OCCURS 1000 redefines a 17×80 JCL deck — safety rests solely on the sentinel firing at JOB-LINES(17).
- A-179 (D5 LOW ●) screen header mm/dd/yy — display-only century truncation.
- A-180 (D1 MED ●) non-ERASE SEND branch unreachable — every error re-send wipes the user's typed selections.
- A-181 (D8 HIGH ●) date-range filter is dead logic (CONTINUE in-range, NEXT SENTENCE inside an in-line PERFORM out-of-range) — the declared Date Range never filters [app/cbl/CBTRN03C.cbl:173-178].
- A-182 (D6 HIGH ●) pending final card group never flushed at EOF — the last Account Total is missing from every report [app/cbl/CBTRN03C.cbl:197-204].
- A-183 (D6 HIGH ●) stale TRAN-AMT re-added at EOF — the last transaction is double-counted in the page and grand totals.
- A-184 (D8 LOW ●) WS-TRANSACT-EOF vestigial — 88 never set, flag never read.
- A-185 (D8 LOW ●) WS-ERR-FLG mechanism is dead stores — every error re-send never returns.
- A-186 … A-189 (uncounted extra observations): ignored RECEIVE return codes; empty DATEPARM ends RC 0 with an empty report; a partial JCL deck remains streamed on TDQ failure; 'NNNN' prefix in the IO-status display.

Manual-hunt verdicts: D1 finding A-180 (unreachable non-ERASE SEND branch); D6
findings A-182, A-183 (final Account Total never flushed at EOF; stale
TRAN-AMT double-added into page/grand totals at EOF — CORPT00C's JCL-writing
loop has a correct tail); D8 findings A-181, A-184, A-185; S2 none found
(CORPT00C carries no user-type check, but its menu entry is USRTYPE 'U', so no
role gate applies anywhere; report submission is a USER-level function and no
applied-elsewhere check is bypassed); D3 none found (every paragraph body
performs its named work).
Candidate accounting: 74 candidates — D4 11 (1/10), D5 50 (3/47), D7 7 (0/7),
D9 6 (0/6); 0 deferred.

### batch-orchestration (packet batch-orchestration.j1)

1 finding: A-190.

- A-190 (D5 LOW ●) CSUTLDWY century classification names exactly two outcomes (THIS-CENTURY 20, LAST-CENTURY 19) — any other century digits fall to the unnamed-condition path in the consumers.

Manual-hunt verdicts: D1 none found (COBSWAIT is straight-line code with zero
conditionals; CSUTLDWY is pure WORKING-STORAGE; INTRDRJ1's two EXEC steps are
unconditional; neither copybook nor program is dead); D6 none found (no loops
or control-break logic; INTRDRJ1's REPRO and IEBGENER steps manage their own
EOF/last-record handling); D8 none found (no duplicate conditions;
FLG-YEAR/MONTH/DAY 88-sets are mutually disjoint consumer data with live
consumers); S2 none found (batch-only artifacts, no screens/transactions/
endpoints; access control delegated to JES/RACF at job submission); D3 none
found (COBSWAIT performs exactly its promised function, INTRDRJ1 runs real
utilities, CSUTLDWY contains no procedure code to stub).
Candidate accounting: 27 candidates — D4 11 (0/11), D5 16 (2/14); 0 deferred.
Verdict for this unit: 1 finding (●); D1 D6 D8 S2 D3 all actively hunted,
none found.

### _unassigned (packet _unassigned.j1)

7 findings: A-191 … A-197.

- A-191 (D1 HIGH ●) EDIT-DATE-CCYYMMDD's gate is always false at the documented entry — the validator can never report a date as valid; the LE cross-check is unreachable on every path [app/cpy/CSUTLDPY.cpy:274-277].
- A-192 (D8 MED ●) MQ close-error branches re-test still-true open flags — unbounded recursion until abend on persistent MQCLOSE failure [app/app-vsam-mq/cbl/COACCT01.cbl:540-572].
- A-193 (D8 LOW ●) Vstring-length prefix truncation corrupts the 'TstDate' diagnostic field returned to callers.
- A-194 (D8 LOW ●) FC-INVALID-DATE valued as the LE SUCCESS token — contradictory naming invites an inverting "fix".
- A-195 (D8 LOW ●) dead stores in the MQ clones (SAVE-REPLY2Q, WS-DATE-TIME, MQ-QUEUE).
- A-196 (D4 LOW ●) TRANEXTR fixed 60-byte extract records silently truncate longer descriptions.
- A-197 (S2 LOW ●) the MQ account-inquiry transaction returns the full account record to any message — no authorization/identity check anywhere in the program.

Manual-hunt verdicts: D1 finding A-191 (CSUTLDPY.cpy unreachable LE check and
success-flag writer; commented-out DISPLAY/GOBACK lines are comments not
compiled paths; TRANEXTR.jcl COND codes consistent; no unreachable WHEN
branches in the MQ programs); D6 none found (only loop is the MQ drain — each
successful GET processed before the exit test, final GET only sets the flag,
last reply's sync-pointed PUT committed at task end; no control-break or
aggregation loops); D8 findings A-192–A-195 (CSUTLDTC REDEFINES conversions
valid, CSDB2RPY/CSDB2RWY flag usage consistent, REPLY/RESP-QUEUE-OPEN pairing
consistent in both MQ programs); S2 finding A-197 (no authorization/identity
check on account data over MQ; CODATE01 serves public system time only,
CSSTRPFY maps attention keys, JCL/copybooks expose no endpoints); D3 none
found (no paragraph with a name promising work has an empty/hardcoded body;
CSDB2RPY 9998-PRIMING-QUERY is a deliberate connectivity probe, CSUTLDPY
EDIT-DATE-CCYYMMDD's flag-only body is the fall-through chain initializer).
Candidate accounting: 560 candidates — D4 23 (2/21), D5 517 (0/517), D7 19
(0/19), S3 1 (0/1); 0 deferred.

## Dismissals and deferrals

Per class, the dominant dismissal reasons with counts, summed from the four
parts' dismissal-reason sections (1355 candidates judged: 137 confirmed, 1218
dismissed).

- D4 — 344 dismissed: overwhelmingly declarative PIC 9(n) field-width and
  record-layout constants matching VSAM/BMS/DBD/commarea contracts — not
  executable loop/array/pagination bounds; the standard CICS
  `OCCURS 1 TO 32767 DEPENDING ON EIBCALEN` DFHCOMMAREA idiom recurs across
  all parts. Largest groups: customer-data-management 40 (17 entity/record
  widths, 15 statistics/sequence counters, 7 date/time component widths, 1
  reason-code decoder), authorization-processing 59 (55 field sizes mirroring
  DBD/GSAM physical layouts), account-management.j2 42 (FD widths equal to
  copybook RECLNs), _unassigned 21, user-administration/menu-navigation 33
  (option-table constants and bounded WS-OPTION).
- D5 — 663 dismissed: scanner regex false positives — "YYYY"/"yy" matched
  inside 4-digit-year identifiers and century-safe literals (the very form D5
  requires), display-only mm/dd/yy screen headers never used in arithmetic,
  and, dominating the count, _unassigned's 517: 479 are the literal
  placeholder "YYYY" in LISTCAT.txt's sanitized catalog name and VOLSER
  serials, the rest 4-digit-year idioms or verified-correct date logic
  (self-documented 19/20-century window, full Gregorian leap rule).
- D7 — 162 dismissed: WHEN OTHER / default branches that are explicit error
  handling (RESP handlers setting an error flag + user message, 9999-ABEND
  paths, ROLLBACKs) or the intended validation-pass/default path; largest
  groups: transaction-inquiry 24 (14 handled fallbacks, 8 legitimate
  defaults, 2 defensive no-ops), user-administration 23,
  authorization-processing 23 (every scanned WHEN OTHER handles the error
  explicitly), transaction-type-reference 23, card-management.j2 17.
- D9 — 39 dismissed: OPENs paired with matching CLOSEs on the normal exit,
  with abnormal exits being deliberate CEE3ABD abends where z/OS step
  teardown closes the datasets; plus one scanner artifact (OPEN statements
  inside comments, DBUNLDGS). Largest group: customer-data-management 14
  (no GOBACK path leaves a file open — the broken no-arg CEE3ABD calls are
  themselves reported as A-139).
- S1 — 7 dismissed: screen labels/captions ("Password:" BMS INITIALs — not
  stored or compared credentials) and the four `PASSWD=NO` DBD declarations
  (absence of a credential, not plaintext material).
- D2 — 2 dismissed (statements.j1): the READ...REWRITE regex matched the
  level-88 operation-code declarations of the call interface; the unit never
  REWRITEs — all four VSAM files are opened INPUT only and CR-CNT/TR-CNT are
  step-local working storage in a single-threaded batch.
- S3 — 1 dismissed (_unassigned.j1): TRANEXTR.jcl's `||` concatenation sits
  in static JCL SYSIN for DSNTIAUL — no external input reaches the
  statement, no injection surface.

Deferrals: **no candidates deferred** — all four parts report zero deferred
for every scanned class in every packet (D2/D3/D4/D5/D7/D9/S1/S3 deferred = 0;
1355/1355 candidates disposed as confirmed or dismissed).

## Sources

Judge fragments (18, one per unit-grouped packet of
`retrospec/ledger/judge-plan.json`):

- retrospec/ledger/judge-findings/authentication-and-session.j1.md
- retrospec/ledger/judge-findings/user-administration.j1.md
- retrospec/ledger/judge-findings/menu-navigation.j1.md
- retrospec/ledger/judge-findings/card-management.j1.md
- retrospec/ledger/judge-findings/card-management.j2.md
- retrospec/ledger/judge-findings/account-management.j1.md
- retrospec/ledger/judge-findings/account-management.j2.md
- retrospec/ledger/judge-findings/interest-calculation.j1.md
- retrospec/ledger/judge-findings/transaction-posting.j1.md
- retrospec/ledger/judge-findings/transaction-inquiry.j1.md
- retrospec/ledger/judge-findings/bill-payment.j1.md
- retrospec/ledger/judge-findings/customer-data-management.j1.md
- retrospec/ledger/judge-findings/transaction-type-reference.j1.md
- retrospec/ledger/judge-findings/authorization-processing.j1.md
- retrospec/ledger/judge-findings/statements.j1.md
- retrospec/ledger/judge-findings/reporting.j1.md
- retrospec/ledger/judge-findings/batch-orchestration.j1.md
- retrospec/ledger/judge-findings/_unassigned.j1.md

Merge parts (this artifact assembled from them in the order part-1, part-2,
part-3a, part-3b):

- retrospec/ledger/judge-findings/_merge-part-1.md (66 findings; 254 candidates)
- retrospec/ledger/judge-findings/_merge-part-2.md (75 findings; 228 candidates)
- retrospec/ledger/judge-findings/_merge-part-3a.md (36 findings; 212 candidates)
- retrospec/ledger/judge-findings/_merge-part-3b.md (20 findings incl. 4 uncounted extra observations; 661 candidates)

Catalog and plan:

- retrospec/ledger/anomaly-candidates.json (deterministic scanner catalog:
  1355 candidates over 240 files, engine rg+re, stack cobol/jcl/sql)
- retrospec/ledger/judge-plan.json (18 judge-packets)
