# Analysis — authentication-and-session

Unit purpose: Sign-on, credential check and the shared CICS session/commarea
context. [app/jcl/DUSRSECJ.jcl:1-2]

Coverage: all 9 packet files read fully in one pass; both critical files
(`app/cbl/COSGN00C.cbl`, `app/cpy/CSUSR01Y.cpy`) read to the last line.
No `▲ partial read`, no `▲ windowed read`.

## Program COSGN00C — the sign-on program ●

Role: CICS COBOL sign-on screen for the CardDemo application; validates user
ID + password against the `USRSEC` CICS file and, on success, links the
admin or standard menu program with the session commarea.
[app/cbl/COSGN00C.cbl:1-5] Program-ID `COSGN00C`, `AUTHOR. AWS`.
[app/cbl/COSGN00C.cbl:23-24]

### Data declarations ●

- `WS-PGMNAME` `PIC X(08) VALUE 'COSGN00C'` — program name for the screen
  header and for the commarea provenance field.
  [app/cbl/COSGN00C.cbl:36]
- `WS-TRANID` `PIC X(04) VALUE 'CC00'` — the transaction ID: both the header
  label and the `TRANSID` of the final `CICS RETURN`.
  [app/cbl/COSGN00C.cbl:37]
- `WS-MESSAGE` `PIC X(80) VALUE SPACES` — message buffer that ends on the
  `ERRMSGO` map field or as plain text. [app/cbl/COSGN00C.cbl:38]
- `WS-USRSEC-FILE` `PIC X(08) VALUE 'USRSEC  '` (two trailing spaces, the
  8-byte CICS file name) — the `DATASET` of the credential `CICS READ`.
  [app/cbl/COSGN00C.cbl:39], used at [app/cbl/COSGN00C.cbl:212]
- `WS-ERR-FLG` `PIC X(01)` with 88-levels `ERR-FLG-ON` `VALUE 'Y'` /
  `ERR-FLG-OFF` `VALUE 'N'` — local "a user-facing error just happened"
  flag, gates the credential check. [app/cbl/COSGN00C.cbl:40-42]
- `WS-RESP-CD` / `WS-REAS-CD` `PIC S9(09) COMP VALUE ZEROS` — CICS
  RESP/RESP2 receivers for `RECEIVE`, `READ`, `SEND`.
  [app/cbl/COSGN00C.cbl:43-44]
- `WS-USER-ID` `PIC X(08)`, `WS-USER-PWD` `PIC X(08)` — the uppercased
  input values; `WS-USER-ID` is also the `RIDFLD` of the key read.
  [app/cbl/COSGN00C.cbl:45-46]
- Copy sequence in WS: `COCOM01Y` (commarea), `COSGN00` (BMS generated),
  `COTTL01Y` (titles), `CSDAT01Y` (date/time), `CSMSG01Y` (messages),
  `CSUSR01Y` (user record), then `DFHAID`, `DFHBMSCA`.
  [app/cbl/COSGN00C.cbl:48-58]
- LINKAGE: `DFHCOMMAREA` `01` group — `LK-COMMAREA PIC X(01) OCCURS 1 TO
  32767 TIMES DEPENDING ON EIBCALEN` — receives whatever the transaction
  passed. [app/cbl/COSGN00C.cbl:65-67]

### MAIN-PARA (entry/dispatch) ●

1. `SET ERR-FLG-OFF TO TRUE` — reset the local error flag.
   [app/cbl/COSGN00C.cbl:75]
2. `MOVE SPACES TO WS-MESSAGE ERRMSGO OF COSGN0AO` — clear the message
   buffer and the screen message field before anything is decided.
   [app/cbl/COSGN00C.cbl:77-78]
3. `IF EIBCALEN = 0` → first entry: `MOVE LOW-VALUES TO COSGN0AO`
   (zeroes the map output half, including `ERRORMSGO`/`ERRMSGO` positions)
   and `MOVE -1 TO USERIDL OF COSGN0AI` (sentinel length on the user-ID
   address field), then `PERFORM SEND-SIGNON-SCREEN`.
   [app/cbl/COSGN00C.cbl:80-83]
   ◐ The `-1` into a `COMP S9(4)` address field is the idiom used to force
   CICS "no data / reposition" semantics on that map item from the first
   screen send. [app/cbl/COSGN00C.cbl:82]
4. `ELSE` (re-entry, `EIBCALEN > 0`): `EVALUATE EIBAID` —
   - `WHEN DFHENTER` → `PERFORM PROCESS-ENTER-KEY`.
     [app/cbl/COSGN00C.cbl:86-87]
   - `WHEN DFHPF3` → `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE` then
     `PERFORM SEND-PLAIN-TEXT`. [app/cbl/COSGN00C.cbl:88-90]
   - `WHEN OTHER` → `MOVE 'Y' TO WS-ERR-FLG`,
     `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`, `PERFORM SEND-SIGNON-SCREEN`.
     [app/cbl/COSGN00C.cbl:91-94]
5. Unconditionally after the IF, and after the EVALUATE in the DFHENTER
   branch: `EXEC CICS RETURN TRANSID (WS-TRANID) COMMAREA
   (CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA) END-EXEC` —
   parks the terminal back on transaction `CC00` carrying the full
   commarea. [app/cbl/COSGN00C.cbl:98-102]

   ▲ anomaly-candidate (D5, D8): `SEND-PLAIN-TEXT` (the F3 path) already
   executes its own unqualified `EXEC CICS RETURN` with no `TRANSID`
   [app/cbl/COSGN00C.cbl:171-172] before control falls back to MAIN-PARA's
   `CICS RETURN TRANSID(CC00)` [app/cbl/COSGN00C.cbl:98-102]. Two RETURNS
   per F3 pass; the first has no TRANSID. The second RETURN also ships the
   (partially or fully zeroed) `CARDDEMO-COMMAREA`, so the "thank you"
   farewell is sent while the terminal is still handed to `CC00` carrying
   the sign-on commarea. [app/cbl/COSGN00C.cbl:88-102]
   ◐ Whether CICS accepts two sequential `CICS RETURN`s here, and what the
   terminal state is after the F3 path, is runtime CICS behaviour not
   visible in the source. (context: app/cbl/COSGN00C.cbl:171-172)
6. ◐ On the successful branch, `XCTL` to `COADM01C`/`COMEN01C` is a new
   task; when either child eventually issues `CICS RETURN TRANSID(CC00)`,
   this program re-enters with `EIBCALEN > 0` and the commarea the unit
   built. [app/cbl/COSGN00C.cbl:231-239], [app/cbl/COSGN00C.cbl:80]

### PROCESS-ENTER-KEY (credential check) ●

1. `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP(WS-RESP-CD)
   RESP2(WS-REAS-CD) END-EXEC` — pulls the entered fields into `COSGN0AI`.
   [app/cbl/COSGN00C.cbl:110-115]
2. `EVALUATE TRUE` with two guard branches:
   - `WHEN USERIDI OF COSGN0AI = SPACES OR LOW-VALUES` →
     `MOVE 'Y' TO WS-ERR-FLG`, message `'Please enter User ID ...'`,
     `MOVE -1 TO USERIDL OF COSGN0AI`, `PERFORM SEND-SIGNON-SCREEN`.
     [app/cbl/COSGN00C.cbl:118-122]
   - `WHEN PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES` → same pattern with
     message `'Please enter Password ...'` and
     `MOVE -1 TO PASSWDL OF COSGN0AI`.
     [app/cbl/COSGN00C.cbl:123-127]
   - `WHEN OTHER → CONTINUE`. [app/cbl/COSGN00C.cbl:128-129]
   ◐ The `= LOW-VALUES` comparison of a `PIC X(8)` field to all-ones is
   effectively "all zero bytes" (X'00') here; it mirrors the `MOVE -1 TO
   *L OF COSGN0AI` sentinel CICS uses to signal empty items — the guard
   exists so a re-shown screen is not treated as a typed value.
   [app/cbl/COSGN00C.cbl:118-127]
   ▲ anomaly-candidate (D7): `WS-RESP-CD`/`WS-REAS-CD` from this `RECEIVE`
   are never inspected — a `RECEIVE` failure would still leave stale map
   data in `COSGN0AI` and execution would continue straight into the
   `UPPER-CASE` moves below. [app/cbl/COSGN00C.cbl:110-115]
3. Normalization: `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO
   WS-USER-ID CDEMO-USER-ID` and `MOVE FUNCTION UPPER-CASE(PASSWDI OF
   COSGN0AI) TO WS-USER-PWD` — both credentials are uppercased in place
   before the lookup; the user ID is simultaneously copied into the
   commarea. [app/cbl/COSGN00C.cbl:132-136]
4. `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE END-IF.` — the read is
   skipped entirely whenever a guard fired (flag set to `'Y'`).
   [app/cbl/COSGN00C.cbl:138-140]

### READ-USER-SEC-FILE (lookup + verdict + link) ●

1. `EXEC CICS READ DATASET(WS-USRSEC-FILE) INTO(SEC-USER-DATA)
   LENGTH(LENGTH OF SEC-USER-DATA) RIDFLD(WS-USER-ID)
   KEYLENGTH(LENGTH OF WS-USER-ID) RESP(WS-RESP-CD) RESP2(WS-REAS-CD)
   END-EXEC` — keyed read of the `USRSEC` CICS file on the 8-byte
   `WS-USER-ID`. [app/cbl/COSGN00C.cbl:211-219]
2. `EVALUATE WS-RESP-CD`:
   - `WHEN 0` (record found):
     `IF SEC-USR-PWD = WS-USER-PWD` — **single case-sensitive string
     equality of two `PIC X(08)` fields; no hashing, no transform**
     [app/cbl/COSGN00C.cbl:223], then the commarea is populated:
     `CDEMO-FROM-TRANID ← WS-TRANID`, `CDEMO-FROM-PROGRAM ← WS-PGMNAME`,
     `CDEMO-USER-ID ← WS-USER-ID`, `CDEMO-USER-TYPE ← SEC-USR-TYPE`,
     `CDEMO-PGM-CONTEXT ← ZEROS` (= `CDEMO-PGM-ENTER`).
     [app/cbl/COSGN00C.cbl:224-228]
     Branch on the 88 `CDEMO-USRTYP-ADMIN`:
     - admin → `EXEC CICS XCTL PROGRAM('COADM01C')
       COMMAREA(CARDDEMO-COMMAREA) END-EXEC`
       [app/cbl/COSGN00C.cbl:230-234]
     - else → `EXEC CICS XCTL PROGRAM('COMEN01C')
       COMMAREA(CARDDEMO-COMMAREA) END-EXEC`
       [app/cbl/COSGN00C.cbl:235-239]
     - wrong password → message `'Wrong Password. Try again ...'`,
       `MOVE -1 TO PASSWDL OF COSGN0AI`, `PERFORM SEND-SIGNON-SCREEN`.
       [app/cbl/COSGN00C.cbl:241-245]
   - `WHEN 13` (record not found) → message
     `'User not found. Try again ...'`, `MOVE -1 TO USERIDL OF COSGN0AI`,
     `PERFORM SEND-SIGNON-SCREEN`. [app/cbl/COSGN00C.cbl:247-251]
   - `WHEN OTHER` → message `'Unable to verify the User ...'`, same
     cursor-on-user-ID reshow. [app/cbl/COSGN00C.cbl:252-256]

   Worked example (seed data): user types `admin001` / `password`.
   UPPER-CASE yields `ADMIN001` / `PASSWORD`
   [app/cbl/COSGN00C.cbl:132-136]. `CICS READ` with `RIDFLD(ADMIN001)`
   finds the record seeded in the JCL
   `ADMIN001MARGARET ... PASSWORDA` [app/jcl/DUSRSECJ.jcl:35]; the read is
   keyed, so only that one 80-byte row comes back.
   `SEC-USR-PWD` = `PASSWORD` [app/jcl/DUSRSECJ.jcl:35] equals
   `WS-USER-PWD` = `PASSWORD`, so the admin branch fires and `XCTL
   COADM01C` runs with `CDEMO-USER-TYPE = 'A'` (88 `CDEMO-USRTYP-ADMIN`)
   and `CDEMO-PGM-CONTEXT = 0`. [app/cbl/COSGN00C.cbl:223-234]
   Failed variant: `ADMIN001` / `wrongpass` → RESP 0, comparison fails
   (`WRONGPASS` ≠ `PASSWORD`), reshow with `'Wrong Password. Try again
   ...'` and no `XCTL`. [app/cbl/COSGN00C.cbl:241-245]
   Not-found variant: `GHOST000` → RESP 13,
   `'User not found. Try again ...'`. [app/cbl/COSGN00C.cbl:247-251]
   ▲ anomaly-candidate (D7): a `SEC-USR-TYPE` of any byte other than `'A'`
   (a byte other than `'U'` included, e.g. a trailing space from a shorter
   seed row) silently lands in the `ELSE` (user) branch — there is no
   explicit `WHEN` for an unknown type; only `'A'` is discriminated.
   [app/cbl/COSGN00C.cbl:230-240]

▲ anomaly-candidate (D8): `CDEMO-TO-TRANID` and `CDEMO-TO-PROGRAM` are
never written by this unit — the commarea goes out with the destination
program/transaction fields blank; the receiving programs
(`COADM01C`/`COMEN01C`, out of scope) must either set them or ignore them.
[app/cpy/COCOM01Y.cpy:23-24] ◐ Consumer behaviour cannot be confirmed from
this unit. (context: app/cbl/COSGN00C.cbl:224-228)

▲ anomaly-candidate (D4/D8): `WS-LK-COMMAREA` (the LINKAGE group) is never
referenced again in the source after its declaration — the LINKAGE section
is a pure `EIBCALEN` size probe. [app/cbl/COSGN00C.cbl:65-67]

### SEND-SIGNON-SCREEN / SEND-PLAIN-TEXT / POPULATE-HEADER-INFO ●

- `SEND-SIGNON-SCREEN`: `POPULATE-HEADER-INFO`, then
  `MOVE WS-MESSAGE TO ERRMSGO OF COSGN0AO`, then
  `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE
  CURSOR END-EXEC`. [app/cbl/COSGN00C.cbl:145-157]
- `SEND-PLAIN-TEXT`: `EXEC CICS SEND TEXT FROM(WS-MESSAGE)
  LENGTH(LENGTH OF WS-MESSAGE) ERASE FREEKB END-EXEC` followed by an
  unqualified `EXEC CICS RETURN END-EXEC` (see the double-RETURN candidate
  above). [app/cbl/COSGN00C.cbl:162-173]
- `POPULATE-HEADER-INFO`: `MOVE FUNCTION CURRENT-DATE TO
  WS-CURDATE-DATA`; fills `TITLE01O ← CCDA-TITLE01`, `TITLE02O ←
  CCDA-TITLE02`, `TRNNAMEO ← WS-TRANID`, `PGMNAMEO ← WS-PGMNAME`;
  re-derives `mm/dd/yy` into `CURDATEO` and `hh:mm:ss` into `CURTIMEO`
  via the `CSDAT01Y` work fields; `CICS ASSIGN APPLID` → `APPLIDO`,
  `CICS ASSIGN SYSID` → `SYSIDO`. [app/cbl/COSGN00C.cbl:177-204]

### Error & edge handling, external calls ●

Error handling is message+rescreen only: no `CICS ABEND`, no `CICS HANDLE
ERROR` block, no `EIBRESP`/`EIBRESP2` inspection beyond the two
`WS-RESP-CD` `EVALUATE`s shown. [app/cbl/COSGN00C.cbl:75-140]
External services invoked: BMS `RECEIVE`/`SEND`, `CICS READ` (`USRSEC`
CICS file), `CICS XCTL` (`COADM01C`/`COMEN01C`), `CICS ASSIGN` (APPLID,
SYSID), `CICS SEND TEXT`, `CICS RETURN`. [app/cbl/COSGN00C.cbl:98-102],
[app/cbl/COSGN00C.cbl:110-115], [app/cbl/COSGN00C.cbl:151-157],
[app/cbl/COSGN00C.cbl:164-169], [app/cbl/COSGN00C.cbl:198-204],
[app/cbl/COSGN00C.cbl:211-219], [app/cbl/COSGN00C.cbl:231-239]
No files are written by this program; the only persisted effect the unit
produces is the read of the user-security KSDS, whose contents were
established by `DUSRSECJ`. ◐ (context: app/cbl/COSGN00C.cbl)

## Copybook roles ●

- `CSUSR01Y` defines `SEC-USER-DATA` — the 80-byte credential row
  [app/cpy/CSUSR01Y.cpy:17-23] (details in `data-dictionary.md`).
- `COCOM01Y` defines `CARDDEMO-COMMAREA` — the inter-program session
  context [app/cpy/COCOM01Y.cpy:19-44].
- `COTTL01Y` defines `CCDA-SCREEN-TITLE` (`CCDA-TITLE01`, `CCDA-TITLE02`,
  `CCDA-THANK-YOU`). [app/cpy/COTTL01Y.cpy:17-24]
  ▲ anomaly-candidate (D3): `CCDA-THANK-YOU` is declared but **never
  referenced** in `COSGN00C` — the F3 path uses `CCDA-MSG-THANK-YOU`
  from `CSMSG01Y` instead; the two "thank you" strings diverge
  (`'Thank you for using CCDA application... '` vs `'Thank you for
  using CardDemo application...      '`). [app/cpy/COTTL01Y.cpy:23-24],
  [app/cpy/CSMSG01Y.cpy:18-19], [app/cbl/COSGN00C.cbl:89]
- `CSDAT01Y` defines `WS-DATE-TIME` (current date/time unpacking).
  [app/cpy/CSDAT01Y.cpy:17-55]
- `CSMSG01Y` defines `CCDA-COMMON-MESSAGES` (`CCDA-MSG-THANK-YOU`,
  `CCDA-MSG-INVALID-KEY`). [app/cpy/CSMSG01Y.cpy:17-21]
- `COSGN00.CPY` (generated BMS): `COSGN0AI` / `COSGN0AO`.
  [app/cpy-bms/COSGN00.CPY:17], [app/cpy-bms/COSGN00.CPY:85-152]
- `COSGN00.bms` (DFHMSD source): map `COSGN0A`, `SIZE=(24,80)`,
  `MODE=INOUT`; user input field `USERID` `FSET,IC,NORM,UNPROT`
  `LENGTH=8` at `POS=(19,43)`; password field `PASSWD`
  `DRK,FSET,UNPROT` `LENGTH=8` at `POS=(20,43)` with
  `INITIAL='________'`. [app/bms/COSGN00.bms:19-28],
  [app/bms/COSGN00.bms:156-180]

## JCL DUSRSECJ — seed for the credential file ●

1. `PREDEL` `IEFBR14` on `AWS.M2.CARDDEMO.USRSEC.PS` with
   `DISP=(MOD,DELETE,DELETE)` — removes any prior flat-file seed.
   [app/jcl/DUSRSECJ.jcl:23-26]
2. `STEP01` `IEBGENER`: 10 in-stream rows written to
   `AWS.M2.CARDDEMO.USRSEC.PS`, `DCB=(LRECL=80,RECFM=FB,DSORG=PS,
   BLKSIZE=0)`. [app/jcl/DUSRSECJ.jcl:32-49]
   The rows are 5 admins (`ADMIN001`–`ADMIN005`, type `A`) and 5 users
   (`USER0001`–`USER0005`, type `U`), **all with password
   `PASSWORD`** (the 9th–16th characters of the 20-byte `SEC-USR-PWD`+
   `SEC-USR-TYPE` region in each row). [app/jcl/DUSRSECJ.jcl:35-44]
   ▲ anomaly-candidate (S1): the 10 seed credentials are literal
   in-stream JCL, and every one of them is the same word `PASSWORD`
   in plaintext — no hash, no transform, in a checked-in job stream.
   [app/jcl/DUSRSECJ.jcl:35-44]
3. `STEP02` `IDCAMS DEFINE CLUSTER
   AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, `KEYS(8,0)`,
   `RECORDSIZE(80,80)`, `REUSE INDEXED TRACKS(45,15)
   FREESPACE(10,15) CISZ(8192)`, `DATA ...VSAM.KSDS.DAT`,
   `INDEX ...VSAM.KSDS.IDX`, after `SET MAXCC = 0` on the preceding
   `DELETE`. [app/jcl/DUSRSECJ.jcl:58-73]
4. `STEP03` `IDCAMS REPRO INFILE(IN) OUTFILE(OUT)` copies the PS seed
   into the KSDS; `//IN` = the PS, `//OUT` = the KSDS, both `DISP=SHR`.
   [app/jcl/DUSRSECJ.jcl:80-88]
   ◐ The `REPRO` step assumes the PS is already sorted on the 8-byte
   key; the in-stream order (`ADMIN001`…`ADMIN005`, `USER0001`…`USER0005`)
   is ascending, so the assumption holds for this seed.
   [app/jcl/DUSRSECJ.jcl:35-44], [app/jcl/DUSRSECJ.jcl:87]
   ▲ anomaly-candidate (S1, cross-check): seeded row length is 57
   characters in the JCL stream (e.g. `ADMIN001` + 20-byte FNAME +
   20-byte LNAME + `PASSWORD` + `A` = 57); the KSDS `RECORDSIZE(80,80)`
   pads the row to 80 bytes, so the trailing 23 bytes are
   `SEC-USR-FILLER` and will be `X'40'` (blank) after REPRO — matching
   `SEC-USR-FILLER PIC X(23)`. [app/cpy/CSUSR01Y.cpy:23],
   [app/jcl/DUSRSECJ.jcl:66]
   No step in this unit ever DELETEs or REWRITES the KSDS after seeding
   — the credential file is write-once from the application's point of
   view; `COSGN00C` only READs it. ◐ (context: app/jcl/DUSRSECJ.jcl)

## Anomaly scan (this unit)

Manual-class verdicts (from reading, not from `anomaly-candidates.json`):

- **D1 (dead paths)**: checked, none found. Both `WHEN DFHPF3` and
  `WHEN OTHER` branches have a producer (`EIBAID` from CICS) and
  reachable bodies. [app/cbl/COSGN00C.cbl:85-95]
- **D5 (dates)**: only `CURRENT-DATE` unpack for the header display;
  no arithmetic on the date, no 2-digit-year comparison that would
  affect a decision. [app/cbl/COSGN00C.cbl:179], [app/cbl/COSGN00C.cbl:188]
- **D6 (loop tails)**: no aggregation/control-break loops in this unit.
  (context: app/cbl/COSGN00C.cbl)
- **D8 (dead/contradictory logic)**: `WS-LK-COMMAREA` declared-never-read
  (see D8 candidate above); `CCDA-THANK-YOU` declared-never-read (see D3
  candidate above). No duplicate branches with different outcomes.
  [app/cbl/COSGN00C.cbl:65-67], [app/cpy/COTTL01Y.cpy:23-24]
- **S2 (authorization gaps)**: within the unit, the *only* role
  decision is the binary `CDEMO-USRTYP-ADMIN` branch that chooses which
  menu program to `XCTL` to; there is no per-screen gate on the sign-on
  program itself (the screen is reachable by any terminal on `CC00`)
  and no per-function gate before the `XCTL`. The fine-grained
  enforcement (if any) lives in `COADM01C`/`COMEN01C`, which are out of
  scope for this unit. [app/cbl/COSGN00C.cbl:230-240]
  ▲ anomaly-candidate (S2, cross-unit): `CDEMO-USER-TYPE` is copied
  verbatim from the KSDS into the commarea; a client of a later screen
  could in principle overwrite it in the same commarea before the next
  `XCTL`/`RETURN` round-trip, and this unit provides no signature or
  re-read to detect that. [app/cbl/COSGN00C.cbl:227]

Candidate list for the interpret phase (already inline above):
S1 (seed password, `app/jcl/DUSRSECJ.jcl:35-44`), S1/S2 (plaintext,
unhashed `SEC-USR-PWD` compared verbatim, `app/cbl/COSGN00C.cbl:223`),
S2 (commarea-trusted role, `app/cbl/COSGN00C.cbl:227`), D3
(`CCDA-THANK-YOU` dead, `app/cpy/COTTL01Y.cpy:23-24`), D4/D7 (8-char
fixed credential cap, `app/bms/COSGN00.bms:178`, `app/cpy/CSUSR01Y.cpy:21`),
D7 (`RECEIVE` RESP untested, `app/cbl/COSGN00C.cbl:110-115`), D7
(`SEC-USR-TYPE` fall-through, `app/cbl/COSGN00C.cbl:230-240`), D8
(double `CICS RETURN` on F3, `app/cbl/COSGN00C.cbl:88-102`,
`app/cbl/COSGN00C.cbl:164-172`), D8 (`CDEMO-TO-*` never set,
`app/cpy/COCOM01Y.cpy:23-24`, `app/cbl/COSGN00C.cbl:224-228`), D8
(`WS-LK-COMMAREA` never used, `app/cbl/COSGN00C.cbl:65-67`).
