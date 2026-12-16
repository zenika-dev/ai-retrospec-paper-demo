# Anomaly findings — authentication-and-session

Judgment packet `authentication-and-session.j1` (classes D4, D5, D7, S1) plus
the manual classes D1, D6, D8, S2. Inputs: this unit's
`anomaly-candidates.json` entries (D4: 27, D5: 6, D7: 3, S1: 2 — 38 total),
the `▲ anomaly-candidate` markers in `analysis.md` (lines 77, 113, 173, 179,
186, 230, 261, 278, 312) and manual-class hunts by direct reading of
`app/cbl/COSGN00C.cbl` (all 260 lines), `app/bms/COSGN00.bms` (all 210 lines),
`app/cpy/COCOM01Y.cpy` (all 47 lines), `app/cpy/CSDAT01Y.cpy` (all 58 lines),
`app/cpy/CSUSR01Y.cpy:17-23`, `app/cpy/COTTL01Y.cpy:17-26`,
`app/jcl/DUSRSECJ.jcl:32-88`.

## Findings

### AN-AUTH-01 — Seed credentials in plaintext, all identical
- Severity: HIGH
- Class: S1 plaintext secrets
- Location: [app/jcl/DUSRSECJ.jcl:35-44]
- What: 10 seed users (5 `ADMIN00x` type `A`, 5 `USER000x` type `U`) are
  written in-stream by `IEBGENER` and REPRO'd into the `USRSEC` KSDS;
  every one carries the same literal password `PASSWORD` in plaintext, in a
  checked-in job stream. [app/jcl/DUSRSECJ.jcl:35-44]
- Impact: one leaked job stream compromises all 10 accounts; the
  single shared password means a compromise of any account is a compromise
  of all.
- Remediation hint: seed distinct hashed credentials; keep secrets out of
  the stream.
- Origin: `▲ anomaly-candidate (S1)` marker at analysis.md:261-264.
- Status: **confirmed** [app/jcl/DUSRSECJ.jcl:35-44] ●
- Confidence: ●

### AN-AUTH-02 — Credential compared verbatim, no hash or transform
- Severity: HIGH
- Class: S1 plaintext secrets
- Location: [app/cbl/COSGN00C.cbl:223]
- What: sign-on success is `IF SEC-USR-PWD = WS-USER-PWD` — a
  case-sensitive 8-byte equality between the stored credential
  (`SEC-USR-PWD PIC X(08)` [app/cpy/CSUSR01Y.cpy:21]) and the uppercased
  input [app/cbl/COSGN00C.cbl:135-136]. No hashing, no transform, nothing
  between the KSDS value and the comparison. [app/cbl/COSGN00C.cbl:223]
- Impact: the KSDS is a plaintext credential store; anyone with read access
  to `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` holds working passwords.
- Remediation hint: store a digest, compare digests.
- Origin: JSON S1 candidate `app/cbl/COSGN00C.cbl:223` (strong); matches the
  analysis.md:319-320 candidate list.
- Status: **confirmed** [app/cbl/COSGN00C.cbl:223] ●
- Confidence: ●

### AN-AUTH-03 — Role parked in an unprotected commarea the terminal sees
- Severity: MEDIUM
- Class: S2 authorization gaps
- Location: [app/cbl/COSGN00C.cbl:227]
- What: `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` copies the role verbatim
  into `CARDDEMO-COMMAREA` [app/cpy/COCOM01Y.cpy:26-28]; that commarea is
  then handed to the terminal by `CICS RETURN ... COMMAREA
  (CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:98-102] and carried into
  `COADM01C`/`COMEN01C` by `XCTL` [app/cbl/COSGN00C.cbl:231-239]. The unit
  applies no integrity protection (no signature, no re-read of the KSDS in
  later passes), so a client that re-enters the `CC00` cycle can in
  principle alter `CDEMO-USER-TYPE` in the parked commarea before the next
  round-trip. ◐ Consumer behaviour in `COADM01C`/`COMEN01C` is out of scope
  for this unit and could not be confirmed.
- Impact: if a downstream consumer trusts `CDEMO-USER-TYPE` directly, a
  tampered commarea changes the effective role without re-authentication.
- Remediation hint: re-derive the role from the security store per request,
  or protect the commarea field.
- Origin: `▲ anomaly-candidate (S2, cross-unit)` marker at analysis.md:312-316
  (manual S2 hunt folded in).
- Status: **confirmed (cross-unit exposure; downstream trust unverified)**
  [app/cbl/COSGN00C.cbl:227]
- Confidence: ◐

### AN-AUTH-04 — RECEIVE RESP/RESP2 receivers never inspected
- Severity: MEDIUM
- Class: D7 silent fallbacks
- Location: [app/cbl/COSGN00C.cbl:110-115]
- What: `CICS RECEIVE MAP('COSGN0A') ... RESP(WS-RESP-CD)
  RESP2(WS-REAS-CD)` writes its return codes into `WS-RESP-CD`/
  `WS-REAS-CD` [app/cbl/COSGN00C.cbl:113-114], and nothing between the
  RECEIVE and the guard `EVALUATE TRUE` [app/cbl/COSGN00C.cbl:117-130]
  tests them. A failed RECEIVE would leave whatever was previously in
  `COSGN0AI`/`COSGN0AO` and execution would continue straight into the
  `UPPER-CASE` moves [app/cbl/COSGN00C.cbl:132-136] and the credential
  read, acting on stale or garbage map data.
- Impact: a map/RECEIVE failure is silently misread as "fields present"
  (or their stale contents), feeding the sign-on decision.
- Remediation hint: branch on `WS-RESP-CD` immediately after the RECEIVE.
- Origin: `▲ anomaly-candidate (D7)` marker at analysis.md:113-116.
- Status: **confirmed** [app/cbl/COSGN00C.cbl:113-115] ●
- Confidence: ●

### AN-AUTH-05 — Unknown role value silently lands in the user menu
- Severity: MEDIUM
- Class: D7 silent fallbacks
- Location: [app/cbl/COSGN00C.cbl:230-240]
- What: after a successful password match, the role branch discriminates
  only 88 `CDEMO-USRTYP-ADMIN` (value `'A'`); any other byte in
  `SEC-USR-TYPE` — including a blank from a shorter seed row or any
  unexpected value — falls into the `ELSE` and `XCTL`s `COMEN01C`. There is
  no explicit branch for `'U'` and no error for an unknown type.
  [app/cbl/COSGN00C.cbl:230-240]
- Impact: corrupt or mistyped role data is silently accepted as
  "standard user". The failure direction is least-privilege
  (unknown → non-admin), which limits the damage.
- Remediation hint: `WHEN CDEMO-USRTYP-USER ...` with an explicit
  `OTHER` error branch.
- Origin: `▲ anomaly-candidate (D7)` marker at analysis.md:173-177.
- Status: **confirmed** [app/cbl/COSGN00C.cbl:230-240] ●
- Confidence: ●

### AN-AUTH-06 — 8-character credential cap, hardcoded in three places
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/bms/COSGN00.bms:156-160], [app/bms/COSGN00.bms:175-180]
- What: the map fields `USERID` and `PASSWD` are `LENGTH=8`
  [app/bms/COSGN00.bms:159], [app/bms/COSGN00.bms:178] with on-screen
  `'(8 Char)'` labels [app/bms/COSGN00.bms:169], [app/bms/COSGN00.bms:189];
  the KSDS credential field is `SEC-USR-PWD PIC X(08)`
  [app/cpy/CSUSR01Y.cpy:21]; the input work fields are `WS-USER-ID PIC
  X(08)` / `WS-USER-PWD PIC X(08)` [app/cbl/COSGN00C.cbl:45-46] and the
  read key is `KEYLENGTH(LENGTH OF WS-USER-ID)`
  [app/cbl/COSGN00C.cbl:216]. A longer entered password is truncated by the
  map before comparison; a longer ID simply cannot exist. The three 8-char
  limits are duplicated, not derived from one source.
- Impact: passwords longer than 8 characters are silently cut at input — a
  user who believes they typed a 12-char password authenticates, or
  fails, on its first 8.
- Remediation hint: single declared limit, or a real password policy.
- Origin: `D4/D7 (8-char fixed credential cap)` in the analysis.md:322-323
  candidate list; marker at analysis.md:244-247.
- Status: **confirmed** [app/bms/COSGN00.bms:178], [app/cpy/CSUSR01Y.cpy:21] ●
- Confidence: ●

### AN-AUTH-07 — Two `CICS RETURN`s execute on one F3 pass
- Severity: MEDIUM
- Class: D8 dead or contradictory logic
- Location: [app/cbl/COSGN00C.cbl:171-172], [app/cbl/COSGN00C.cbl:98-102]
- What: the F3 branch runs `SEND-PLAIN-TEXT`, which ends with an
  unqualified `EXEC CICS RETURN` [app/cbl/COSGN00C.cbl:171-172]; control
  then falls back to MAIN-PARA's mandatory tail
  `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)`
  [app/cbl/COSGN00C.cbl:88-102]. Two RETURNS for one F3 pass; the first
  carries no TRANSID and no commarea, the second ships the sign-on
  commarea even on the "thank you" exit. ◐ Whether CICS accepts the second
  RETURN in the same task pass, and the terminal state after F3, is runtime
  CICS behaviour not visible in this unit's source.
- Impact: the farewell screen and the parked-transaction state are decided
  by two conflicting commands; the sign-on commarea persists past the
  user's exit instead of being cleared.
- Remediation hint: one qualified RETURN for F3, or `GOBACK`/clear the
  commarea before it.
- Origin: `▲ anomaly-candidate (D5, D8)` marker at analysis.md:77-87;
  analysis.md:325-327 candidate list.
- Status: **confirmed in source; runtime effect inferred**
  [app/cbl/COSGN00C.cbl:171-172] ●, [app/cbl/COSGN00C.cbl:98-102] ●
- Confidence: ● (the two statements) / ◐ (the F3-path behaviour)

### AN-AUTH-08 — `CDEMO-TO-TRANID` / `CDEMO-TO-PROGRAM` shipped blank
- Severity: LOW
- Class: D8 dead or contradictory logic
- Location: [app/cpy/COCOM01Y.cpy:23-24]
- What: `CDEMO-TO-TRANID PIC X(04)` and `CDEMO-TO-PROGRAM PIC X(08)` are
  declared in the commarea [app/cpy/COCOM01Y.cpy:23-24] but
  `READ-USER-SEC-FILE` fills only `CDEMO-FROM-TRANID`,
  `CDEMO-FROM-PROGRAM`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE`,
  `CDEMO-PGM-CONTEXT` [app/cbl/COSGN00C.cbl:224-228]; the two
  destination fields leave the unit as initialized (spaces/zeros). ◐
  Whether `COADM01C`/`COMEN01C` read them cannot be confirmed from this
  unit.
- Impact: any consumer that routes on the `CDEMO-TO-*` fields reads
  blanks set by this unit.
- Remediation hint: set them, or delete them.
- Origin: `▲ anomaly-candidate (D8)` marker at analysis.md:179-184.
- Status: **confirmed (never written in this unit); consumer behaviour unverified**
  [app/cpy/COCOM01Y.cpy:23-24], [app/cbl/COSGN00C.cbl:224-228]
- Confidence: ● (never written here) / ◐ (impact)

### AN-AUTH-09 — `WS-LK-COMMAREA` declared, never read
- Severity: LOW
- Class: D8 dead or contradictory logic
- Location: [app/cbl/COSGN00C.cbl:65-67]
- What: the LINKAGE group `01 DFHCOMMAREA / 05 LK-COMMAREA PIC X(01)
  OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`
  [app/cbl/COSGN00C.cbl:65-67] is never referenced anywhere in
  `COSGN00C.cbl` after its declaration — verified by reading the whole
  procedure division (lines 72-260); the section functions only as an
  `EIBCALEN` size probe. The same idiom appears in many sibling programs
  (e.g. `COADM01C`), consistent with a template rather than a live field.
- Impact: none at runtime; the declaration misleads readers into thinking
  the inbound commarea is parsed, when it is not.
- Remediation hint: comment it, or parse `EIBCALEN` explicitly.
- Origin: `▲ anomaly-candidate (D4/D8)` marker at analysis.md:186-188.
- Status: **confirmed** [app/cbl/COSGN00C.cbl:65-67] ●
- Confidence: ●

### AN-AUTH-10 — `CCDA-THANK-YOU` declared, never referenced
- Severity: LOW
- Class: D8 dead or contradictory logic (excavation labeled this D3; no
  stub *procedure* exists for a constant, so the D8 "set but never read"
  reading is the literal fit)
- Location: [app/cpy/COTTL01Y.cpy:23-24]
- What: `05 CCDA-THANK-YOU PIC X(40) VALUE 'Thank you for using CCDA
  application... '` [app/cpy/COTTL01Y.cpy:23-24] is never read in
  `COSGN00C.cbl`; the F3 path instead uses `CCDA-MSG-THANK-YOU` from
  `CSMSG01Y` [app/cbl/COSGN00C.cbl:89], whose text differs ('CardDemo'
  vs 'CCDA'). Two divergent thank-you strings exist and one of them is
  dead.
- Impact: none functional; a message-string fork that invites one of the two
  to be edited and the other to rot.
- Remediation hint: delete the unused constant.
- Origin: `▲ anomaly-candidate (D3)` marker at analysis.md:230-235.
- Status: **confirmed** [app/cpy/COTTL01Y.cpy:23-24], [app/cbl/COSGN00C.cbl:89] ●
- Confidence: ●

### AN-AUTH-11 — `WS-ERR-FLG` written 'Y' on paths where it is never read
- Severity: LOW
- Class: D8 dead or contradictory logic
- Location: [app/cbl/COSGN00C.cbl:92], [app/cbl/COSGN00C.cbl:248], [app/cbl/COSGN00C.cbl:253]
- What: `WS-ERR-FLG` is set to `'Y'` in three places — the invalid-key
  branch [app/cbl/COSGN00C.cbl:92], the `WHEN 13` (record-not-found) branch
  [app/cbl/COSGN00C.cbl:248] and the `WHEN OTHER` (read failed) branch
  [app/cbl/COSGN00C.cbl:253]. The only read of the flag in the program is
  `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE`
  [app/cbl/COSGN00C.cbl:138], which precedes all three writes. The writes
  at 248 and 253 therefore affect nothing; the write at 92 is likewise
  never read on that path (execution goes straight to
  `SEND-SIGNON-SCREEN` and `RETURN`). Manual hunt, no JSON candidate
  carried this.
- Impact: none at runtime for these three writes; the flag's real job is
  only the guard-path suppression at 138, and the parallel writes are
  dead code that suggests a more elaborate error-latching scheme than the one
  actually wired.
- Remediation hint: delete the three 'Y' writes or read the flag after the
  READ verdict.
- Status: **confirmed (manual D8 read)** [app/cbl/COSGN00C.cbl:138] ●,
  [app/cbl/COSGN00C.cbl:248] ●, [app/cbl/COSGN00C.cbl:253] ●
- Confidence: ●

## JSON-candidate dispositions (classes D4, D5, D7, S1)

### D4 — 27 weak candidates, all dismissed
- [app/cbl/COSGN00C.cbl:67] — `OCCURS 1 TO 32767` is the CICS commarea
  structural bound on the LINKAGE probe; see AN-AUTH-09. Not a limit
  bounding a loop/array/amount in the D4 sense. **dismissed**.
- [app/cpy/COCOM01Y.cpy:29] (`CDEMO-PGM-CONTEXT PIC 9(01)`),
  [app/cpy/COCOM01Y.cpy:33] (`CDEMO-CUST-ID PIC 9(09)`),
  [app/cpy/COCOM01Y.cpy:38] (`CDEMO-ACCT-ID PIC 9(11)`),
  [app/cpy/COCOM01Y.cpy:41] (`CDEMO-CARD-NUM PIC 9(16)`) — record-field
  lengths (a 1-digit context nibble, 9/11/16-digit IDs), not hardcoded
  limits bounding loops, amounts or pagination. **dismissed** (4).
- [app/cpy/CSDAT01Y.cpy:20] through [app/cpy/CSDAT01Y.cpy:55] — the 22
  `PIC 9(0n)` date/time field declarations (year 9(04), month/day/hh/mm/ss
  9(02), ms 9(06)). Pure layout declarations; nothing in this unit loops,
  aggregates or paginates on them. The date display they underpin is judged
  under D5 below. **dismissed** (22).
- D4's one genuine finding (the 8-char credential cap) came from the
  excavation markers, not the JSON tail: AN-AUTH-06.

### D5 — 6 medium candidates, all dismissed
- [app/bms/COSGN00.bms:51] — `INITIAL='mm/dd/yy'` is a display placeholder
  for the `CURDATE` field; no date passes through it as data.
  **dismissed**.
- [app/cbl/COSGN00C.cbl:188] — `MOVE WS-CURDATE-YEAR(3:2) TO
  WS-CURDATE-YY` truncates the year to its last two digits for the
  header's `mm/dd/yy` display [app/cbl/COSGN00C.cbl:179],
  [app/cbl/COSGN00C.cbl:190]. No century-window logic, no date arithmetic
  drives any decision in this unit; the truncation is display-only.
  **dismissed**.
- [app/cbl/COSGN00C.cbl:190] — same display move into `CURDATEO OF COSGN0AO`;
  display-only. **dismissed**.
- [app/cpy/CSDAT01Y.cpy:30] (`WS-CURDATE-MM-DD-YY` group),
  [app/cpy/CSDAT01Y.cpy:35] (`WS-CURDATE-YY PIC 9(02)`),
  [app/cpy/CSDAT01Y.cpy:43] (`WS-TIMESTAMP-DT-YYYY PIC 9(04)`) — layout
  declarations for display fields. **dismissed** (3).

### D7 — 3 strong candidates, all dismissed (2 confirmed findings came from
the excavation markers instead)
- [app/cbl/COSGN00C.cbl:91] — `WHEN OTHER` on `EIBAID` sets a visible
  `CCDA-MSG-INVALID-KEY` message, sets the error flag and rescreens
  [app/cbl/COSGN00C.cbl:91-94]. The unexpected AID is surfaced to the user
  with an explicit message, not swallowed into a guess. **dismissed**.
- [app/cbl/COSGN00C.cbl:128] — `WHEN OTHER / CONTINUE` in the guard
  `EVALUATE TRUE` is the "both fields present" else-branch; no unexpected
  value is absorbed. **dismissed**.
- [app/cbl/COSGN00C.cbl:252] — `WHEN OTHER` on the READ RESP emits the
  visible `'Unable to verify the User ...'` message and rescreens
  [app/cbl/COSGN00C.cbl:252-256]. An explicit, user-visible failure branch,
  not a silent fallback. **dismissed**.
- The two real D7 findings (untested RECEIVE return codes, unknown
  `SEC-USR-TYPE` acceptance) are AN-AUTH-04 and AN-AUTH-05, both from
  excavation markers.

### S1 — 2 strong candidates: 1 confirmed, 1 dismissed
- [app/bms/COSGN00.bms:174] — `INITIAL='Password    :'` is an on-screen
  label; no secret value is present. **dismissed**.
- [app/cbl/COSGN00C.cbl:223] — confirmed: AN-AUTH-02.

### Excavation-marker dispositions not absorbed above
- Marker at analysis.md:278-284 (`S1, cross-check`: 57-char seed rows vs
  `RECORDSIZE(80,80)`): the 23-byte gap is exactly the declared
  `SEC-USR-FILLER PIC X(23)` [app/cpy/CSUSR01Y.cpy:23] and the rows match
  the 80-byte `SEC-USER-DATA` layout
  [app/cpy/CSUSR01Y.cpy:17-23]; no secret handling is involved beyond
  AN-AUTH-01/02. **dismissed as an S1 finding** (layout is consistent).

## Manual-class verdicts (read-based)

- **D1 (unreachable/dead paths)** — none found. Read all 260 lines of
  [app/cbl/COSGN00C.cbl]; both `WHEN DFHPF3` and `WHEN OTHER` on `EIBAID`
  have producers (CICS-supplied AIDs) and reachable bodies
  [app/cbl/COSGN00C.cbl:85-95]; the `IF EIBCALEN = 0` first-entry branch is
  reachable at every fresh `CC00` start [app/cbl/COSGN00C.cbl:80]; the
  MAIN-PARA tail RETURN [app/cbl/COSGN00C.cbl:98-102] is executable on
  re-entry passes (it follows `XCTL`-driven returns as well as every
  guard path), so no code-after-unconditional-jump is dead. The one
  suspicious construction (two RETURNS on the F3 pass) is judged as D8
  (AN-AUTH-07), not as dead code.
- **D6 (loop-tail/last-record loss)** — none found. Read the entire
  procedure division: the program contains no `PERFORM VARYING` and no
  `PERFORM UNTIL`/`UNTIL` loop whatsoever, so there is no control-break or
  aggregation tail to lose; the copybooks
  [app/cpy/COCOM01Y.cpy], [app/cpy/CSDAT01Y.cpy] and the BMS source
  [app/bms/COSGN00.bms] carry no loop logic.
- **D8 (dead or contradictory logic)** — findings AN-AUTH-07 (double
  RETURN), AN-AUTH-08 (`CDEMO-TO-*` never set), AN-AUTH-09 (`WS-LK-COMMAREA`
  declared-never-read), AN-AUTH-10 (`CCDA-THANK-YOU`
  declared-never-referenced), AN-AUTH-11 (`WS-ERR-FLG` dead writes). All
  verified by reading [app/cbl/COSGN00C.cbl] end to end plus
  [app/cpy/COCOM01Y.cpy:23-24] and [app/cpy/COTTL01Y.cpy:23-24].
- **S2 (authorization gaps)** — finding AN-AUTH-03 (commarea role parked
  without integrity protection). Within the unit, the only role decision is
  the binary `CDEMO-USRTYP-ADMIN` branch [app/cbl/COSGN00C.cbl:230-240];
  the sign-on screen itself is by design reachable on `CC00` before
  authentication, and no per-function gate exists before the `XCTL`
  [app/cbl/COSGN00C.cbl:231-239] — fine-grained enforcement, if any, lives
  in the out-of-scope child programs.

## Per-class coverage table — authentication-and-session

| Class | Verdict |
|---|---|
| D1 | none found (manual read: all 260 lines of [app/cbl/COSGN00C.cbl]; EIBAID branches at [app/cbl/COSGN00C.cbl:85-95] have CICS producers; tail RETURN at [app/cbl/COSGN00C.cbl:98-102] reachable on re-entry) |
| D2 | out of scope for this packet (classes in packet j1: D4, D5, D7, S1) |
| D3 | out of scope for this packet — the excavation D3 marker (`CCDA-THANK-YOU`) was judged under D8 (AN-AUTH-10) because no stub procedure is involved |
| D4 | AN-AUTH-06; 27 weak JSON candidates dismissed (PIC/OCCURS layout noise — see dispositions) |
| D5 | none found; 6 medium JSON candidates dismissed (2-digit-year header display only — see dispositions) |
| D6 | none found (manual read: no `PERFORM VARYING`/`UNTIL` loop in [app/cbl/COSGN00C.cbl]; data-definition copybooks only) |
| D7 | AN-AUTH-04, AN-AUTH-05; 3 strong JSON `WHEN OTHER` candidates dismissed (explicit user-visible branches) |
| D8 | AN-AUTH-07, AN-AUTH-08, AN-AUTH-09, AN-AUTH-10, AN-AUTH-11 (manual read of [app/cbl/COSGN00C.cbl], [app/cpy/COCOM01Y.cpy], [app/cpy/COTTL01Y.cpy]) |
| D9 | out of scope for this packet |
| S1 | AN-AUTH-01, AN-AUTH-02; 1 candidate dismissed (screen label); 1 marker dismissed (record-layout cross-check) |
| S2 | AN-AUTH-03 (manual read: role decision at [app/cbl/COSGN00C.cbl:230-240], commarea parking at [app/cbl/COSGN00C.cbl:98-102]) |
| S3 | out of scope for this packet |

**Totals for this packet**: 11 findings (9 from excavation markers / JSON
candidates, plus AN-AUTH-11 found by the manual D8 read); 38 candidate or
marker dispositions dismissed with one-line reasons above (27 D4 weak PIC
tail, 6 D5, 3 D7 `WHEN OTHER`, 1 S1 label, 1 S1 layout cross-check).
Out-of-scope units and the other two in-scope units' packets are untouched.
