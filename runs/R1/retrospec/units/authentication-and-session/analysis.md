# Unit `authentication-and-session` — analysis

Packet `authentication-and-session.p1` (the unit's only packet). All nine
packet files were read END TO END; no `▲ partial read`, no `▲ windowed read`.

Unit purpose (from `retrospec/ledger/units.json`): "Sign-on, credential check
and the shared CICS session/commarea context."

This unit is **ONLINE** (CICS command-level COBOL + BMS + pseudo-conversational
commarea), not batch. The one batch artifact is `app/jcl/DUSRSECJ.jcl`, which
defines and seeds the security file the online program reads.

---

## 1. `COSGN00C` — the sign-on program

### 1.1 Identity and constants

`●` Program id `COSGN00C`, author `AWS`, described in its own banner as
"Signon Screen for the CardDemo Application", type "CICS COBOL Program"
[app/cbl/COSGN00C.cbl:2-5], [app/cbl/COSGN00C.cbl:22-24].

`●` It hard-codes four constants in WORKING-STORAGE
[app/cbl/COSGN00C.cbl:35-46]:

| Name | Declaration | Value |
|---|---|---|
| `WS-PGMNAME` | `PIC X(08)` | `'COSGN00C'` |
| `WS-TRANID` | `PIC X(04)` | `'CC00'` |
| `WS-USRSEC-FILE` | `PIC X(08)` | `'USRSEC  '` (two trailing spaces) |
| `WS-ERR-FLG` | `PIC X(01)` | `'N'`, with `88 ERR-FLG-ON VALUE 'Y'` / `88 ERR-FLG-OFF VALUE 'N'` |

`●` `WS-USER-ID PIC X(08)` and `WS-USER-PWD PIC X(08)` hold the submitted
credentials; neither carries a `VALUE` clause [app/cbl/COSGN00C.cbl:45-46].

`●` `CC00` is therefore the transaction id under which the sign-on screen
re-drives itself [app/cbl/COSGN00C.cbl:37], [app/cbl/COSGN00C.cbl:98-102].

### 1.2 Copybooks pulled in

`●` `COPY COCOM01Y` (the shared commarea) is coded in **WORKING-STORAGE**, not
in the LINKAGE SECTION [app/cbl/COSGN00C.cbl:48]. This single fact drives
section 1.7 below.
`●` Also copied: `COSGN00` (the BMS symbolic map) [app/cbl/COSGN00C.cbl:50],
`COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `CSUSR01Y` [app/cbl/COSGN00C.cbl:52-55],
and the CICS-supplied `DFHAID` and `DFHBMSCA` [app/cbl/COSGN00C.cbl:57-58].
`DFHATTR` is commented out [app/cbl/COSGN00C.cbl:59].

### 1.3 Entry point and the pseudo-conversational loop

`●` `MAIN-PARA` is the single entry point; there is no `USING` phrase on
`PROCEDURE DIVISION` [app/cbl/COSGN00C.cbl:72-73].

Step by step [app/cbl/COSGN00C.cbl:75-96]:

1. `SET ERR-FLG-OFF TO TRUE` — the error flag is reset at every entry
   [app/cbl/COSGN00C.cbl:75].
2. `MOVE SPACES TO WS-MESSAGE ERRMSGO OF COSGN0AO` — clears the message line
   [app/cbl/COSGN00C.cbl:77-78].
3. `IF EIBCALEN = 0` → **first entry**: `MOVE LOW-VALUES TO COSGN0AO`,
   `MOVE -1 TO USERIDL OF COSGN0AI` (cursor to the User ID field), then
   `PERFORM SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:80-83].
   `▲ anomaly-candidate: dead store on the first-entry path. The
   MOVE SPACES TO ... ERRMSGO OF COSGN0AO of step 2
   [app/cbl/COSGN00C.cbl:77-78] is unconditionally overwritten three statements
   later by MOVE LOW-VALUES TO COSGN0AO [app/cbl/COSGN00C.cbl:81] whenever
   EIBCALEN = 0 [app/cbl/COSGN00C.cbl:80] — the whole 01-level output view,
   ERRMSGO included, is reset to low-values. Consequence nil, because ERRMSGO is
   re-filled from WS-MESSAGE before every SEND [app/cbl/COSGN00C.cbl:149]; it is
   recorded on the same basis as the inert WS-ERR-FLG asymmetry
   [app/cbl/COSGN00C.cbl:242-244].`
4. `ELSE` → **re-entry**: `EVALUATE EIBAID` [app/cbl/COSGN00C.cbl:84-95]:
   - `WHEN DFHENTER` → `PERFORM PROCESS-ENTER-KEY` [app/cbl/COSGN00C.cbl:86-87].
   - `WHEN DFHPF3` → `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE` then
     `PERFORM SEND-PLAIN-TEXT` [app/cbl/COSGN00C.cbl:88-90].
   - `WHEN OTHER` → error flag `'Y'`, `CCDA-MSG-INVALID-KEY` into the message,
     re-send the sign-on screen [app/cbl/COSGN00C.cbl:91-94].
5. Fall through to
   `EXEC CICS RETURN TRANSID (WS-TRANID) COMMAREA (CARDDEMO-COMMAREA)
   LENGTH(LENGTH OF CARDDEMO-COMMAREA) END-EXEC`
   [app/cbl/COSGN00C.cbl:98-102] — the pseudo-conversational hand-back: the
   terminal is freed, `CC00` is armed as the next transaction, and the
   commarea is handed forward.

`●` **The first-entry test is `EIBCALEN = 0` only** — the length of the
incoming commarea. No eye-catcher, no version field, no signature is checked
[app/cbl/COSGN00C.cbl:80].

`●` `SEND-PLAIN-TEXT` issues `EXEC CICS SEND TEXT FROM(WS-MESSAGE)
LENGTH(LENGTH OF WS-MESSAGE) ERASE FREEKB` followed by a **bare**
`EXEC CICS RETURN` with no `TRANSID` and no `COMMAREA`
[app/cbl/COSGN00C.cbl:162-172] — this ends the pseudo-conversation entirely
(F3 = exit). Because it returns from inside a `PERFORM`, the `RETURN TRANSID`
at [app/cbl/COSGN00C.cbl:98-102] is never reached on that path.

### 1.4 `PROCESS-ENTER-KEY` — input capture and presence checks

`●` [app/cbl/COSGN00C.cbl:108-140]:

1. `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP(WS-RESP-CD)
   RESP2(WS-REAS-CD) END-EXEC` [app/cbl/COSGN00C.cbl:110-115].
   `▲ anomaly-candidate: RESP/RESP2 are captured on the RECEIVE and then never
   tested — the next statement is an EVALUATE on field content, so a MAPFAIL
   or any non-zero response is silently ignored and the program proceeds to
   read whatever the map area happens to contain
   [app/cbl/COSGN00C.cbl:110-117].`
   `●` **Qualifier — every named field of the map carries `FSET`.** All eleven:
   `TRNNAME` [app/bms/COSGN00.bms:34], `TITLE01` [app/bms/COSGN00.bms:38],
   `CURDATE` [app/bms/COSGN00.bms:47], `PGMNAME` [app/bms/COSGN00.bms:57],
   `TITLE02` [app/bms/COSGN00.bms:61], `CURTIME` [app/bms/COSGN00.bms:70],
   `APPLID` [app/bms/COSGN00.bms:80], `SYSID` [app/bms/COSGN00.bms:89],
   `USERID` [app/bms/COSGN00.bms:156], `PASSWD` [app/bms/COSGN00.bms:175],
   `ERRMSG` [app/bms/COSGN00.bms:197].
   `◐` On the standard 3270 rule that a set modified-data tag puts the field in
   the inbound data stream, the stream that follows any `SEND MAP … ERASE` of
   this map [app/cbl/COSGN00C.cbl:151-157] is never empty, so `MAPFAIL` cannot
   arise on the path the program actually drives: every `RECEIVE`
   [app/cbl/COSGN00C.cbl:110-115] reached through `WHEN DFHENTER`
   [app/cbl/COSGN00C.cbl:86-87] follows a `SEND` of the same map. The untested
   RESP therefore does NOT mean "the program routinely reads a stale map area";
   its real residual is (a) a `RECEIVE` on a task whose terminal does not hold
   this map, and (b) every non-MAPFAIL condition (INVREQ, LENGERR, …), which
   with `RESP` present is suppressed rather than abended
   [app/cbl/COSGN00C.cbl:113-114].
2. `EVALUATE TRUE` [app/cbl/COSGN00C.cbl:117-130]:
   - `WHEN USERIDI OF COSGN0AI = SPACES OR LOW-VALUES` → flag `'Y'`, message
     `'Please enter User ID ...'`, cursor to `USERIDL`, re-send
     [app/cbl/COSGN00C.cbl:118-122].
   - `WHEN PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES` → flag `'Y'`, message
     `'Please enter Password ...'`, cursor to `PASSWDL`, re-send
     [app/cbl/COSGN00C.cbl:123-127].
   - `WHEN OTHER CONTINUE` [app/cbl/COSGN00C.cbl:128-129].
   `◐` Both tests are COBOL abbreviated combined relations, i.e.
   `USERIDI = SPACES OR USERIDI = LOW-VALUES`; both alternatives are coded
   because a 3270 input field can come back either space-padded or
   null-filled [app/cbl/COSGN00C.cbl:118], [app/cbl/COSGN00C.cbl:123].
3. **Unconditionally**, whether or not an error was just raised:
   `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID
   CDEMO-USER-ID` [app/cbl/COSGN00C.cbl:132-134] and
   `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD`
   [app/cbl/COSGN00C.cbl:135-136].
4. `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE END-IF`
   [app/cbl/COSGN00C.cbl:138-140].

`●` **Both the user id and the password are folded to upper case before use**
[app/cbl/COSGN00C.cbl:132-136]. The stored values are NOT folded
[app/cbl/COSGN00C.cbl:223], so the effective credential alphabet is
upper-case-only: a stored password containing a lower-case letter can never be
matched.

`●` `CDEMO-USER-ID` — a commarea field — receives the **claimed, not yet
verified** user id at [app/cbl/COSGN00C.cbl:134], i.e. before the security
file is read. It is re-moved after a successful compare
[app/cbl/COSGN00C.cbl:226], but on every failure path the commarea returned at
[app/cbl/COSGN00C.cbl:98-102] already carries the attempted id.
`▲ anomaly-candidate: an identity field of the session context is populated
from unvalidated screen input [app/cbl/COSGN00C.cbl:132-134].`

### 1.5 `READ-USER-SEC-FILE` — the credential check

`●` The only file access in the unit [app/cbl/COSGN00C.cbl:209-219]:

```
EXEC CICS READ
     DATASET   (WS-USRSEC-FILE)
     INTO      (SEC-USER-DATA)
     LENGTH    (LENGTH OF SEC-USER-DATA)
     RIDFLD    (WS-USER-ID)
     KEYLENGTH (LENGTH OF WS-USER-ID)
     RESP      (WS-RESP-CD)
     RESP2     (WS-REAS-CD)
END-EXEC.
```

`●` Direct keyed read: the record key is the 8-byte upper-cased user id
(`KEYLENGTH (LENGTH OF WS-USER-ID)` = 8), against the CICS file named
`USRSEC  ` [app/cbl/COSGN00C.cbl:211-219], [app/cbl/COSGN00C.cbl:39]. There is
no `EQUAL`/`GTEQ`, no `UPDATE`, no browse.
`●` The record lands in `SEC-USER-DATA`, the 80-byte security record
[app/cpy/CSUSR01Y.cpy:17-23].

`●` The response is dispatched by `EVALUATE WS-RESP-CD`
[app/cbl/COSGN00C.cbl:221-257] — the **only** `EXEC CICS` response in the
program that is actually tested.

#### Step-by-step algorithm, with the exact comparison

1. `WHEN 0` (record found) [app/cbl/COSGN00C.cbl:222].
2. **The credential comparison is a single statement:**
   `IF SEC-USR-PWD = WS-USER-PWD` [app/cbl/COSGN00C.cbl:223].
   - `●` Both operands are `PIC X(08)` — `SEC-USR-PWD`
     [app/cpy/CSUSR01Y.cpy:21] and `WS-USER-PWD` [app/cbl/COSGN00C.cbl:46].
     Equal length, so this is a plain byte-for-byte alphanumeric equality over
     all 8 positions; no length-mismatch padding rule is engaged, no reference
     modification, no `INSPECT`, no trimming of trailing blanks on either side.
   - `●` The comparison is on the **full 8-byte field** — a stored password
     shorter than 8 characters only matches if the submitted value carries the
     same filler bytes in the remaining positions.
   - `●` The comparison is on **clear text on both sides**: no hash, no
     encryption, no `EXEC CICS` security call and no external verifier appears
     anywhere in the program [app/cbl/COSGN00C.cbl:72-257]; the file's password
     field is a plain `PIC X(08)` [app/cpy/CSUSR01Y.cpy:21] seeded with
     readable literals [app/jcl/DUSRSECJ.jcl:35-44].
   - `●` **Case sensitivity is asymmetric**: the submitted side was upper-cased
     at [app/cbl/COSGN00C.cbl:135-136]; the stored side is used raw. The check
     is therefore case-INSENSITIVE with respect to what the operator types, and
     simultaneously unable to match any stored password that is not already
     upper case.
   - `●` **For `PASSWD` the residual filler is neither spaces nor nulls — it is
     underscores.** The field is sent pre-filled with `INITIAL='________'`
     [app/bms/COSGN00.bms:180] and carries `FSET` [app/bms/COSGN00.bms:175], so
     the map reaches the terminal with eight underscores in it and its
     modified-data tag already set.
     `◐` On the standard 3270 rule that typing overwrites only the positions the
     operator passes over, a partly-typed password comes back as the typed
     characters followed by the remaining `INITIAL` underscores (or, after an
     ERASE-EOF, by nulls) — BMS supplies no trailing spaces of its own. Per
     GAP-1 below, on an error resend those trailing positions can instead hold
     the previous attempt's characters [app/cpy-bms/COSGN00.CPY:85],
     [app/cbl/COSGN00C.cbl:151-157].
   - `◐` **Hard functional constraint that follows.** The compare
     [app/cbl/COSGN00C.cbl:223] is a full 8-byte equality (see the two `●`
     points above), so **a stored password shorter than 8 characters cannot be
     authenticated from a fresh map by typing only its characters**: the
     trailing underscores make the comparison unequal to the space-padded stored
     value. The only way to match one would be for the operator to key the
     trailing spaces explicitly so that all eight positions are overwritten —
     nothing on the screen says so [app/bms/COSGN00.bms:185-189]. The constraint
     never bites on the seeded data only because `PASSWORD` is exactly 8
     characters [app/jcl/DUSRSECJ.jcl:35-44]. Raised as an open question.
   - `●` **The user id is asymmetric to this**: `USERID` has no `INITIAL`
     [app/bms/COSGN00.bms:156-160], so nothing pre-fills it and the underscore
     reasoning does not apply. For that field the classic spaces-vs-nulls
     question is the right one, and the program's own `= SPACES OR LOW-VALUES`
     tests show both are expected [app/cbl/COSGN00C.cbl:118],
     [app/cbl/COSGN00C.cbl:123]. `◐` A null-padded submission would compare
     unequal to a space-padded stored value on the READ key
     [app/cbl/COSGN00C.cbl:215].

   **Worked example (security decision).** Seeded record `ADMIN001`:
   `SEC-USR-PWD` = `'PASSWORD'` (positions 49-56 of the 80-byte record)
   [app/jcl/DUSRSECJ.jcl:35]. Operator types `admin001` / `password`.
   `FUNCTION UPPER-CASE` yields `WS-USER-ID = 'ADMIN001'` and
   `WS-USER-PWD = 'PASSWORD'` [app/cbl/COSGN00C.cbl:132-136]. The keyed READ on
   `'ADMIN001'` returns RESP 0 [app/cbl/COSGN00C.cbl:211-222];
   `'PASSWORD' = 'PASSWORD'` is true [app/cbl/COSGN00C.cbl:223];
   `SEC-USR-TYPE` = `'A'` [app/jcl/DUSRSECJ.jcl:35] sets
   `CDEMO-USER-TYPE = 'A'` [app/cbl/COSGN00C.cbl:227], `CDEMO-USRTYP-ADMIN` is
   true [app/cpy/COCOM01Y.cpy:27] and control goes to `COADM01C`
   [app/cbl/COSGN00C.cbl:230-234]. Typing the same in mixed case, e.g.
   `Password`, reaches exactly the same outcome — the fold makes it
   indistinguishable.

3. **On match** — the session is established by five MOVEs into the commarea
   [app/cbl/COSGN00C.cbl:224-228]:
   - `MOVE WS-TRANID TO CDEMO-FROM-TRANID` → `'CC00'`
   - `MOVE WS-PGMNAME TO CDEMO-FROM-PROGRAM` → `'COSGN00C'`
   - `MOVE WS-USER-ID TO CDEMO-USER-ID`
   - `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`
   - `MOVE ZEROS TO CDEMO-PGM-CONTEXT`

   `●` `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM` and every field of
   `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO`,
   `CDEMO-MORE-INFO` [app/cpy/COCOM01Y.cpy:23-24], [app/cpy/COCOM01Y.cpy:32-44]
   are **never set by this program** — they leave sign-on holding whatever the
   WORKING-STORAGE initial state is, since `COCOM01Y` declares no `VALUE`
   clause on any field [app/cpy/COCOM01Y.cpy:19-44].
4. **Authorisation branch** [app/cbl/COSGN00C.cbl:230-240]:
   `IF CDEMO-USRTYP-ADMIN` → `EXEC CICS XCTL PROGRAM ('COADM01C')
   COMMAREA(CARDDEMO-COMMAREA)`; `ELSE` → `EXEC CICS XCTL PROGRAM ('COMEN01C')
   COMMAREA(CARDDEMO-COMMAREA)`.
   `●` The discriminator is the level-88 `CDEMO-USRTYP-ADMIN VALUE 'A'`
   [app/cpy/COCOM01Y.cpy:27]. The sibling `CDEMO-USRTYP-USER VALUE 'U'`
   [app/cpy/COCOM01Y.cpy:28] is **declared but never referenced** in this
   program.
   `▲ anomaly-candidate: the branch is binary on 'A' — any other SEC-USR-TYPE
   byte (including spaces, low-values or an unknown code) falls into the ELSE
   and is granted the regular user menu rather than being rejected
   [app/cbl/COSGN00C.cbl:230-240], [app/cpy/COCOM01Y.cpy:26-28].`
   `●` Neither `XCTL` carries `RESP`/`RESP2` [app/cbl/COSGN00C.cbl:231-234],
   [app/cbl/COSGN00C.cbl:236-239].
5. **On mismatch** [app/cbl/COSGN00C.cbl:241-246]:
   `MOVE 'Wrong Password. Try again ...' TO WS-MESSAGE`,
   `MOVE -1 TO PASSWDL OF COSGN0AI`, `PERFORM SEND-SIGNON-SCREEN`.
   `▲ anomaly-candidate: this is the ONLY error branch in the program that does
   NOT set WS-ERR-FLG to 'Y' — compare [app/cbl/COSGN00C.cbl:242-244] with
   [app/cbl/COSGN00C.cbl:248-250] and [app/cbl/COSGN00C.cbl:253-255]. It is
   inert today because nothing reads the flag after this point, but it is an
   inconsistency waiting to become load-bearing.`
6. `WHEN 13` (record not found) [app/cbl/COSGN00C.cbl:247-251]: flag `'Y'`,
   `MOVE 'User not found. Try again ...' TO WS-MESSAGE`, cursor to `USERIDL`,
   re-send.
   `◐` `13` is the numeric value of `DFHRESP(NOTFND)`; it is coded as a bare
   numeric literal rather than via `DFHRESP` [app/cbl/COSGN00C.cbl:247].
7. `WHEN OTHER` [app/cbl/COSGN00C.cbl:252-256]: flag `'Y'`,
   `MOVE 'Unable to verify the User ...' TO WS-MESSAGE`, cursor to `USERIDL`,
   re-send. Every other CICS condition (FILENOTFOUND, NOTOPEN, IOERR, LENGERR,
   DISABLED, …) collapses into this one message; `WS-REAS-CD` (RESP2) is
   captured [app/cbl/COSGN00C.cbl:218] and never used anywhere.

#### Security findings on this path

- `●` **Passwords are stored and compared in clear text.**
  [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223],
  [app/jcl/DUSRSECJ.jcl:35-44].
- `●` **The error messages are a user-enumeration oracle**: an unknown user
  yields `'User not found. Try again ...'` [app/cbl/COSGN00C.cbl:249] while a
  known user with a bad password yields `'Wrong Password. Try again ...'`
  [app/cbl/COSGN00C.cbl:242]. The two outcomes are distinguishable from the
  screen alone.
- `●` **There is no attempt counter, no lockout, no back-off delay and no audit
  trail.** The program was read end to end [app/cbl/COSGN00C.cbl:22-257]: it
  contains no counter field [app/cbl/COSGN00C.cbl:35-46], no
  `EXEC CICS WRITEQ`, no `EXEC CICS DELAY`, no journal write, and no update of
  the security record (the READ has no `UPDATE` option
  [app/cbl/COSGN00C.cbl:211-219]). A failed attempt leaves no persistent trace
  of any kind.
- `●` **Failures are not rate-limited by design either**: each failed attempt
  simply re-sends the map and re-arms `CC00` [app/cbl/COSGN00C.cbl:98-102].
- `●` **No CICS security service is invoked** — no `EXEC CICS VERIFY PASSWORD`,
  no `SIGNON`, no `QUERY SECURITY`, no external security manager call appears
  in the program [app/cbl/COSGN00C.cbl:72-257]. Authentication is entirely
  application-implemented against a VSAM file.
- `●` **The password is never written to the commarea.** The commarea holds no
  password field at all [app/cpy/COCOM01Y.cpy:19-44].
- `●` **`PASSWDO` is never a MOVE target** anywhere in the program
  [app/cpy-bms/COSGN00.CPY:146]; the only map output fields the program writes
  are `ERRMSGO` [app/cbl/COSGN00C.cbl:78], [app/cbl/COSGN00C.cbl:149],
  `TITLE01O`, `TITLE02O`, `TRNNAMEO`, `PGMNAMEO`
  [app/cbl/COSGN00C.cbl:181-184], `CURDATEO` [app/cbl/COSGN00C.cbl:190],
  `CURTIMEO` [app/cbl/COSGN00C.cbl:196], `APPLIDO` and `SYSIDO`
  [app/cbl/COSGN00C.cbl:198-204].
- `●` **That does not keep the submitted password out of the outbound map,
  because the two views are one storage area.**
  `01 COSGN0AO REDEFINES COSGN0AI` [app/cpy-bms/COSGN00.CPY:85], and the
  per-field prologue is the same width on both views: on the input side
  `…L COMP PIC S9(4)` (2 bytes) + `…F PICTURE X` (1, with a zero-width
  `FILLER REDEFINES`) + `FILLER PICTURE X(4)`
  [app/cpy-bms/COSGN00.CPY:73-77], against `FILLER PICTURE X(3)` + `…C` + `…P` +
  `…H` + `…V` on the output side [app/cpy-bms/COSGN00.CPY:141-145] — 7 bytes
  either way. `PASSWDO` [app/cpy-bms/COSGN00.CPY:146] therefore occupies exactly
  the bytes the `RECEIVE` fills as `PASSWDI` [app/cpy-bms/COSGN00.CPY:78],
  [app/cbl/COSGN00C.cbl:110-115], and `USERIDO` [app/cpy-bms/COSGN00.CPY:140]
  likewise overlays `USERIDI` [app/cpy-bms/COSGN00.CPY:72].
- `●` **Every error path re-sends that whole area unfiltered.**
  `SEND-SIGNON-SCREEN` issues `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00')
  FROM(COSGN0AO) ERASE CURSOR` with **no `MAPONLY` and no `DATAONLY`**
  [app/cbl/COSGN00C.cbl:151-157], and on a re-entry nothing clears the area
  beforehand: `MOVE LOW-VALUES TO COSGN0AO` runs only when `EIBCALEN = 0`
  [app/cbl/COSGN00C.cbl:80-81], while the re-entry path clears `ERRMSGO` alone
  [app/cbl/COSGN00C.cbl:77-78]. The five resend sites reached AFTER the
  `RECEIVE` has filled the area are [app/cbl/COSGN00C.cbl:122],
  [app/cbl/COSGN00C.cbl:127], [app/cbl/COSGN00C.cbl:245],
  [app/cbl/COSGN00C.cbl:251] and [app/cbl/COSGN00C.cbl:256]; the other two
  [app/cbl/COSGN00C.cbl:83], [app/cbl/COSGN00C.cbl:94] are reached without a
  `RECEIVE`, so no submitted credential is in the area on those.
- `◐` **What the device does with it.** On the standard BMS/3270 rule that an
  output field holding data (not low-values) is written into the outbound data
  stream, the clear-text password just submitted is re-transmitted to the
  terminal at row 20 column 43 [app/bms/COSGN00.bms:179] on every failed
  attempt, and the user id at row 19 column 43 [app/bms/COSGN00.bms:160]. The
  password is not made *visible* — `PASSWD` is `DRK`, non-display
  [app/bms/COSGN00.bms:175] — but "not displayed" and "not transmitted" are
  different properties, and only the first is true here. Raised as an open
  question.
  `▲ anomaly-candidate: the clear-text password is carried back down to the
  terminal on every error resend as a pure side effect of the symbolic map's
  REDEFINES, with no statement in the program expressing that intent
  [app/cpy-bms/COSGN00.CPY:85], [app/cbl/COSGN00C.cbl:151-157],
  [app/bms/COSGN00.bms:175].`
- `●` **There is no `DISPLAY` statement and no trace field** in the program —
  the clear-text password lives only in `WS-USER-PWD`
  [app/cbl/COSGN00C.cbl:46] for the duration of one task.

### 1.6 `SEND-SIGNON-SCREEN` and `POPULATE-HEADER-INFO`

`●` `SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:145-157]: performs
`POPULATE-HEADER-INFO`, moves `WS-MESSAGE` into `ERRMSGO OF COSGN0AO`, then
`EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR
END-EXEC`. `CURSOR` with no value honours the `-1` planted in the relevant
length field; `ERASE` clears the screen. No `RESP`/`RESP2`
[app/cbl/COSGN00C.cbl:151-157].

`●` `POPULATE-HEADER-INFO` [app/cbl/COSGN00C.cbl:177-204]:
`MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA` [app/cbl/COSGN00C.cbl:179] —
`WS-CURDATE-DATA` is the date+time group of `CSDAT01Y`
[app/cpy/CSDAT01Y.cpy:18-29], so the 21-character `CURRENT-DATE` result is
truncated after the millisecond field and the GMT offset is discarded. The
header is then assembled as `WS-CURDATE-MM-DD-YY` = `mm/dd/yy` from month, day
and `WS-CURDATE-YEAR(3:2)` (the last two digits of the year)
[app/cbl/COSGN00C.cbl:186-190], [app/cpy/CSDAT01Y.cpy:30-35], and
`WS-CURTIME-HH-MM-SS` = `hh:mm:ss` [app/cbl/COSGN00C.cbl:192-196],
[app/cpy/CSDAT01Y.cpy:36-41].
`▲ anomaly-candidate: the on-screen date is a two-digit year derived by
reference modification from a four-digit source [app/cbl/COSGN00C.cbl:188].`
`●` Titles come from `CCDA-TITLE01` / `CCDA-TITLE02`
[app/cpy/COTTL01Y.cpy:18-22]; the exit message from `CCDA-MSG-THANK-YOU`
[app/cpy/CSMSG01Y.cpy:18-19] and the invalid-key message from
`CCDA-MSG-INVALID-KEY` [app/cpy/CSMSG01Y.cpy:20-21].
`▲ anomaly-candidate: two different "thank you" literals exist —
CCDA-THANK-YOU 'Thank you for using CCDA application... '
[app/cpy/COTTL01Y.cpy:23-24] is declared but never used, while the program uses
CCDA-MSG-THANK-YOU 'Thank you for using CardDemo application...      '
[app/cpy/CSMSG01Y.cpy:18-19], [app/cbl/COSGN00C.cbl:89].`
`▲ anomaly-candidate: CCDA-TITLE02 has a commented-out alternative value
'  Credit Card Demo Application (CCDA)   ' sitting directly above the live one
[app/cpy/COTTL01Y.cpy:20-22].`
`●` Two `EXEC CICS ASSIGN` commands write the region identity straight into the
map output fields — `APPLID(APPLIDO OF COSGN0AO)` and
`SYSID(SYSIDO OF COSGN0AO)`, neither with `RESP`
[app/cbl/COSGN00C.cbl:198-204]. The CICS APPLID and SYSID are therefore
displayed on the unauthenticated sign-on screen [app/bms/COSGN00.bms:80-93].

### 1.7 The commarea contract — what is actually carried

`●` `CARDDEMO-COMMAREA` is declared in **WORKING-STORAGE** via
`COPY COCOM01Y` [app/cbl/COSGN00C.cbl:48]. The LINKAGE SECTION declares a
separate, untyped `DFHCOMMAREA` as
`05 LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`
[app/cbl/COSGN00C.cbl:64-67].

`●` **Neither `DFHCOMMAREA` nor `LK-COMMAREA` is referenced anywhere in the
PROCEDURE DIVISION.** The two names occur only in their own declaration
[app/cbl/COSGN00C.cbl:65-67]; the whole procedure division
[app/cbl/COSGN00C.cbl:72-257] never moves from them, never redefines onto them
and never sets an address over them. Consequences:

1. `●` **The inbound commarea's CONTENT is never read.** Only its LENGTH is
   consulted, at [app/cbl/COSGN00C.cbl:80]. A re-entry with a forged, truncated
   or garbage commarea of any length >= 1 is treated identically to a
   legitimate re-entry: `EVALUATE EIBAID` runs and, on ENTER, a fresh credential
   check is performed from the screen [app/cbl/COSGN00C.cbl:84-96]. Nothing
   from the inbound commarea can influence the authentication decision, because
   nothing from it is read.
2. `●` **The commarea the program hands forward is its own WORKING-STORAGE
   copy**, not the one it received [app/cbl/COSGN00C.cbl:100-101],
   [app/cbl/COSGN00C.cbl:233], [app/cbl/COSGN00C.cbl:238]. `◐` Since CICS
   re-initialises WORKING-STORAGE on every task, every `CC00` turn starts from
   the program's initial PROGRAM state, so no session state survives a failed
   attempt **in program storage**.
   `●` **The commarea is not the only carrier between two turns, and the
   submitted user id DOES survive a failed attempt.** The route is the map area,
   not the commarea: the `RECEIVE` fills `USERIDI`
   [app/cbl/COSGN00C.cbl:110-115], [app/cpy-bms/COSGN00.CPY:72]; the same bytes
   are `USERIDO` because `COSGN0AO REDEFINES COSGN0AI`
   [app/cpy-bms/COSGN00.CPY:85], [app/cpy-bms/COSGN00.CPY:140]; the error resend
   transmits them because it sends `FROM(COSGN0AO)` with no `DATAONLY`/`MAPONLY`
   and nothing cleared the area on a re-entry [app/cbl/COSGN00C.cbl:151-157],
   [app/cbl/COSGN00C.cbl:77-81]; and `USERID` carries `FSET`
   [app/bms/COSGN00.bms:156].
   `◐` On the standard 3270 rule that a field with its modified-data tag set is
   returned on the next AID, the id is therefore back in `USERIDI` on the next
   `RECEIVE` without the operator retyping it — this is *the* mechanism behind
   the ordinary retry experience, and the device buffer, not the commarea, is
   what holds that state. The password travels the same road; see §1.5.
3. `●` `COCOM01Y` declares **no `VALUE` clause on any field**
   [app/cpy/COCOM01Y.cpy:19-44]. The fields this program does not set —
   `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM`, the customer, account, card and
   "more info" groups — are therefore passed downstream in their
   compiler-determined initial state.
   `▲ anomaly-candidate: CDEMO-CUST-ID PIC 9(09), CDEMO-ACCT-ID PIC 9(11) and
   CDEMO-CARD-NUM PIC 9(16) are numeric DISPLAY fields handed to the next
   program without ever being initialised by the sign-on program
   [app/cpy/COCOM01Y.cpy:32-41], [app/cbl/COSGN00C.cbl:224-228].`
4. `◐` The commarea handed forward is 160 bytes, summed from the PIC clauses at
   [app/cpy/COCOM01Y.cpy:19-44] (34 general + 84 customer + 12 account + 16 card
   + 14 more-info); the program passes `LENGTH OF CARDDEMO-COMMAREA` rather
   than a literal [app/cbl/COSGN00C.cbl:101].

`●` **Downstream trust.** `CDEMO-USER-ID` and `CDEMO-USER-TYPE` are written
here [app/cbl/COSGN00C.cbl:226-227] and then carried by value into `COADM01C` /
`COMEN01C` [app/cbl/COSGN00C.cbl:233], [app/cbl/COSGN00C.cbl:238]. Nothing in
this unit re-derives them or signs them: the session identity is a plain data
field in a commarea, with no token, no timestamp, no expiry and no integrity
check [app/cpy/COCOM01Y.cpy:19-31].
`○` Whether `COADM01C`, `COMEN01C` or any later screen re-validates
`CDEMO-USER-TYPE`, and whether any of them can be reached by starting their own
transaction directly without passing through `COSGN00C`, cannot be determined
from this packet — those programs are outside it. Raised as open questions.

`▲ anomaly-candidate: CDEMO-PGM-CONTEXT PIC 9(01) has level-88s
CDEMO-PGM-ENTER VALUE 0 and CDEMO-PGM-REENTER VALUE 1
[app/cpy/COCOM01Y.cpy:29-31], but this program sets it with MOVE ZEROS rather
than SET CDEMO-PGM-ENTER TO TRUE [app/cbl/COSGN00C.cbl:228] and never tests it
— the field's own first-entry mechanism is unused, first entry being detected
by EIBCALEN instead [app/cbl/COSGN00C.cbl:80].`

### 1.8 Every `EXEC CICS` command and its response handling

| # | Command | Anchor | `RESP`/`RESP2` |
|---|---|---|---|
| 1 | `RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA) LENGTH(...)` | [app/cbl/COSGN00C.cbl:98-102] | `●` none |
| 2 | `RECEIVE MAP('COSGN0A') MAPSET('COSGN00')` | [app/cbl/COSGN00C.cbl:110-115] | `●` captured into `WS-RESP-CD`/`WS-REAS-CD` and **never tested** |
| 3 | `SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR` | [app/cbl/COSGN00C.cbl:151-157] | `●` none |
| 4 | `SEND TEXT FROM(WS-MESSAGE) LENGTH(...) ERASE FREEKB` | [app/cbl/COSGN00C.cbl:164-169] | `●` none |
| 5 | `RETURN` (bare) | [app/cbl/COSGN00C.cbl:171-172] | `●` none |
| 6 | `ASSIGN APPLID(APPLIDO OF COSGN0AO)` | [app/cbl/COSGN00C.cbl:198-200] | `●` none |
| 7 | `ASSIGN SYSID(SYSIDO OF COSGN0AO)` | [app/cbl/COSGN00C.cbl:202-204] | `●` none |
| 8 | `READ DATASET(WS-USRSEC-FILE) INTO(SEC-USER-DATA) RIDFLD(WS-USER-ID) KEYLENGTH(...)` | [app/cbl/COSGN00C.cbl:211-219] | `●` captured **and tested** at [app/cbl/COSGN00C.cbl:221-257] |
| 9 | `XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)` | [app/cbl/COSGN00C.cbl:231-234] | `●` none |
| 10 | `XCTL PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)` | [app/cbl/COSGN00C.cbl:236-239] | `●` none |

`●` There is **no `EXEC CICS HANDLE CONDITION`, no `HANDLE AID`, no
`HANDLE ABEND`, no `IGNORE CONDITION`** anywhere in the program
[app/cbl/COSGN00C.cbl:72-257].
`◐` With `RESP` present on a command CICS suppresses the abend; with `RESP`
absent and no HANDLE, an adverse condition abends the task. Nine of the ten
commands above fall in the second class.
`▲ anomaly-candidate: 8 of 10 EXEC CICS commands have no response check at all,
and a 9th (the RECEIVE) checks nothing despite capturing the response — only
the security-file READ is genuinely handled [app/cbl/COSGN00C.cbl:110-115],
[app/cbl/COSGN00C.cbl:221].`
`●` There is no `EXEC CICS SYNCPOINT`; the program writes nothing, so it has no
recoverable work [app/cbl/COSGN00C.cbl:72-257].

---

## 2. `CSUSR01Y` — the security record

`●` `01 SEC-USER-DATA` is a flat 80-byte record: `SEC-USR-ID PIC X(08)`,
`SEC-USR-FNAME PIC X(20)`, `SEC-USR-LNAME PIC X(20)`, `SEC-USR-PWD PIC X(08)`,
`SEC-USR-TYPE PIC X(01)`, `SEC-USR-FILLER PIC X(23)`
[app/cpy/CSUSR01Y.cpy:17-23]. 8+20+20+8+1+23 = 80.

`●` The layout carries **no** salt, no hash, no password-changed date, no
expiry, no failed-attempt counter, no lock flag, no last-sign-on stamp and no
enabled/disabled indicator — `SEC-USR-FILLER PIC X(23)`
[app/cpy/CSUSR01Y.cpy:23] is the only spare space. Every account-lifecycle
control a sign-on would need is structurally absent from the record.

`●` `SEC-USR-TYPE PIC X(01)` [app/cpy/CSUSR01Y.cpy:22] carries **no level-88
values of its own**; the only enumeration of its domain is on the commarea
side, `CDEMO-USRTYP-ADMIN VALUE 'A'` / `CDEMO-USRTYP-USER VALUE 'U'`
[app/cpy/COCOM01Y.cpy:26-28]. The authoritative value set is asserted at the
consumer, not at the source.

---

## 3. `COSGN00` BMS mapset and its symbolic map

`●` Mapset `COSGN00`, map `COSGN0A`, 24x80, `MODE=INOUT`, `LANG=COBOL`,
`STORAGE=AUTO`, `TIOAPFX=YES`, `EXTATT=YES`, `CTRL=(ALARM,FREEKB)`
[app/bms/COSGN00.bms:19-28]. The names match the
`MAP('COSGN0A') MAPSET('COSGN00')` used by the program
[app/cbl/COSGN00C.cbl:111-112], [app/cbl/COSGN00C.cbl:152-153].

### 3.1 The password field

`●` `PASSWD DFHMDF ATTRB=(DRK,FSET,UNPROT), COLOR=GREEN, HILIGHT=OFF,
LENGTH=8, POS=(20,43), INITIAL='________'` [app/bms/COSGN00.bms:175-180].

- `●` **`DRK` IS present** — the password field is defined non-display, so the
  typed value is not shown on the terminal [app/bms/COSGN00.bms:175].
- `●` `FSET` is also present: the modified-data tag is pre-set, so the field is
  transmitted on the next AID **whether or not the operator typed in it**
  [app/bms/COSGN00.bms:175].
- `●` The field is sent pre-filled with the literal `'________'` (eight
  underscores) [app/bms/COSGN00.bms:180].
- `◐` Combining the two: on a freshly sent map, pressing ENTER without typing a
  password submits `'________'` as `PASSWDI`. That value is neither `SPACES`
  nor `LOW-VALUES`, so the `'Please enter Password ...'` branch
  [app/cbl/COSGN00C.cbl:123-127] is not taken, and the program instead reports
  `'Wrong Password. Try again ...'` [app/cbl/COSGN00C.cbl:242] for an existing
  user, or `'User not found. Try again ...'` for an unknown one. The inference
  rests on the standard 3270 behaviour of `FSET` + `INITIAL`, not on a statement
  in the source. Raised as an open question.
  `▲ anomaly-candidate: a pre-set MDT plus an INITIAL value on the password
  field makes the program's own "please enter password" validation effectively
  unreachable on a fresh map [app/bms/COSGN00.bms:175-180],
  [app/cbl/COSGN00C.cbl:123-127].`
- `●` A second, **unnamed** field sits nearby:
  `DFHMDF ATTRB=(DRK,UNPROT), LENGTH=1, POS=(20,61), INITIAL=' '`
  [app/bms/COSGN00.bms:190-193]. Being unnamed it has no entry in the symbolic
  map [app/cpy-bms/COSGN00.CPY:73-84] and anything typed into it is discarded.
- `●` `PASSWD` is `LENGTH=8`, matching `PASSWDI PIC X(8)`
  [app/cpy-bms/COSGN00.CPY:78] and `WS-USER-PWD PIC X(08)`
  [app/cbl/COSGN00C.cbl:46]. The screen caption advertises `(8 Char)`
  [app/bms/COSGN00.bms:185-189]. There is no minimum length, no complexity rule
  and no character-class restriction anywhere.

### 3.2 The user id field and the rest of the map

`●` `USERID DFHMDF ATTRB=(FSET,IC,NORM,UNPROT), COLOR=GREEN, HILIGHT=OFF,
LENGTH=8, POS=(19,43)` — normal intensity (the id IS displayed), `IC` puts the
initial cursor here, `FSET` again pre-sets the MDT, and there is no `INITIAL`
[app/bms/COSGN00.bms:156-160]; caption `(8 Char)`
[app/bms/COSGN00.bms:165-169].

`●` `ERRMSG DFHMDF ATTRB=(ASKIP,BRT,FSET), COLOR=RED, LENGTH=78, POS=(23,1)` —
the message line, bright red, 78 columns [app/bms/COSGN00.bms:197-200],
matching `ERRMSGO PIC X(78)` [app/cpy-bms/COSGN00.CPY:152]. `WS-MESSAGE` is
`PIC X(80)` [app/cbl/COSGN00C.cbl:38] and the shared message constants are
`PIC X(50)` [app/cpy/CSMSG01Y.cpy:18-21], so the moves truncate/pad silently
[app/cbl/COSGN00C.cbl:149].

`●` The footer advertises the only two supported keys:
`INITIAL='ENTER=Sign-on  F3=Exit'` [app/bms/COSGN00.bms:201-205]. Every other
AID falls into the `WHEN OTHER` invalid-key branch
[app/cbl/COSGN00C.cbl:91-94].

`●` Header fields `TRNNAME`, `TITLE01`, `CURDATE`, `PGMNAME`, `TITLE02`,
`CURTIME`, `APPLID`, `SYSID` are all protected or ASKIP
[app/bms/COSGN00.bms:34-93]. `APPLID` and `SYSID` are blank/filler in the map
and filled at run time from `EXEC CICS ASSIGN` [app/bms/COSGN00.bms:80-93],
[app/cbl/COSGN00C.cbl:198-204].

`●` The body of the map is decorative ASCII art of a banknote
[app/bms/COSGN00.bms:105-144] plus the strapline "This is a Credit Card Demo
Application for Mainframe Modernization" [app/bms/COSGN00.bms:94-99] — the only
place in the unit that self-describes as a demo.

`●` The generated symbolic map `COSGN0AI` / `COSGN0AO REDEFINES COSGN0AI`
carries eleven named fields, in order `TRNNAME`, `TITLE01`, `CURDATE`,
`PGMNAME`, `TITLE02`, `CURTIME`, `APPLID`, `SYSID`, `USERID`, `PASSWD`,
`ERRMSG` [app/cpy-bms/COSGN00.CPY:17-84], [app/cpy-bms/COSGN00.CPY:85-152], each
with the standard `…L` (length, `COMP PIC S9(4)`), `…F` (flag) / `…A`
(attribute) redefine, a 4-byte FILLER and the `…I` input field; the output
redefine substitutes `…C`, `…P`, `…H`, `…V` extended-attribute bytes and the
`…O` output field. The leading `FILLER PIC X(12)` is the `TIOAPFX=YES` prefix
[app/cpy-bms/COSGN00.CPY:18].

`●` The program plants `-1` in `USERIDL` [app/cbl/COSGN00C.cbl:82],
[app/cbl/COSGN00C.cbl:121], [app/cbl/COSGN00C.cbl:250],
[app/cbl/COSGN00C.cbl:255] or `PASSWDL` [app/cbl/COSGN00C.cbl:126],
[app/cbl/COSGN00C.cbl:244] to steer the cursor, which the `CURSOR` option of the
SEND honours [app/cbl/COSGN00C.cbl:156].
`▲ anomaly-candidate: because COSGN0AO REDEFINES COSGN0AI
[app/cpy-bms/COSGN00.CPY:85], writing -1 into the input length field and then
sending FROM(COSGN0AO) operates on the same storage — the sequence
MOVE LOW-VALUES TO COSGN0AO / MOVE -1 TO USERIDL OF COSGN0AI
[app/cbl/COSGN00C.cbl:81-82] mixes the two views of one area.`

---

## 4. `DUSRSECJ` — defining and loading the security file

`●` Job `DUSRSECJ`, description `'DEF USRSEC FILE'`, `REGION=8M`, `CLASS=A`,
`MSGCLASS=H`, `NOTIFY=&SYSUID` [app/jcl/DUSRSECJ.jcl:1-2]. A pre-delete plus
three steps:

1. `●` `PREDEL EXEC PGM=IEFBR14` with
   `DD01 DD DSN=AWS.M2.CARDDEMO.USRSEC.PS, DISP=(MOD,DELETE,DELETE)`
   [app/jcl/DUSRSECJ.jcl:23-26]. `MOD` creates the dataset if it does not exist
   and both dispositions are `DELETE`, so the step removes the flat file whether
   or not it was there — the standard idiom for making a job re-runnable.
2. `●` `STEP01 EXEC PGM=IEBGENER` copies **in-stream credential data**
   (`SYSUT1 DD *`) into
   `SYSUT2 DD DSN=AWS.M2.CARDDEMO.USRSEC.PS, DISP=(NEW,CATLG,DELETE),
   DCB=(LRECL=80,RECFM=FB,DSORG=PS,BLKSIZE=0), UNIT=SYSAD,
   SPACE=(TRK,(10,5),RLSE)` [app/jcl/DUSRSECJ.jcl:32-49].
3. `●` `STEP02 EXEC PGM=IDCAMS`: `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`,
   then `SET MAXCC = 0` to swallow the "not found" condition code, then
   `DEFINE CLUSTER (NAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS) KEYS(8,0)
   RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192))
   DATA(NAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT))
   INDEX(NAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX))`
   [app/jcl/DUSRSECJ.jcl:58-73].
   `●` `KEYS(8,0)` = 8-byte key at offset 0, i.e. `SEC-USR-ID`
   [app/cpy/CSUSR01Y.cpy:18]; `RECORDSIZE(80,80)` = the fixed 80-byte
   `SEC-USER-DATA` [app/cpy/CSUSR01Y.cpy:17-23] and the `LRECL=80` of the PS
   [app/jcl/DUSRSECJ.jcl:48].
4. `●` `STEP03 EXEC PGM=IDCAMS` with `IN DD …USRSEC.PS,DISP=SHR`,
   `OUT DD …USRSEC.VSAM.KSDS,DISP=SHR` and `REPRO INFILE(IN) OUTFILE(OUT)`
   [app/jcl/DUSRSECJ.jcl:80-88].

`●` **Re-runnability**: the pre-delete idiom [app/jcl/DUSRSECJ.jcl:23-26], the
`DELETE` + `SET MAXCC = 0` + `DEFINE` pair [app/jcl/DUSRSECJ.jcl:62-73] and the
`REUSE` attribute [app/jcl/DUSRSECJ.jcl:67] together mean the job is designed to
be run repeatedly from a clean slate.
`◐` Because STEP02 unconditionally deletes and redefines the cluster, a re-run
DISCARDS any user record added since the previous run — the seeded list is the
whole population after every execution [app/jcl/DUSRSECJ.jcl:62-73],
[app/jcl/DUSRSECJ.jcl:87].
`▲ anomaly-candidate: the job does NOT close/reopen the CICS file around the
delete-and-redefine, so nothing prevents it running while CICS holds USRSEC open
[app/jcl/DUSRSECJ.jcl:58-88], [app/cbl/COSGN00C.cbl:39].`
`▲ anomaly-candidate: no step of the job is conditioned on the previous step's
return code (no COND=, no IF/THEN), so STEP03 REPROs even if the DEFINE failed
[app/jcl/DUSRSECJ.jcl:23-88].`

### 4.1 Seeded credential data — the entire user population

`●` The credentials are seeded **in clear text, in the JCL itself**, as ten
in-stream records [app/jcl/DUSRSECJ.jcl:34-45]. The in-stream lines are 57
characters; `LRECL=80 RECFM=FB` pads the remaining 23 to blanks, which is
exactly `SEC-USR-FILLER PIC X(23)` [app/jcl/DUSRSECJ.jcl:48],
[app/cpy/CSUSR01Y.cpy:23].

Column mapping verified against `CSUSR01Y` on the first record: positions 1-8
`ADMIN001`, 9-28 `MARGARET` + blanks, 29-48 `GOLD` + blanks, 49-56 `PASSWORD`,
57 `A` [app/jcl/DUSRSECJ.jcl:35], [app/cpy/CSUSR01Y.cpy:18-22].

| `SEC-USR-ID` | `SEC-USR-FNAME` | `SEC-USR-LNAME` | `SEC-USR-PWD` | `SEC-USR-TYPE` | Anchor |
|---|---|---|---|---|---|
| `ADMIN001` | `MARGARET` | `GOLD` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:35] |
| `ADMIN002` | `RUSSELL` | `RUSSELL` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:36] |
| `ADMIN003` | `RAYMOND` | `WHITMORE` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:37] |
| `ADMIN004` | `EMMANUEL` | `CASGRAIN` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:38] |
| `ADMIN005` | `GRANVILLE` | `LACHAPELLE` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:39] |
| `USER0001` | `LAWRENCE` | `THOMAS` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:40] |
| `USER0002` | `AJITH` | `KUMAR` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:41] |
| `USER0003` | `LAURITZ` | `ALME` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:42] |
| `USER0004` | `AVERARDO` | `MAZZI` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:43] |
| `USER0005` | `LEE` | `TING` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:44] |

`●` Every seeded account shares the identical password literal `PASSWORD`
[app/jcl/DUSRSECJ.jcl:35-44]. It is upper case, so it survives the
`FUNCTION UPPER-CASE` fold and matches [app/cbl/COSGN00C.cbl:135-136],
[app/cbl/COSGN00C.cbl:223].
`●` The user ids are formulaic: `ADMIN001`-`ADMIN005` and `USER0001`-`USER0005`
[app/jcl/DUSRSECJ.jcl:35-44] — and the sign-on screen confirms which ids exist
through its distinct "User not found" message [app/cbl/COSGN00C.cbl:249].
`●` The `SEC-USR-TYPE` byte is the last significant character of each record and
is the sole basis of the admin/user distinction [app/jcl/DUSRSECJ.jcl:35-44],
[app/cbl/COSGN00C.cbl:227], [app/cbl/COSGN00C.cbl:230].
`▲ anomaly-candidate: credentials live in a source-controlled JCL member in
clear text [app/jcl/DUSRSECJ.jcl:34-45].`
`○` Whether this seeded list is demo data only or the real production population
cannot be determined from the source — raised as an open question.

`●` The datasets defined here are `AWS.M2.CARDDEMO.USRSEC.PS`
[app/jcl/DUSRSECJ.jcl:25] and `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` with components
`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT` / `.IDX`
[app/jcl/DUSRSECJ.jcl:64-73].
`◐` The CICS file name `USRSEC  ` read by `COSGN00C`
[app/cbl/COSGN00C.cbl:39] is inferred to resolve to
`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` by name correspondence and by the matching
80-byte record / 8-byte key geometry [app/jcl/DUSRSECJ.jcl:64-66],
[app/cpy/CSUSR01Y.cpy:17-23]; no FCT or CSD definition is present in this packet
to prove it. Raised as an open question.

---

## 5. Consolidated security findings for the rewrite

Each item is a behaviour of the current system, with its anchor.

1. `●` Passwords stored in clear text in a VSAM record and compared with a plain
   `IF` [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223].
2. `●` Passwords seeded in clear text in a JCL member, identical for all ten
   accounts [app/jcl/DUSRSECJ.jcl:35-44].
3. `●` Distinct failure messages expose whether a user id exists
   [app/cbl/COSGN00C.cbl:242], [app/cbl/COSGN00C.cbl:249].
4. `●` No attempt counter, lockout, delay or audit of failures anywhere in the
   program or the record [app/cbl/COSGN00C.cbl:209-257],
   [app/cpy/CSUSR01Y.cpy:17-23].
5. `●` Authorisation is a single unsigned byte in a commarea, set once and
   carried by value with no integrity protection [app/cpy/COCOM01Y.cpy:26-28],
   [app/cbl/COSGN00C.cbl:227].
6. `●` Any `SEC-USR-TYPE` value other than `'A'` silently yields regular-user
   access rather than a rejection [app/cbl/COSGN00C.cbl:230-240].
7. `●` No external security manager, RACF or CICS security call participates in
   the decision [app/cbl/COSGN00C.cbl:72-257].
8. `●` Input is upper-cased, halving the effective password alphabet and making
   any lower-case stored password permanently unmatchable
   [app/cbl/COSGN00C.cbl:135-136], [app/cbl/COSGN00C.cbl:223].
9. `●` 9 of the 10 `EXEC CICS` commands carry no usable response handling (table
   in section 1.8) [app/cbl/COSGN00C.cbl:110-115],
   [app/cbl/COSGN00C.cbl:231-239].
10. `●` The CICS APPLID and SYSID are rendered on the unauthenticated sign-on
    screen [app/cbl/COSGN00C.cbl:198-204], [app/bms/COSGN00.bms:80-93].
11. `●` The commarea identity field `CDEMO-USER-ID` is populated from raw screen
    input before any verification [app/cbl/COSGN00C.cbl:132-134].
12. `●` (Mitigating) The inbound commarea's content is never read, so a forged
    commarea cannot carry an identity into this program — only its length
    matters [app/cbl/COSGN00C.cbl:64-67], [app/cbl/COSGN00C.cbl:80].
13. `●` (Mitigating, narrowly) The password is never placed in the commarea
    [app/cpy/COCOM01Y.cpy:19-44], never `DISPLAY`ed or traced
    [app/cbl/COSGN00C.cbl:72-257], and never made visible on the screen — the
    `PASSWD` field is `DRK`, non-display [app/bms/COSGN00.bms:175]. It is NOT
    mitigating in the wider sense once claimed: `PASSWDO` is never a MOVE target
    [app/cpy-bms/COSGN00.CPY:146] but occupies the same bytes as `PASSWDI`
    under `01 COSGN0AO REDEFINES COSGN0AI` [app/cpy-bms/COSGN00.CPY:85],
    [app/cpy-bms/COSGN00.CPY:78], and every post-`RECEIVE` error path re-sends
    the area with `FROM(COSGN0AO)` and no `MAPONLY`/`DATAONLY`
    [app/cbl/COSGN00C.cbl:151-157].
14. `◐` Consequently the clear-text password just submitted is re-transmitted to
    the terminal on each failed attempt, non-display but present in the outbound
    data stream and the device buffer [app/bms/COSGN00.bms:179],
    [app/cbl/COSGN00C.cbl:151-157]; the user id travels the same way
    [app/bms/COSGN00.bms:160], [app/cpy-bms/COSGN00.CPY:140], which is also how
    a retry arrives pre-filled (§1.7). The rewrite must decide this explicitly
    rather than inherit it from a copybook redefine.
15. `◐` A stored password shorter than 8 characters cannot be authenticated from
    a fresh map by typing only its characters, because `PASSWD` is pre-filled
    with `INITIAL='________'` [app/bms/COSGN00.bms:180] and the compare is a
    full 8-byte equality [app/cbl/COSGN00C.cbl:223]. Invisible today only
    because every seeded password is exactly 8 characters
    [app/jcl/DUSRSECJ.jcl:35-44] (§1.5).
