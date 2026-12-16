# batch-orchestration.j1 - unit: batch-orchestration

Judged from sources only (no unit analysis exists for batch-orchestration; this run's Protocol A
scope is interest-calculation, transaction-posting, authentication-and-session). Packet files
`app/cbl/COBSWAIT.cbl`, `app/cpy/CSUTLDWY.cpy`, `app/jcl/INTRDRJ1.JCL` were read end to end, no
sampling. The copybook's sole consumer pair was also read to judge the declaration candidates in
context: the companion procedure copybook `app/cpy/CSUTLDPY.cpy` (all 375 lines) and the two
programs that `COPY 'CSUTLDWY'` — `app/cbl/COACTUPC.cbl:166` and
`app/app-transaction-type-db2/cbl/COTRTUPC.cbl:76`. Flag-name references were verified by grep
across the whole `app/` tree. Stack instantiation used: COBOL (PIC clauses, 88-level conditions,
REDEFINES, ACCEPT/CALL), JCL (DD/DCB parameters, utility control).

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 11 | 0 | 11 | 0 | no candidate survives: all are field declarations or record-format conventions, not logic bounds |
| D5 | 16 | 2 | 14 | 0 | F01 (family: THIS-CENTURY/LAST-CENTURY, members at CSUTLDWY.cpy:9 and :10) |
| D1 | 0 | 0 | 0 | 0 | none found in this packet |
| D6 | 0 | 0 | 0 | 0 | none found in this packet |
| D8 | 0 | 0 | 0 | 3 | F02, F03, F04 |
| S2 | 0 | 0 | 0 | 0 | none found in this packet |

Scanned-candidate totals: 27 judged (11 + 16), 2 confirmed (one finding, one family), 25
dismissed. Manual classes D1, D6, D8, S2 actively hunted as instructed.

## Findings

### F01 - D5 - severity: medium - ●
- anchor: `app/cpy/CSUTLDWY.cpy:9-10`
- what: Century validation admits exactly two values — `88 THIS-CENTURY VALUE 20` and
  `88 LAST-CENTURY VALUE 19` on `WS-EDIT-DATE-CC`; every other century fails validation.
- why: the consumer tests `IF THIS-CENTURY OR LAST-CENTURY ... ELSE SET INPUT-ERROR ... 'Century
  is not valid.'` [app/cpy/CSUTLDPY.cpy:70-84], so any date with century 21+ (i.e. from
  2100-01-01 onward) or a corrupted century is rejected as invalid input — a hard ceiling at
  year 2099, acknowledged in the source comment [app/cpy/CSUTLDPY.cpy:66-68]. Fail-safe (explicit
  error, not silent misclassification), but a correctness limit under edge conditions that a
  bug-for-bug rewrite must preserve.

### F02 - D8 - severity: low - ●
- anchor: `app/cpy/CSUTLDWY.cpy:33-34`
- what: `88 WS-VALID-FEB-DAY VALUES 1 THROUGH 28` is defined but never referenced anywhere in
  the corpus.
- why: grep across `app/` finds only the definition. February 29 is instead handled live via
  `IF WS-FEBRUARY AND WS-DAY-29` [app/cpy/CSUTLDPY.cpy:243-244] with a correct Gregorian
  divisibility test (divide by 400 when the year within century is 00, else by 4;
  [app/cpy/CSUTLDPY.cpy:245-256]) — so this is dead logic, not a leap-day loss. Had it been
  referenced as the sole February check, it would have been a D5 leap-day rejection; as-is it is
  an unreferenced condition name.

### F03 - D8 - severity: low - ●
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

### F04 - D8 - severity: low - ●
- anchor: `app/cpy/CSUTLDWY.cpy:44-45`
- what: The two group-level 88s on `WS-EDIT-DATE-FLGS` partition only two of the flag state
  space — `WS-EDIT-DATE-IS-VALID` = LOW-VALUES (all three flags low) and
  `WS-EDIT-DATE-IS-INVALID` = '000' (all three flags '0'); mixed states match neither.
- why: after e.g. a blank year the group holds 'B' + flag bytes ('B00'-type states:
  [app/cpy/CSUTLDPY.cpy:33] sets `FLG-YEAR-BLANK` = 'B'), which is neither valid nor invalid per
  the 88 pair. Latent, not currently reachable as a wrong decision: `WS-EDIT-DATE-IS-INVALID` is
  never tested (F03), and failure is carried by `INPUT-ERROR` plus the `WS-EDIT-DATE-IS-VALID`
  test [app/cpy/CSUTLDPY.cpy:274], under which mixed states correctly fail.

## Dismissals

- `app/jcl/INTRDRJ1.JCL:18` - D4 - `DCB=(LRECL=80,BLKSIZE=80)` is the fixed 80-byte JCL record
  format the JES internal reader requires; a record format convention, not a coded bound — a
  longer record in the submitted member would be a malformed member, not an overflow of a limit.
- `app/cbl/COBSWAIT.cbl:30` - D4 - `PIC 9(8) COMP` is a field declaration (largest centisecond
  count it can pass to MVSWAIT, ≈ 11.6 days), not a bound enforced in logic; the `X(8)` input
  field `PARM-VALUE` [app/cbl/COBSWAIT.cbl:31] caps the value at 8 digits anyway.
- `app/cpy/CSUTLDWY.cpy:8,13,15,18,27,36,41,63,68` - D4 - family of 9 members — all are PIC
  sizes of date-component or message fields (numeric REDEFINES of CC, YY, CCYY, MM, DD, CCYYMMDD,
  YYYYMMDD, `WS-SEVERITY`, `WS-MSG-NO`); data declarations, not magic numbers bounding loops,
  arrays, amounts or pagination.
- `app/cpy/CSUTLDWY.cpy:4-5` - D5 - family of 2 members (lines 4, 5) — group declarations
  `WS-EDIT-DATE-CCYYMMDD` / `WS-EDIT-DATE-CCYY`; the design carries the century explicitly, no
  windowing in the declarations.
- `app/cpy/CSUTLDWY.cpy:11-12` - D5 - family of 2 members (lines 11, 12) — `WS-EDIT-DATE-YY
  PIC X(2)` and its numeric REDEFINES: the 2-digit year is a subfield of an explicit 4-digit
  year, used only for the YY=00 century-divisibility test [app/cpy/CSUTLDPY.cpy:245-248], never
  windowed.
- `app/cpy/CSUTLDWY.cpy:14-15` - D5 - family of 2 members (lines 14, 15) — `WS-EDIT-DATE-CCYY-N`
  numeric redefinition of the explicit 4-digit year; declaration.
- `app/cpy/CSUTLDWY.cpy:35-36` - D5 - family of 2 members (lines 35, 36) —
  `WS-EDIT-DATE-CCYYMMDD-N` numeric redefinition; declaration.
- `app/cpy/CSUTLDWY.cpy:39-41` - D5 - family of 3 members (lines 39, 40, 41) — `WS-CURRENT-DATE`
  structure; filled from `FUNCTION CURRENT-DATE` into the `X(8)` field
  [app/cpy/CSUTLDPY.cpy:343]; declaration, no century logic.
- `app/cpy/CSUTLDWY.cpy:59` - D5 - `VALUE 'YYYYMMDD'` on `WS-DATE-FORMAT` is the LE-services
  date mask constant (same literal re-MOVEd at [app/cpy/CSUTLDPY.cpy:291] before the `CSUTLDTC`
  call); a format name, not date arithmetic.
- `app/cpy/CSUTLDWY.cpy:8` - D5 - `WS-EDIT-DATE-CC-N PIC 9(2)` numeric redefinition;
  declaration (same source line as the D4 row above — a separate candidate entry).
- `app/cpy/CSUTLDWY.cpy:13` - D5 - `WS-EDIT-DATE-YY-N PIC 9(2)` numeric redefinition;
  declaration (same source line as the D4 row above — a separate candidate entry).

## Manual-class notes

**D1 (unreachable / dead paths):** `COBSWAIT` is straight-line — `ACCEPT PARM-VALUE FROM SYSIN`,
`MOVE` to the COMP field, `CALL 'MVSWAIT'`, `STOP RUN` [app/cbl/COBSWAIT.cbl:36-40] — no
conditionals, hence no unreachable branches. `INTRDRJ1.JCL` executes both steps unconditionally
(no COND/IF parameters): IDCAMS REPRO [app/jcl/INTRDRJ1.JCL:6-12] then IEBGENER
[app/jcl/INTRDRJ1.JCL:14-18]. `CSUTLDWY.cpy` has no procedure code; its never-referenced
condition definitions are reported as D8 (F02, F03). None found in this packet.

**D6 (loop-tail / last-record loss):** no aggregation or control-break logic exists in the
packet. `COBSWAIT` reads one SYSIN record and stops [app/cbl/COBSWAIT.cbl:36-40]. `INTRDRJ1.JCL`
uses whole-file utilities: IDCAMS `REPRO IFILE(IN) OFILE(OUT)` copies the complete dataset
[app/jcl/INTRDRJ1.JCL:11], IEBGENER copies the complete member with `SYSIN DD DUMMY` (no
control cards, no generative loop) [app/jcl/INTRDRJ1.JCL:16-18]. The copybook is data-only.
None found in this packet.

**D8 (dead or contradictory logic):** three findings, all in the flag/condition definitions of
`CSUTLDWY.cpy` as exercised by `CSUTLDPY.cpy`: dead `WS-VALID-FEB-DAY` definition (F02), ten
set-but-never-read condition names (F03), and the non-partitioning valid/invalid 88 pair (F04).
Also examined `COBSWAIT` (no flags, no duplicate conditions; the header comment says "PARM IN
CENTISECONDS" [app/cbl/COBSWAIT.cbl:5] while the value actually arrives via `ACCEPT ... FROM
SYSIN` [app/cbl/COBSWAIT.cbl:36] rather than a `PROCEDURE DIVISION USING` PARM — a comment/code
mismatch noted here, not counted as a finding) and the JCL (no contradictory parameters found).
Leap-year handling itself was verified correct (400/4 rule, F02 'why'). No further D8 anomalies
in this packet.

**S2 (authorization gaps):** `COBSWAIT` performs only a timed wait — no authorization surface
[app/cbl/COBSWAIT.cbl:36-40]. `CSUTLDWY.cpy` is data declarations. `INTRDRJ1.JCL` does submit a
second job to the JES internal reader (`SYSOUT=(A,INTRDR)` [app/jcl/INTRDRJ1.JCL:18], target
member `AWS.M2.CARDDEMO.JCL(INTRDRJ2)` [app/jcl/INTRDRJ1.JCL:17]) — but JCL has no in-source
authorization concept to inspect: submission runs under the submitting job's own JES identity
and access control is external (RACF/dataset security), with no in-code role check to be missing.
None found in this packet.
