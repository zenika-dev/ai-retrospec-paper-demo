# transaction-posting — anomaly findings (interpretation)

Judge packet `transaction-posting.j1` (classes D4, D5, D9; manual hunts D1, D6, D8, S2).
Input: `anomaly-candidates.json` (17 D4 + 3 D5 + 12 D9 candidates, all unit = transaction-posting),
excavation markers at analysis.md:12 and :288.
Sources read end to end: [app/cbl/CBTRN01C.cbl:1-494], [app/cbl/CBTRN02C.cbl:1-731],
[app/cpy/CVTRA05Y.cpy:1-21], [app/cpy/CVTRA06Y.cpy:1-21], [app/jcl/COMBTRAN.jcl:1-52],
[app/jcl/POSTTRAN.jcl:1-45], [app/jcl/DALYREJS.jcl:1-32].

## Findings

## AN-post-01 - CBTRN01C header claims posting; program is read-only
- Severity: HIGH
- Class: D8 dead/contradictory logic
- Location: [app/cbl/CBTRN01C.cbl:5], [app/cbl/CBTRN01C.cbl:254], [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:291], [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:327], [app/cbl/CBTRN01C.cbl:345]
- What: program header declares `Function : Post the records from daily transaction file.` but all six
  files are opened `OPEN INPUT` (six opens listed) and the entire PROCEDURE DIVISION contains no WRITE,
  REWRITE or UPDATE — the per-record work is display-only xref/account lookup, then skip
  [app/cbl/CBTRN01C.cbl:164-197].
- Impact: the critical-path duplicate described as the posting program performs no posting; any operator
  or analyst trusting the header believes writes occur when they do not. Excavation marker analysis.md:12: **confirmed**.
- Confidence: ●

## AN-post-02 - CBTRN01C is never invoked by any JCL in the corpus (dead program)
- Severity: HIGH
- Class: D1 unreachable/dead path
- Location: [app/jcl/POSTTRAN.jcl:23], [app/jcl/COMBTRAN.jcl:22], [app/jcl/COMBTRAN.jcl:41], [app/jcl/DALYREJS.jcl:21]
- What: corpus-wide search finds `CBTRN01C` only in its own file (self-references at
  [app/cbl/CBTRN01C.cbl:2], [app/cbl/CBTRN01C.cbl:23], [app/cbl/CBTRN01C.cbl:156], [app/cbl/CBTRN01C.cbl:195]);
  the only `EXEC PGM=` steps in the unit's five JCL files are CBTRN02C, SORT and IDCAMS/SDSF.
- Impact: a second critical-path program that nothing in the system runs; it exists only to mislead
  (see AN-post-01). ○-qualified: an external scheduler outside this corpus could invoke it, which is why
  this is ◐ not ●.
- Confidence: ◐

## AN-post-03 - CBTRN01C opens and closes three files it never reads
- Severity: MEDIUM
- Class: D1 unreachable/dead path
- Location: [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:345], [app/cbl/CBTRN01C.cbl:381], [app/cbl/CBTRN01C.cbl:417], [app/cbl/CBTRN01C.cbl:453]
- What: CUSTOMER-FILE, CARD-FILE and TRANSACT-FILE are opened INPUT (three first anchors) and closed
  (three last anchors); a full-file read shows the only READ statements are `READ DALYTRAN-FILE`
  [app/cbl/CBTRN01C.cbl:203], `READ XREF-FILE` [app/cbl/CBTRN01C.cbl:229] and `READ ACCOUNT-FILE`
  [app/cbl/CBTRN01C.cbl:243] — the three opened files are dead open/close paths.
- Impact: opens three VSAM clusters it never touches (wasted resources, misleading status handling);
  consistent with a stub/verification prototype.
- Confidence: ●

## AN-post-04 - reason 109 set on REWRITE failure but never read; posting continues
- Severity: HIGH
- Class: D8 dead/contradictory logic (flag set but never read)
- Location: [app/cbl/CBTRN02C.cbl:554-559], [app/cbl/CBTRN02C.cbl:441-442], [app/cbl/CBTRN02C.cbl:211]
- What: in `2800-UPDATE-ACCOUNT-REC`, the `REWRITE ... INVALID KEY` branch sets
  `WS-VALIDATION-FAIL-REASON = 109` / `'ACCOUNT RECORD NOT FOUND'` and then simply exits
  [app/cbl/CBTRN02C.cbl:554-559]. `2000-POST-TRANSACTION` performs `2700-UPDATE-TCATBAL`,
  `2800-UPDATE-ACCOUNT-REC`, `2900-WRITE-TRANSACTION-FILE` in sequence with no re-check of the reason
  [app/cbl/CBTRN02C.cbl:441-442]; the only reason check is in the main loop BEFORE the post
  [app/cbl/CBTRN02C.cbl:211]. So if the account REWRITE misses, the TCATBAL write is already committed,
  the transaction master record is still written, and the record is counted as posted, not rejected.
- Impact: balance files diverge (category balance updated, account not), master gets a record for a
  partially-posted transaction; no reject record is produced; RETURN-CODE stays 0.
- Confidence: ●

## AN-post-05 - close-error branches report the wrong file's status/label
- Severity: LOW
- Class: D8 dead/contradictory logic
- Location: [app/cbl/CBTRN01C.cbl:372-373], [app/cbl/CBTRN02C.cbl:648-649]
- What: `9000-DALYTRAN-CLOSE` displays `'ERROR CLOSING CUSTOMER FILE'` and moves `CUSTFILE-STATUS`
  [app/cbl/CBTRN01C.cbl:372-373] — the failure it then abends on is the DALYTRAN close. Similarly
  `9300-DALYREJS-CLOSE` moves `XREFFILE-STATUS` into `IO-STATUS` on a DALYREJS close failure
  [app/cbl/CBTRN02C.cbl:648-649].
- Impact: misdiagnostics in the abend output; the wrong file status is displayed and the wrong file is
  blamed.
- Confidence: ●

## Dismissed excavation marker

## AN-post-06 - COMBTRAN double SORTIN (excavation marker analysis.md:288) — DISMISSED
- Severity: n/a (rejected)
- Class: (structural; candidate class unassigned)
- Location: [app/jcl/COMBTRAN.jcl:23], [app/jcl/COMBTRAN.jcl:25]
- What: the second `//         DD DISP=SHR, DSN=AWS.M2.CARDDEMO.SYSTRAN(0)` line is a nameless-DD
  continuation: column-aligned exactly with the `DD` type field of line 23 (`//SORTIN   DD` — `DD` in the
  same columns on both lines), which is the documented z/OS idiom for concatenating two inputs under one
  DDNAME. `SORTIN` is therefore a two-member concatenation (BKUP + SYSTRAN), not an override.
- Dismissal reason: standard DD concatenation, well-formed; the marker's "second DD may override the
  first" does not hold — a nameless DD continuation never overrides the preceding DD under the same name.
- Confidence: ◐ (parse is processor-defined but this is the canonical concat form)

## Dismissed candidates (D4 — 17/17 dismissed)

All 17 D4 candidates for this unit are PIC-clause width declarations (record/field layouts matched by a
weak regex), not limits bounding loops, arrays, amounts or pagination; per the class definition they are
not hardcoded limits. Each dismissed on that one-line ground:

| # | Anchor | Dismissal |
|---|---|---|
| 1 | [app/cbl/CBTRN01C.cbl:73] | `FD-CUST-ID PIC 9(09)` — key-field width, record layout, no bound on any loop/amount/pagination |
| 2 | [app/cbl/CBTRN01C.cbl:88] | `FD-ACCT-ID PIC 9(11)` — key-field width, record layout |
| 3 | [app/cbl/CBTRN01C.cbl:133] | `TWO-BYTES-BINARY PIC 9(4) BINARY` — 2-byte IO-status decode redefinition, layout |
| 4 | [app/cbl/CBTRN01C.cbl:150] | `WS-XREF-READ-STATUS PIC 9(04)` — status-code width (values 0/4 only), layout |
| 5 | [app/cbl/CBTRN01C.cbl:151] | `WS-ACCT-READ-STATUS PIC 9(04)` — status-code width, layout |
| 6 | [app/cbl/CBTRN02C.cbl:88] | `FD-ACCT-ID PIC 9(11)` — key-field width, layout |
| 7 | [app/cbl/CBTRN02C.cbl:94] | `FD-TRANCAT-ACCT-ID PIC 9(11)` — composite-key width, layout |
| 8 | [app/cbl/CBTRN02C.cbl:96] | `FD-TRANCAT-CD PIC 9(04)` — composite-key width, layout |
| 9 | [app/cbl/CBTRN02C.cbl:134] | `TWO-BYTES-BINARY PIC 9(4) BINARY` — IO-status decode redefinition, layout |
| 10 | [app/cbl/CBTRN02C.cbl:173] | `DB2-MIL PIC 9(002)` — 2-digit millisecond timestamp field, layout |
| 11 | [app/cbl/CBTRN02C.cbl:181] | `WS-VALIDATION-FAIL-REASON PIC 9(04)` — reason-code width (values 0/100-103/109), layout |
| 12 | [app/cbl/CBTRN02C.cbl:185] | `WS-TRANSACTION-COUNT PIC 9(09)` — 9-digit per-run counter width; no practical bound, not a pagination/loop limit |
| 13 | [app/cbl/CBTRN02C.cbl:186] | `WS-REJECT-COUNT PIC 9(09)` — 9-digit per-run counter width, not a limit |
| 14 | [app/cpy/CVTRA05Y.cpy:7] | `TRAN-CAT-CD PIC 9(04)` — record-field width, layout |
| 15 | [app/cpy/CVTRA05Y.cpy:11] | `TRAN-MERCHANT-ID PIC 9(09)` — record-field width, layout |
| 16 | [app/cpy/CVTRA06Y.cpy:7] | `DALYTRAN-CAT-CD PIC 9(04)` — record-field width, layout |
| 17 | [app/cpy/CVTRA06Y.cpy:11] | `DALYTRAN-MERCHANT-ID PIC 9(09)` — record-field width, layout |

## Dismissed candidates (D5 — 3/3 dismissed)

D5 requires two-digit years, century pivots, leap-year shortcuts or date arithmetic on strings. All three
candidates concern 4-digit year fields with no year arithmetic; dismissed:

| # | Anchor | Dismissal |
|---|---|---|
| 18 | [app/cbl/CBTRN02C.cbl:151] | `COB-YYYY PIC X(04)` receives `FUNCTION CURRENT-DATE` — 4-digit year, no truncation or pivot |
| 19 | [app/cbl/CBTRN02C.cbl:161] | `DB2-YYYY PIC X(004)` — 4-digit year image field, no century logic |
| 20 | [app/cbl/CBTRN02C.cbl:694] | `MOVE COB-YYYY TO DB2-YYYY` — 4-digit to 4-digit, no arithmetic, no pivot window |

## Dismissed candidates (D9 — 12/12 dismissed)

D9 requires an exit path that leaves a file open. In both programs every success path reaches the CLOSE
paragraphs that follow the main loop, and every open/read/write failure path terminates abnormally via
`CALL 'CEE3ABD'` ([app/cbl/CBTRN01C.cbl:469-473], [app/cbl/CBTRN02C.cbl:707-711]) — abend reclaims the
open resources; no path continues past a failure with files left open. Dismissed one by one:

| # | Anchor (OPEN) | Dismissal (CLOSE / failure containment) |
|---|---|---|
| 21 | [app/cbl/CBTRN01C.cbl:254] | closed [app/cbl/CBTRN01C.cbl:363]; open-failure aborts via CEE3ABD [app/cbl/CBTRN01C.cbl:262-266] |
| 22 | [app/cbl/CBTRN01C.cbl:273] | closed [app/cbl/CBTRN01C.cbl:381]; failure aborts [app/cbl/CBTRN01C.cbl:279-285] |
| 23 | [app/cbl/CBTRN01C.cbl:291] | closed [app/cbl/CBTRN01C.cbl:399]; failure aborts [app/cbl/CBTRN01C.cbl:297-303] |
| 24 | [app/cbl/CBTRN01C.cbl:309] | closed [app/cbl/CBTRN01C.cbl:417]; failure aborts [app/cbl/CBTRN01C.cbl:315-321] |
| 25 | [app/cbl/CBTRN01C.cbl:327] | closed [app/cbl/CBTRN01C.cbl:435]; failure aborts [app/cbl/CBTRN01C.cbl:333-339] |
| 26 | [app/cbl/CBTRN01C.cbl:345] | closed [app/cbl/CBTRN01C.cbl:453]; failure aborts [app/cbl/CBTRN01C.cbl:351-357] |
| 27 | [app/cbl/CBTRN02C.cbl:238] | closed [app/cbl/CBTRN02C.cbl:584]; failure aborts [app/cbl/CBTRN02C.cbl:244-250] |
| 28 | [app/cbl/CBTRN02C.cbl:256] | closed [app/cbl/CBTRN02C.cbl:602]; failure aborts [app/cbl/CBTRN02C.cbl:262-268] |
| 29 | [app/cbl/CBTRN02C.cbl:275] | closed [app/cbl/CBTRN02C.cbl:621]; failure aborts [app/cbl/CBTRN02C.cbl:281-287] |
| 30 | [app/cbl/CBTRN02C.cbl:293] | closed [app/cbl/CBTRN02C.cbl:639]; failure aborts [app/cbl/CBTRN02C.cbl:299-305] |
| 31 | [app/cbl/CBTRN02C.cbl:311] | closed [app/cbl/CBTRN02C.cbl:657]; failure aborts [app/cbl/CBTRN02C.cbl:317-323] |
| 32 | [app/cbl/CBTRN02C.cbl:329] | closed [app/cbl/CBTRN02C.cbl:676]; failure aborts [app/cbl/CBTRN02C.cbl:335-341] |

## Per-class coverage (one row each, every row a verdict)

| Class | Verdict |
|---|---|
| D1 | 2 findings: AN-post-02, AN-post-03 (read CBTRN01C.cbl end to end; corpus grep of `CBTRN01C`; read all 5 unit JCL: only CBTRN02C/SORT/IDCAMS/SDSF executed) |
| D2 | none found (read [app/cbl/CBTRN02C.cbl:474], [app/cbl/CBTRN02C.cbl:527-528], [app/cbl/CBTRN02C.cbl:395], [app/cbl/CBTRN02C.cbl:547-559]: the read-add-REWRITE idiom that exists in this unit was judged on the spot — both sites rewrite FROM the very record the same task just READ into a local record (TRAN-CAT-BAL-RECORD read at :474, added at :527, rewritten from itself at :528; ACCOUNT-RECORD read at :395, added at :547-552, rewritten from itself at :554), i.e. a read-modify-write on the program's own in-memory copy, not a lock-free update of a record held by another task, consistent with single-task sequential batch operation [app/jcl/POSTTRAN.jcl:23]; scan json: 0 unit-assigned candidates, the 2 global D2 candidates sit in other units) ◐ |
| D3 | no candidates in this unit (scan json: 0 global D3 candidates anywhere); CBTRN01C's empty promise is judged as D8 contradiction (AN-post-01), not a stub body — its body exists, it just contradicts the header |
| D4 | 17 candidates, 17 dismissed (table above) — PIC layout widths, not limits |
| D5 | 3 candidates, 3 dismissed (table above) — 4-digit years throughout, no century/2-digit handling |
| D6 | none found (read [app/cbl/CBTRN02C.cbl:202-219] main loop, [app/cbl/CBTRN02C.cbl:345-369] per-record read, [app/cbl/CBTRN02C.cbl:221-226] closes, and [app/cbl/CBTRN01C.cbl:164-197], [app/cbl/CBTRN01C.cbl:188-193]: sequential read processed record-by-record to completion (post or reject) before the next READ; no control-break aggregation, no group buffer, nothing to flush at EOF; counters are display-only) |
| D7 | no candidates in this unit (scan json: 0 unit-assigned; the 177 global D7 candidates sit in other units). Error handling here is deliberately loud (CEE3ABD on every failure), consistent with no silent fallback in this packet's scope |
| D8 | 3 findings: AN-post-01, AN-post-04, AN-post-05 (read CBTRN01C.cbl + CBTRN02C.cbl end to end) |
| D9 | 12 candidates, 12 dismissed (table above) — every open has a success-path CLOSE and the failure path abends (CEE3ABD reclaims) |
| S1 | no candidates in this unit (scan json: 0 unit-assigned; the 8 global S1 candidates sit in other units) — and nothing in the seven files read here contains credentials or keys |
| S2 | none found (read [app/cbl/CBTRN02C.cbl:1-731], [app/cbl/CBTRN01C.cbl:1-494], [app/jcl/POSTTRAN.jcl:1-45], [app/jcl/COMBTRAN.jcl:1-52], [app/jcl/DALYREJS.jcl:1-32]: zero user/role/authorization logic in the batch path; the trust boundary is job scheduling — `CLASS=A, NOTIFY=&SYSUID` [app/jcl/POSTTRAN.jcl:1-2] — with enforcement (RACF/CA) outside this corpus, so no in-program authorization gap is visible and none is claimed ○) |
| S3 | no candidates in this unit (scan json: 0 unit-assigned; the 1 global S3 candidate sits in another unit) |
