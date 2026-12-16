# Anomalies (system, AS-IS)

Scope note: the three in-scope units (authentication-and-session, interest-calculation,
transaction-posting) were excavated and judged; 11 further decomposition units carry
scanned candidates (see `retrospec/ledger/anomaly-candidates.json`) but were OUT OF
SCOPE for this run — their candidate rows are marked "out of scope, unjudged" below,
which is a decision, not an oversight.

Judged inputs: `retrospec/units/authentication-and-session/anomaly-findings.md`,
`retrospec/units/interest-calculation/anomaly-findings.md`,
`retrospec/units/transaction-posting/anomaly-findings.md`. Class ids and titles from
`references/anomaly-checklist.md`; scan modes from `retrospec/ledger/anomaly-candidates.json`;
glyphs `● CONFIRMED / ◐ INFERRED / ○ GAP` per `references/confidence.md`.

## 1. Findings by unit

### authentication-and-session

11 confirmed findings (AN-AUTH-01 … AN-AUTH-11).

- **AN-AUTH-01** — S1 · **high** · plaintext seed credentials — 10 seed users (5 `ADMIN00x`, 5 `USER000x`) written in-stream by `IEBGENER` and REPRO'd into `USRSEC`, all carrying the same literal password `PASSWORD`; one leaked job stream compromises all 10 accounts — [app/jcl/DUSRSECJ.jcl:35-44] ●
- **AN-AUTH-02** — S1 · **high** — credential compared verbatim, no hash — sign-on success is `IF SEC-USR-PWD = WS-USER-PWD`, a case-sensitive equality against a `PIC X(08)` KSDS field; the KSDS is a plaintext credential store — [app/cbl/COSGN00C.cbl:223] ●
- **AN-AUTH-03** — S2 · **medium** — role parked in an unprotected commarea the terminal sees — `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` [app/cbl/COSGN00C.cbl:227], commarea shipped to the terminal [app/cbl/COSGN00C.cbl:98-102] and carried into `COADM01C`/`COMEN01C` by `XCTL` [app/cbl/COSGN00C.cbl:231-239]; no integrity protection; downstream trust unverified — [app/cpy/COCOM01Y.cpy:26-28] ●, impact ◐
- **AN-AUTH-04** — D7 · **medium** — `RECEIVE` `RESP`/`RESP2` returned to `WS-RESP-CD`/`WS-REAS-CD` but never inspected; a failed RECEIVE feeds stale map fields straight into the sign-on decision — [app/cbl/COSGN00C.cbl:113-115] ●
- **AN-AUTH-05** — D7 · **medium** — unknown role value silently lands in the user menu — the branch discriminates only `'A'`; any other byte falls to `ELSE` → `XCTL COMEN01C` (least-privilege direction, no explicit `'U'` branch, no `OTHER` error) — [app/cbl/COSGN00C.cbl:230-240] ●
- **AN-AUTH-06** — D4 · **low** — 8-character credential cap hardcoded in three places — map `LENGTH=8` with `'(8 Char)'` labels, `SEC-USR-PWD PIC X(08)`, `WS-USER-ID/PWD PIC X(08)`; a longer password is silently truncated before comparison — [app/bms/COSGN00.bms:159], [app/bms/COSGN00.bms:178], [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:45-46] ●
- **AN-AUTH-07** — D8 · **medium** — two `CICS RETURN`s execute on one F3 pass — `SEND-PLAIN-TEXT` ends in an unqualified `RETURN` [app/cbl/COSGN00C.cbl:171-172], then MAIN-PARA's tail `RETURN TRANSID(...) COMMAREA(...)` runs regardless [app/cbl/COSGN00C.cbl:98-102]; the sign-on commarea persists past the user's exit — [app/cbl/COSGN00C.cbl:171-172], [app/cbl/COSGN00C.cbl:98-102] ● (statements) / ◐ (F3-path runtime behaviour)
- **AN-AUTH-08** — D8 · **low** — `CDEMO-TO-TRANID`/`CDEMO-TO-PROGRAM` declared in the commarea but never written in this unit; shipped blank to any consumer that routes on them — [app/cpy/COCOM01Y.cpy:23-24] ●, [app/cbl/COSGN00C.cbl:224-228] ●; consumer impact ◐
- **AN-AUTH-09** — D8 · **low** — `LK-COMMAREA` LINKAGE group (`OCCURS 1 TO 32767 ... DEPENDING ON EIBCALEN`) declared, never read; acts only as an `EIBCALEN` size probe and misleads readers into thinking the inbound commarea is parsed — [app/cbl/COSGN00C.cbl:65-67] ●
- **AN-AUTH-10** — D8 · **low** — `CCDA-THANK-YOU` (`PIC X(40)` message constant) declared, never referenced; the F3 path uses the divergent `CCDA-MSG-THANK-YOU` ('CardDemo' vs 'CCDA') instead — [app/cpy/COTTL01Y.cpy:23-24] ●, [app/cbl/COSGN00C.cbl:89] ●
- **AN-AUTH-11** — D8 · **low** — `WS-ERR-FLG` written `'Y'` in three places (invalid-key, `WHEN 13`, `WHEN OTHER` read branches) but its only read precedes all three writes; the writes affect nothing — [app/cbl/COSGN00C.cbl:92], [app/cbl/COSGN00C.cbl:248], [app/cbl/COSGN00C.cbl:253] against the sole read at [app/cbl/COSGN00C.cbl:138] ●

**Dismissed candidates.** 38 total: 27 weak D4 (mostly `PIC 9(0n)` record-layout noise, e.g.
[app/cpy/CSDAT01Y.cpy:20] — date-field layout declarations bounding no loop, amount or
pagination), 6 medium D5 (2-digit-year header display only, e.g. [app/cbl/COSGN00C.cbl:190]),
3 strong D7 (`WHEN OTHER` branches that visibly rescreen with an error message,
e.g. [app/cbl/COSGN00C.cbl:252]), 1 S1 label ([app/bms/COSGN00.bms:174]) and 1 S1
record-layout cross-check (57-char seed rows vs `SEC-USR-FILLER PIC X(23)` — layout
consistent, no secret beyond AN-AUTH-01/02). No deferred weak-strength tail count was
recorded in the unit file.

### interest-calculation

17 confirmed findings (AN-INTCALC-01 … AN-INTCALC-17).

- **AN-INTCALC-01** — D1 · **critical** — the `ELSE` flush branch is unreachable dead code — `END-OF-FILE` starts `'N'` [app/cbl/CBACT04C.cbl:137], the pretest `UNTIL` loop can only enter its body while `'N'`, and the only writer sets it `'Y'` [app/cbl/CBACT04C.cbl:340], after which the loop exits; the `IF END-OF-FILE = 'N'` at [app/cbl/CBACT04C.cbl:189] therefore always takes the `THEN` and the `ELSE` at [app/cbl/CBACT04C.cbl:219-221] never runs — [app/cbl/CBACT04C.cbl:137,188-221,340] ●
- **AN-INTCALC-02** — D6 · **critical** — the final account's accumulated `WS-TOTAL-INT` is never flushed — `1050-UPDATE-ACCOUNT` (the `REWRITE` + balance update) is called only from the dead `ELSE` of AN-INTCALC-01, so the last account in the sequential TCATBALF input misses its interest posting in every batch run, while its transaction lines *are* written to `SYSTRAN` (master/transaction divergence) — [app/cbl/CBACT04C.cbl:188-222], [app/cbl/CBACT04C.cbl:350-370] ●
- **AN-INTCALC-03** — D8 · **low** — `WS-RECORD-COUNT PIC 9(09)` declared and incremented (lines 172/192) but never read, tested, displayed or used — [app/cbl/CBACT04C.cbl:172,192] ●
- **AN-INTCALC-04** — D8 · **low** — `PARM-LENGTH PIC S9(04) COMP` in the LINKAGE SECTION declared, never referenced; the program neither validates it nor the length of `PARM-DATE` — [app/cbl/CBACT04C.cbl:177] ●
- **AN-INTCALC-05** — D8 · **high** — `IF DISCGRP-STATUS = '00' OR '23'` is not a valid standard-COBOL condition (bare quoted literal as a disjunct); either the line rejects under a strict compiler or the `'23'`-toleration is silently dropped, and it disagrees with the `DEFAULT` test `IF DISCGRP-STATUS = '23'` that follows — [app/cbl/CBACT04C.cbl:422,436,438] (text) ●, reference-compiler behaviour ○
- **AN-INTCALC-06** — D4 · **high** — `WS-TRANID-SUFFIX PIC 9(06)` incremented on every `1300-B-WRITE-TX` with no overflow guard and no per-account reset; after 1,000,000 transactions in one run the suffix wraps `999999 → 000000`, colliding `TRAN-ID`s — [app/cbl/CBACT04C.cbl:173,474,476-480,91] ●
- **AN-INTCALC-07** — D8 · **medium** — level-05 identifier `FD-ACCT-DATA` declared twice in the `FILE SECTION` with different sizes — `PIC X(289)` in `FD-ACCTFILE-REC` vs `PIC X(334)` in `FD-TRANFILE-REC`; duplicate-identifier violation, compilers that allow it overlay the fields — [app/cbl/CBACT04C.cbl:87,92] ●
- **AN-INTCALC-08** — D7 · **high** — DISCGRP seed `discgrp.txt` carries a non-digit `{` at column 22 of every row, inside `DIS-INT-RATE PIC S9(04)V99` (cols 17-22), loaded verbatim by the JCL `REPRO`; the zero-gate and the `COMPUTE ... (TRAN-CAT-BAL * DIS-INT-RATE) / 1200` then act on an undefined numeric — [app/data/ASCII/discgrp.txt:1-51], [app/cpy/CVTRA02Y.cpy:9], [app/cbl/CBACT04C.cbl:214,464-465], [app/jcl/DISCGRP.jcl:54-61] (all read) ●, runtime interpretation of the non-digit byte ○
- **AN-INTCALC-09** — D7 · **low** — `COMPUTE WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200` lacks `ROUNDED`; on 2-decimal operands fractions above 2 places are truncated, not rounded (e.g. `1000.00 × 15.50 / 1200 = 12.9166…` stored `12.91`) — [app/cbl/CBACT04C.cbl:464-467], [app/cpy/CVTRA01Y.cpy:9], [app/cpy/CVTRA02Y.cpy:9] ● (absence of `ROUNDED`), exact truncation semantics ◐ (compiler-defined)
- **AN-INTCALC-10** — D3 · **high** — `1400-COMPUTE-FEES` is an unimplemented stub ("To be implemented", body `EXIT`) while the JCL banner promises "compute interest and fees" and the program calls it on every non-zero-rate line — [app/cbl/CBACT04C.cbl:518-520], [app/jcl/INTCALC.jcl:20], [app/cbl/CBACT04C.cbl:216] ●
- **AN-INTCALC-11** — D8 · **low** — DISCGRP open-failure message reads `'ERROR OPENING DALY REJECTS FILE'` — string evidently copied from another program; the file being opened is `DISCGRP-FILE` — [app/cbl/CBACT04C.cbl:281] ●
- **AN-INTCALC-12** — D7 · **high** — asymmetric READ-error handling in the same program: `1200-GET-INTEREST-RATE` has `INVALID KEY` (soft DISPLAY) + status test, but `1200-A-GET-DEFAULT-INT-RATE` has a bare `READ`, no `INVALID KEY`, and its status test accepts only `'00'`; a `(type,cat)` combo missing from both groups abends the whole batch via `9999-ABEND-PROGRAM` — [app/cbl/CBACT04C.cbl:416-420,436-438,444-459,628-632] ●
- **AN-INTCALC-13** — D7 · **high** — an account missing in `ACCOUNT-FILE` or `XREF-FILE` (status `'23'`) aborts the entire batch (no resume, no per-account skip), while a missing DISCGRP record is tolerated via the `DEFAULT` fallback — inconsistent key-lookup error policy across the three paths — [app/cbl/CBACT04C.cbl:372-391,393-413,415-439,628-632] ●
- **AN-INTCALC-14** — D7 · **medium** — the `DEFAULT` fallback silently changes the effective rate for `(type,cat)` combos where the group and `DEFAULT` rates differ; seed data: group `A000000000` type `07` cat `0001` = 15.0 vs `DEFAULT` = 0.0, so a missing group row makes the line's rate silently 0 — [app/cbl/CBACT04C.cbl:436-438,444-459], [app/data/ASCII/discgrp.txt:17,34] ●
- **AN-INTCALC-15** — D8 · **low** — timestamp layout comment claims `EEEE-MM-DD-UU.MM.SS.HH0000` but the moves build `YYYY-MM-DD-HH.MIN.SS.MM0000` (hour 4th, not 2nd; dot separators; `MOVE '0000' TO DB2-REST` last); the written bytes are deterministic, the inline documentation is wrong — [app/cbl/CBACT04C.cbl:140,150-165,613-624] ●
- **AN-INTCALC-16** — D8 · **medium** — `1050-UPDATE-ACCOUNT` REWRITEs the account and zeroes `ACCT-CURR-CYC-CREDIT`/`ACCT-CURR-CYC-DEBIT` even for zero-interest accounts (wasteful REWRITE + cross-cutting side-effect on cycle counters defined in `CVACT01Y`, outside this packet) — [app/cbl/CBACT04C.cbl:350-356,214-217] ●; counter semantics ○
- **AN-INTCALC-17** — D8 · **low** — `DISPLAY TRAN-CAT-BAL-RECORD` unconditionally prints every TCATBALF input record (including sensitive balance data) to SYSOUT in the production path — [app/cbl/CBACT04C.cbl:193] ●

**Dismissed candidates.** 21 total: 12 D4 (remaining `PIC 9(N)` field-size declarations in
`CVTRA01Y`/`CVTRA02Y`/`CBACT04C` — layout, not runtime limits), 3 D5 (`COB-YYYY PIC X(04)` /
`DB2-YYYY PIC X(004)` are 4-digit year fields with no pivot, e.g. [app/cbl/CBACT04C.cbl:142]),
5 D9 (normal path closes `9000`–`9400` in sequence with status checks [app/cbl/CBACT04C.cbl:224-228,522-611];
the only other exit abends [app/cbl/CBACT04C.cbl:628-632]), and 1 excavation marker (#3: "empty
TCATBAL would REWRITE an unread record" — infeasible, the flush sits in the dead `ELSE` of
AN-INTCALC-01; the real defect is AN-INTCALC-02). No deferred weak-strength tail count was
recorded; every disposition is explicit.

### transaction-posting

5 confirmed findings (AN-post-01 … AN-post-05), plus 1 excursion marker dismissed (below).

- **AN-post-01** — D8 · **high** — `CBTRN01C` header claims "Post the records from daily transaction file." but all six files are opened `OPEN INPUT` and the program contains no `WRITE`/`REWRITE`/`UPDATE`; the entire per-record work is display-only lookup — the "posting" program performs no posting — [app/cbl/CBTRN01C.cbl:5], [app/cbl/CBTRN01C.cbl:254,273,291,309,327,345], [app/cbl/CBTRN01C.cbl:164-197] ●
- **AN-post-02** — D1 · **high** — `CBTRN01C` is never invoked by any JCL in the corpus (only `CBTRN02C`/SORT/IDCAMS/SDSF appear as `EXEC PGM=`); the program is corpus-dead — [app/jcl/POSTTRAN.jcl:23], [app/jcl/COMBTRAN.jcl:22,41], [app/jcl/DALYREJS.jcl:21] (self-references only in [app/cbl/CBTRN01C.cbl:2,23,156,195]); an external scheduler outside the corpus could still run it ◐
- **AN-post-03** — D1 · **medium** — `CBTRN01C` opens and closes `CUSTOMER-FILE`, `CARD-FILE`, `TRANSACT-FILE` but the only reads in the program are `DALYTRAN-FILE`, `XREF-FILE`, `ACCOUNT-FILE`; three dead open/close paths over VSAM clusters it never touches — [app/cbl/CBTRN01C.cbl:273,309,345,381,417,453] vs [app/cbl/CBTRN01C.cbl:203,229,243] ●
- **AN-post-04** — D8 · **high** — `REWRITE ... INVALID KEY` (account not found) sets `WS-VALIDATION-FAIL-REASON = 109` and simply exits; `2000-POST-TRANSACTION` runs on without re-checking, so the TCATBAL write is already committed, the master record is written, and the record is counted as posted (RETURN-CODE 0) — balance files diverge, no reject is produced — [app/cbl/CBTRN02C.cbl:554-559], [app/cbl/CBTRN02C.cbl:441-442], [app/cbl/CBTRN02C.cbl:211] ●
- **AN-post-05** — D8 · **low** — close-failure branches blame the wrong file: `9000-DALYTRAN-CLOSE` displays `'ERROR CLOSING CUSTOMER FILE'` and moves `CUSTFILE-STATUS` on a DALYTRAN failure; `9300-DALYREJS-CLOSE` moves `XREFFILE-STATUS` on a DALYREJS failure — misdiagnostics in the abend output — [app/cbl/CBTRN01C.cbl:372-373], [app/cbl/CBTRN02C.cbl:648-649] ●

**Dismissed candidates.** 32 total: 17 D4 (all `PIC` clause widths — key/record layout, not
runtime limits, e.g. [app/cbl/CBTRN02C.cbl:88] `FD-ACCT-ID PIC 9(11)`), 3 D5 (4-digit-year fields,
`COB-YYYY`/`DB2-YYYY` and their copy, no century logic — e.g. [app/cbl/CBTRN02C.cbl:694]),
12 D9 (every `OPEN` has a success-path `CLOSE` and every failure path abends via `CEE3ABD`,
e.g. [app/cbl/CBTRN01C.cbl:254] closed [app/cbl/CBTRN01C.cbl:363], failure aborts
[app/cbl/CBTRN01C.cbl:262-266]); a third, non-candidate dismissal is the excavation marker
"COMBTRAN double `SORTIN`" ([app/jcl/COMBTRAN.jcl:23,25]) — a nameless-DD continuation (the
canonical z/OS two-member concatenation idiom), not an override. No deferred weak-strength
tail count was recorded in the unit file.

## 2. Severity roll-up

| Severity | Count | Finding ids |
|---|---|---|
| critical | 2 | AN-INTCALC-01, AN-INTCALC-02 |
| high | 11 | AN-AUTH-01, AN-AUTH-02, AN-INTCALC-05, AN-INTCALC-06, AN-INTCALC-08, AN-INTCALC-10, AN-INTCALC-12, AN-INTCALC-13, AN-post-01, AN-post-02, AN-post-04 |
| medium | 8 | AN-AUTH-03, AN-AUTH-04, AN-AUTH-05, AN-AUTH-07, AN-INTCALC-07, AN-INTCALC-14, AN-INTCALC-16, AN-post-03 |
| low | 12 | AN-AUTH-06, AN-AUTH-08, AN-AUTH-09, AN-AUTH-10, AN-AUTH-11, AN-INTCALC-03, AN-INTCALC-04, AN-INTCALC-09, AN-INTCALC-11, AN-INTCALC-15, AN-INTCALC-17, AN-post-05 |
| **total** | **33** | (11 auth + 17 interest + 5 posting) |

Candidates judged vs. manually found: **91 scanned-class JSON candidates were judged and
disposed of with an explicit one-line reason** across the three units (authentication-and-session
38 = D4 27 + D5 6 + D7 3 + S1 2; interest-calculation 21 = D4 13 + D5 3 + D9 5; transaction-posting
32 = D4 17 + D5 3 + D9 12; plus 1 excursion marker dismissed in transaction-posting). In
addition, **21 manual-class findings were produced by direct reading of source** (D1: 3 —
AN-INTCALC-01, AN-post-02, AN-post-03; D6: 1 — AN-INTCALC-02; D8: 16 — AN-AUTH-07/08/09/10/11,
AN-INTCALC-03/04/05/07/11/15/16/17, AN-post-01/04/05; S2: 1 — AN-AUTH-03); 12 scanned-class
findings also stand (S1: AN-AUTH-01/02, D4: AN-AUTH-06/AN-INTCALC-06, D3: AN-INTCALC-10,
D7: AN-AUTH-04/05, AN-INTCALC-08/09/12/13/14), each anchored to the unit's own sources.

## 3. Per-class coverage table

| Class | Coverage mode | Verdict |
|---|---|---|
| D1 — Unreachable / dead paths | manual | AN-INTCALC-01 (dead `ELSE` flush), AN-post-02 (dead program), AN-post-03 (dead open/close); authentication-and-session manual read: none found [app/cbl/COSGN00C.cbl] |
| D2 — Non-atomic counters & IDs | grep+graph | out of scope, unjudged (11 units; both ledger candidates sit in unit `statements`); transaction-posting: none found (read [app/cbl/CBTRN02C.cbl:474,527-528], [app/cbl/CBTRN02C.cbl:395,547-559] — each REWRITE is FROM the same local record the single-task batch program just READ into memory [app/jcl/POSTTRAN.jcl:23], a read-modify-write on its own copy, not a lock-free update of another task's record); interest-calculation: none found (read [app/cbl/CBACT04C.cbl:352-373] — single-task batch read-modify-write of its own READ record: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` then `REWRITE` FROM ACCOUNT-RECORD, the record READ into itself at :373 in the same program [app/jcl/INTCALC.jcl:22, PGM=CBACT04C]) ◐ |
| D3 — Stub bodies | grep | AN-INTCALC-10 (unimplemented `1400-COMPUTE-FEES`); no ledger candidates for any unit |
| D4 — Hardcoded limits | grep | AN-AUTH-06 (8-char credential cap), AN-INTCALC-06 (6-digit tran-ID suffix wrap); dismissed (auth 27 + intcal 12 + post 17 candidates, see unit sections) |
| D5 — Date & century handling | grep | no findings — all 12 candidates examined and dismissed (auth 6, intcal 3, post 3; every date field is a 4-digit-year layout, already century-safe) |
| D6 — Loop-tail / last-record loss | manual | AN-INTCALC-02 (final account never flushed); authentication-and-session and transaction-posting manual reads: none found [app/cbl/COSGN00C.cbl], [app/cbl/CBTRN02C.cbl] |
| D7 — Silent fallbacks | grep | AN-AUTH-04, AN-AUTH-05, AN-INTCALC-08, AN-INTCALC-09, AN-INTCALC-12, AN-INTCALC-13, AN-INTCALC-14; dismissed (auth 3 candidates, see unit section) |
| D8 — Dead or contradictory logic | manual | AN-AUTH-07, AN-AUTH-08, AN-AUTH-09, AN-AUTH-10, AN-AUTH-11, AN-INTCALC-03, AN-INTCALC-04, AN-INTCALC-05, AN-INTCALC-07, AN-INTCALC-11, AN-INTCALC-15, AN-INTCALC-16, AN-INTCALC-17, AN-post-01, AN-post-04, AN-post-05 |
| D9 — Resource leaks / unclosed handles | grep+graph | no findings — all 17 candidates examined and dismissed (intcal 5, post 12; every `OPEN` has a success-path `CLOSE`, and the error paths abend via `CEE3ABD` before leaking) |
| S1 — Plaintext secrets | grep | AN-AUTH-01 (seed `PASSWORD` in JCL), AN-AUTH-02 (verbatim credential comparison); intcal/post reads: none found [app/cbl/CBACT04C.cbl], [app/cbl/CBTRN02C.cbl]; 1 auth candidate dismissed (screen label) |
| S2 — Authorization gaps | manual | AN-AUTH-03 (unprotected commarea role); interest-calculation and transaction-posting manual reads: none found [app/cbl/CBACT04C.cbl], [app/cbl/CBTRN02C.cbl] |
| S3 — Injection & unvalidated input | grep | n/a for the three in-scope units — the only ledger candidate ([app/app-transaction-type-db2/jcl/TRANEXTR.jcl:106]) sits in the out-of-scope `transaction-type-reference` unit, whose sources this run did not excavate |

## 4. Ensemble / critic state

Ensemble: off (`analysis.ensemble=1` in `retrospec-config.yml`).
Completeness critic:
- **Round 1** (1 gap): D2 "out of scope, unjudged" despite the in-scope idiom at [app/cbl/CBTRN02C.cbl:527-559] — closed with a none-found verdict (single-task batch read-modify-write of its own `READ` record), recorded in the unit file and §3 D2 row.
- **Round 2** (1 gap): D2 not inspected on the same idiom in [app/cbl/CBACT04C.cbl:352-373] — extended the §3 D2 verdict to cover both in-scope files (none-found, single-task batch).
- **Round 3** (0 gaps): NO ACTIONABLE GAPS — critic dry. (Hard 3-round ceiling reached; last pass added 0.)
