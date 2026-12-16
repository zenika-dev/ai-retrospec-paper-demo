# authentication-and-session — analysis

Unit `authentication-and-session`, packet `authentication-and-session.p1` (the unit's only
packet, so these are the full unit artifacts). Every packet file was read in full;
no `▲ windowed read` / `▲ partial read` flag applies.

Role: the sign-on entry program, the user-security credential record, the shared
CardDemo commarea, the sign-on BMS map, its header/title/date/message copybooks, and the
JCL that seeds the user-security file. It authenticates an operator by user-id + password
and hands the authenticated identity (user-id + role + context) to the first menu via the
commarea. This is the identity/security core of the application.

Reading-tiers compliance: both `critical_paths` files (`COSGN00C.cbl`, `CSUSR01Y.cpy`)
were read to the last line; the other packet files were read directly (all are small).
Anchors below point only into this unit's own packet files (provenance).

---

## Module: `COSGN00C.cbl` — CICS sign-on screen program (CRITICAL, read to end)

Role: CICS COBOL program (`PROGRAM-ID. COSGN00C` [app/cbl/COSGN00C.cbl:23]) that
displays the sign-on map, reads the entered user-id/password, verifies them against the
`USRSEC` VSAM KSDS, and — on success — transfers (one-way `XCTL`) to either the admin or
the user menu carrying the authenticated identity in `CARDDEMO-COMMAREA`.

Main algorithm in numbered steps:

1. `MAIN-PARA` resets `ERR-FLG` to OFF (`SET ERR-FLG-OFF TO TRUE`) and blanks
   `WS-MESSAGE` and the `ERRMSGO` map field [app/cbl/COSGN00C.cbl:75-78]. ●
2. First-invocation branch (`EIBCALEN = 0`): `MOVE LOW-VALUES TO COSGN0AO`,
   `MOVE -1 TO USERIDL OF COSGN0AI`, then `PERFORM SEND-SIGNON-SCREEN` to render a blank
   sign-on screen with the cursor on the user-id field
   [app/cbl/COSGN00C.cbl:80-83]. ●
3. Return-key branch (`EIBCALEN ≠ 0`): `EVALUATE EIBAID` selects on the key
   [app/cbl/COSGN00C.cbl:85]:
    - `WHEN DFHENTER` → `PERFORM PROCESS-ENTER-KEY`
      [app/cbl/COSGN00C.cbl:86-87]. ●
    - `WHEN DFHPF3` → `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE; PERFORM SEND-PLAIN-TEXT`
      (sign-off) [app/cbl/COSGN00C.cbl:88-90]. ●
    - `WHEN OTHER` → set `ERR-FLG`, `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`,
      re-send the sign-on screen [app/cbl/COSGN00C.cbl:91-94]. ●
     `▲ anomaly-candidate: D7 silent-fallback — `WHEN OTHER` is a catch-all for any key
     other than ENTER/PF3; it is not itself a defect (it is the intended invalid-key
     handler), recorded for completeness [app/cbl/COSGN00C.cbl:91-94].` ◐
4. After the IF/EVALUATE, the program issues a single `EXEC CICS RETURN` with
   `TRANSID(WS-TRANID)` and `COMMAREA(CARDDEMO-COMMAREA)`
   [app/cbl/COSGN00C.cbl:98-102]. ●
    `▲ anomaly-candidate: D8 dead/contradictory logic — this `RETURN` sits after the
    successful-sign-on path that ends in a one-way `XCTL` (steps below). `XCTL` does not
    return to the calling program, so on a successful sign-on this `RETURN` is never
    executed; it is only reachable on the PF3 / blank / invalid-key paths. (CICS `XCTL`
    semantics are a framework fact, not a source line, hence ◐.)
    [app/cbl/COSGN00C.cbl:98-102 vs 231-239].` ◐

`PROCESS-ENTER-KEY` (the credential core):

1. `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP(WS-RESP-CD) RESP2(WS-REAS-CD)`
   [app/cbl/COSGN00C.cbl:110-115]. ●
2. Input-presence guard `EVALUATE TRUE`:
    - `WHEN USERIDI OF COSGN0AI = SPACES OR LOW-VALUES` → set error, message
      `'Please enter User ID ...'`, `MOVE -1 TO USERIDL OF COSGN0AI` (re-focus),
      re-send screen [app/cbl/COSGN00C.cbl:117-122]. ●
    - `WHEN PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES` → set error, message
      `'Please enter Password ...'`, `MOVE -1 TO PASSWDL OF COSGN0AI`, re-send screen
      [app/cbl/COSGN00C.cbl:123-127]. ●
    - `WHEN OTHER CONTINUE` [app/cbl/COSGN00C.cbl:128-129]. ●
3. Canonicalisation + identity capture:
    - `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID CDEMO-USER-ID`
      [app/cbl/COSGN00C.cbl:132-134]. ●
    - `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD`
      [app/cbl/COSGN00C.cbl:135-136]. ●
    `▲ anomaly-candidate: S1 plaintext secret — the credential is upper-cased verbatim and
    kept in `WS-USER-PWD` (PIC X(08)) for a direct string comparison; no hashing, no
    digest, no salt of any kind [app/cbl/COSGN00C.cbl:135-136, 46].` ●
4. `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE END-IF`
   [app/cbl/COSGN00C.cbl:138-140]. ●

`READ-USER-SEC-FILE` (credential verification + role dispatch):

1. `EXEC CICS READ DATASET(WS-USRSEC-FILE) INTO(SEC-USER-DATA)
   LENGTH(LENGTH OF SEC-USER-DATA) RIDFLD(WS-USER-ID) KEYLENGTH(LENGTH OF WS-USER-ID)
   RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` [app/cbl/COSGN00C.cbl:211-219]. ●
   - The logical CICS file name is the constant `WS-USRSEC-FILE = 'USRSEC  '`
     [app/cbl/COSGN00C.cbl:39]; the CSD binding to a physical KSDS is not present in this
     packet (○ — that binding lives in CSD, outside the packet).
     `▲ anomaly-candidate: S1 / D5 — the user-id key length is hard-capped at 8 bytes
     (`KEYLENGTH(LENGTH OF WS-USER-ID)`, and `WS-USER-ID` is PIC X(08)); the seed KSDS is
     defined `KEYS(8,0)` [app/cbl/COSGN00C.cbl:45, 216; app/jcl/DUSRSECJ.jcl:65].` ●
2. `EVALUATE WS-RESP-CD` [app/cbl/COSGN00C.cbl:221]:
    - `WHEN 0` (row found): `IF SEC-USR-PWD = WS-USER-PWD` (plain-text compare)
      [app/cbl/COSGN00C.cbl:223] — the security decision is a direct equality test on the
      8-char password. ●
       - success: populate commarea —
         `MOVE WS-TRANID TO CDEMO-FROM-TRANID` [app/cbl/COSGN00C.cbl:224];
         `MOVE WS-PGMNAME TO CDEMO-FROM-PROGRAM` [app/cbl/COSGN00C.cbl:225];
         `MOVE WS-USER-ID TO CDEMO-USER-ID` [app/cbl/COSGN00C.cbl:226];
         `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` [app/cbl/COSGN00C.cbl:227];
         `MOVE ZEROS TO CDEMO-PGM-CONTEXT` → `CDEMO-PGM-ENTER` (0)
         [app/cbl/COSGN00C.cbl:228]. ●
       - role dispatch: `IF CDEMO-USRTYP-ADMIN` →
         `EXEC CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)`
         [app/cbl/COSGN00C.cbl:230-234]; `ELSE` →
         `EXEC CICS XCTL PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)`
         [app/cbl/COSGN00C.cbl:235-239]. ● (targets `COADM01C`/`COMEN01C` are outside
         this packet; whether they re-check the role is not established here — see
         questions.md.)
    - `ELSE` (row found, password mismatch): `'Wrong Password. Try again ...'`,
      `MOVE -1 TO PASSWDL`, re-send screen [app/cbl/COSGN00C.cbl:241-246]. ●
    - `WHEN 13` (record-not-found): `'User not found. Try again ...'`,
      `MOVE -1 TO USERIDL`, re-send screen [app/cbl/COSGN00C.cbl:247-251]. ●
    - `WHEN OTHER` (any other read response): `'Unable to verify the User ...'`,
      `MOVE -1 TO USERIDL`, re-send screen [app/cbl/COSGN00C.cbl:252-256]. ●
     `▲ anomaly-candidate: D7 — `RESP2` of the READ is captured into `WS-REAS-CD`
     [app/cbl/COSGN00C.cbl:218, 44] but is never inspected; only `WS-RESP-CD` is
     evaluated, so a 13 that carries an unexpected RESP2 is reported identically to a
     plain 13 [app/cbl/COSGN00C.cbl:221].` ●

`SEND-SIGNON-SCREEN`: `PERFORM POPULATE-HEADER-INFO`, then
`MOVE WS-MESSAGE TO ERRMSGO OF COSGN0AO`, then `EXEC CICS SEND MAP('COSGN0A')
MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR` [app/cbl/COSGN00C.cbl:145-157]. ●

`SEND-PLAIN-TEXT`: `EXEC CICS SEND TEXT FROM(WS-MESSAGE) ... ERASE FREEKB` followed by a
plain `EXEC CICS RETURN` (no commarea) [app/cbl/COSGN00C.cbl:162-172]. ●
`▲ anomaly-candidate: D7 — the PF3 thank-you path reaches line 171 `RETURN` (no commarea),
then control returns to `MAIN-PARA` and the line-98 `RETURN` also fires with the
commarea; two returns on one transaction is harmless but noted
[app/cbl/COSGN00C.cbl:171-172, 98-102].` ◐

`POPULATE-HEADER-INFO`: `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`
[app/cbl/COSGN00C.cbl:179]; moves the `CCDA-TITLE01`/`CCDA-TITLE02` title constants into
`TITLE01O`/`TITLE02O` [app/cbl/COSGN00C.cbl:181-182]; moves `WS-TRANID` → `TRNNAMEO`,
`WS-PGMNAME` → `PGMNAMEO` [app/cbl/COSGN00C.cbl:183-184];
assembles the displayed date `MM/DD/YY` from `WS-CURDATE-MONTH/-DAY` and
`WS-CURDATE-YEAR(3:2)` into `WS-CURDATE-MM-DD-YY` → `CURDATEO`
[app/cbl/COSGN00C.cbl:186-190]; assembles the displayed time `HH:MM:SS` into
`WS-CURTIME-HH-MM-SS` → `CURTIMEO` [app/cbl/COSGN00C.cbl:192-196]; and
`EXEC CICS ASSIGN APPLID(APPLIDO OF COSGN0AO)` /
`EXEC CICS ASSIGN SYSID(SYSIDO OF COSGN0AO)` for the header
[app/cbl/COSGN00C.cbl:198-204]. ●
`▲ anomaly-candidate: D5 — the displayed day-date uses a 2-digit year
(`WS-CURDATE-YEAR(3:2)` → `WS-CURDATE-YY`) [app/cbl/COSGN00C.cbl:188]; purely display,
but the value is truncated from the 4-digit `CURRENT-DATE` source [app/cpy/CSDAT01Y.cpy:20, 35].` ●

Error/edge handling: unknown key, blank user-id, blank password, row-not-found (RESP 13),
unmatched password, and any other CICS READ response are all handled explicitly with a
re-focus on the offending field and a re-sent screen
[app/cbl/COSGN00C.cbl:91-94, 118-127, 241-256]. ●

External calls: `CICS RETURN`, `CICS RECEIVE`, `CICS SEND [MAP|TEXT]`, `CICS XCTL`
(`COADM01C`/`COMEN01C`), `CICS READ` (file `USRSEC`), `CICS ASSIGN` (APPLID/SYSID)
[app/cbl/COSGN00C.cbl:98-102, 110-115, 151-157, 164-172, 198-204, 231-239]. Intrinsic
`FUNCTION UPPER-CASE` and `FUNCTION CURRENT-DATE`
[app/cbl/COSGN00C.cbl:132-136, 179]. ● (No `CEE3ABD`/abend path — there is no `9999`
error paragraph in this program; a failed CICS service is surfaced through the `WHEN
OTHER`/RESP branches instead.) ●

Worked numeric example — sign-on security decision:
- Input: `USERID = 'admin001'`, `PASSWD = 'password'`.
- UPPER-CASE ⇒ `WS-USER-ID = CDEMO-USER-ID = 'ADMIN001'`
  [app/cbl/COSGN00C.cbl:132-134]; `WS-USER-PWD = 'PASSWORD'`
  [app/cbl/COSGN00C.cbl:135-136]. ●
- `CICS READ USRSEC RIDFLD('ADMIN001') KEYLENGTH(8)`
  [app/cbl/COSGN00C.cbl:211-219] finds row
  `ADMIN001 | MARGARET | GOLD | PASSWORD | A` [app/jcl/DUSRSECJ.jcl:35]; `WS-RESP-CD = 0`
  [app/cbl/COSGN00C.cbl:222]. ●
- `SEC-USR-PWD ('PASSWORD') = WS-USER-PWD ('PASSWORD')` → TRUE
  [app/cbl/COSGN00C.cbl:223]. ●
- `SEC-USR-TYPE = 'A'` ⇒ `CDEMO-USRTYP-ADMIN` [app/cbl/COSGN00C.cbl:230] ⇒
  `XCTL PROGRAM('COADM01C')` [app/cbl/COSGN00C.cbl:231-234]. ●
- Commarea handed over: `CDEMO-FROM-TRANID='CC00'[224]`,
  `CDEMO-FROM-PROGRAM='COSGN00C'[225]`, `CDEMO-USER-ID='ADMIN001'[226]`,
  `CDEMO-USER-TYPE='A'[227]`, `CDEMO-PGM-CONTEXT=0 (CDEMO-PGM-ENTER)[228]`. ●
- Contrast: same entry with `USER0001` (type `U`) → `XCTL PROGRAM('COMEN01C')`
  [app/cbl/COSGN00C.cbl:235-239]. ●
- Contrast: password `WRONGPW D` → `SEC-USR-PWD ('PASSWORD') ≠ 'WRONGPWD'` →
  `'Wrong Password. Try again ...'`, re-send [app/cbl/COSGN00C.cbl:241-246]. ●
- Contrast: id `GHOST001` → READ RESP 13 → `'User not found. Try again ...'`
  [app/cbl/COSGN00C.cbl:247-251]. ●

---

## Module: `CSUSR01Y.cpy` — user-security record (CRITICAL, read to end)

Role: defines the one record read from the `USRSEC` KSDS. Total length =
8+20+20+8+1+23 = 80 bytes, matching `RECORDSIZE(80,80)` [app/cpy/CSUSR01Y.cpy:17-23;
app/jcl/DUSRSECJ.jcl:66]. ●

- `SEC-USR-ID` PIC X(08) — the RIDF/key (positions 1-8) [app/cpy/CSUSR01Y.cpy:18]. ●
- `SEC-USR-FNAME` PIC X(20) — first name [app/cpy/CSUSR01Y.cpy:19]. ●
- `SEC-USR-LNAME` PIC X(20) — last name [app/cpy/CSUSR01Y.cpy:20]. ●
- `SEC-USR-PWD` PIC X(08) — the credential, compared in clear text by the caller
  [app/cpy/CSUSR01Y.cpy:21; app/cbl/COSGN00C.cbl:223]. ●
- `SEC-USR-TYPE` PIC X(01) — role discriminator ('A'/'U')
  [app/cpy/CSUSR01Y.cpy:22]. ●
- `SEC-USR-FILLER` PIC X(23) — pad to 80 [app/cpy/CSUSR01Y.cpy:23]. ●

`▲ anomaly-candidate: S1 — the credential field is a fixed-length clear-text character
string with no digest, no length beyond 8, no salt [app/cpy/CSUSR01Y.cpy:21].` ●

---

## Module: `COCOM01Y.cpy` — shared CardDemo commarea

Role: the inter-program communication area that carries the authenticated identity (and
the customer/account/card context filled in by downstream programs). See data-dictionary
for the full field list. Of the general-info block, only the identity sub-fields are set
by this unit: `CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`, `CDEMO-USER-ID`,
`CDEMO-USER-TYPE`, `CDEMO-PGM-CONTEXT` [app/cbl/COSGN00C.cbl:224-228]. `CDEMO-TO-TRANID`,
`CDEMO-TO-PROGRAM`, all `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`,
`CDEMO-CARD-INFO` and `CDEMO-MORE-INFO` fields are NOT written by `COSGN00C` — they are
defined here for the shared layout but populated by other programs (out of packet)
[app/cpy/COCOM01Y.cpy:23-44]. ◐

---

## Module: `COTTL01Y.cpy` — screen title constants

Role: title text for the sign-on header.
`CCDA-TITLE01 = '      AWS Mainframe Modernization       '` [app/cpy/COTTL01Y.cpy:18-19];
`CCDA-TITLE02 = '              CardDemo                  '` [app/cpy/COTTL01Y.cpy:20-22];
`CCDA-THANK-YOU = 'Thank you for using CCDA application... '` [app/cpy/COTTL01Y.cpy:23-24]. ●
`▲ anomaly-candidate: naming inconsistency — `TITLE02` shows 'CardDemo'
[app/cpy/COTTL01Y.cpy:22] while `CCDA-THANK-YOU` (and the message copybook) still say
'CCDA application' [app/cpy/COTTL01Y.cpy:24; app/cpy/CSMSG01Y.cpy:19]; a commented-out
older title 'Credit Card Demo Application (CCDA)' is left in place
[app/cpy/COTTL01Y.cpy:21] — an incomplete rebrand, not a defect but noted.` ●

---

## Module: `CSDAT01Y.cpy` — date/time staging

Role: staging structures for `CURRENT-DATE`. `WS-CURDATE-DATA` redefines the 14-digit
`CURRENT-DATE` (year(4)+month(2)+day(2) and time(2)+minute(2)+second(2)+msec(2))
[app/cpy/CSDAT01Y.cpy:18-29]; `WS-CURDATE-MM-DD-YY` / `WS-CURTIME-HH-MM-SS` are the
two display formats the program moves into the header
[app/cpy/CSDAT01Y.cpy:30-41]. `WS-TIMESTAMP` (lines 42-55) is a `YYYY-MM-DD HH:MM:SS.mmmmmm`
field. ●
`▲ anomaly-candidate: D8 — `WS-TIMESTAMP` is defined [app/cpy/CSDAT01Y.cpy:42-55] but is
referenced by no line in `COSGN00C.cbl` (only `WS-CURDATE-DATA`, `WS-CURDATE-MM-DD-YY`,
`WS-CURTIME-HH-MM-SS` are used [app/cbl/COSGN00C.cbl:179-196]); it is dead structure within
this unit (could serve other units via the same copybook, so ◐).` ◐

---

## Module: `CSMSG01Y.cpy` — common messages

Role: message constants. `CCDA-MSG-THANK-YOU PIC X(50) = 'Thank you for using CardDemo
application...      '` [app/cpy/CSMSG01Y.cpy:18-19];
`CCDA-MSG-INVALID-KEY PIC X(50) = 'Invalid key pressed. Please see below...         '`
[app/cpy/CSMSG01Y.cpy:20-21]. ●
Both are `PIC X(50)` whereas the `WS-MESSAGE` they are moved into is `PIC X(80)`
[app/cbl/COSGN00C.cbl:38] — the constants truncate cleanly, no overflow. ●

---

## Module: `DUSRSECJ.jcl` — user-security file seed

Role: builds the user-security store. `STEP01` `IEBGENER` writes the in-stream 80-byte
rows to `AWS.M2.CARDDEMO.USRSEC.PS` (`LRECL=80, RECFM=FB`) [app/jcl/DUSRSECJ.jcl:32-49];
`STEP02`/`IDCAMS` defines the KSDS `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` with
`KEYS(8,0) RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:64-73]; `STEP03` `REPRO`
copies PS → VSAM [app/jcl/DUSRSECJ.jcl:80-88]. ●

The 10 seed rows [app/jcl/DUSRSECJ.jcl:35-44] decompose against `SEC-USER-DATA` as:
- `ADMIN001`/`MARGARET`/`GOLD`/`PASSWORD`/`A` — admin
- `ADMIN002`/`RUSSELL`/`RUSSELL`/`PASSWORD`/`A`
- `ADMIN003`/`RAYMOND`/`WHITMORE`/`PASSWORD`/`A`
- `ADMIN004`/`EMMANUEL`/`CASGRAIN`/`PASSWORD`/`A`
- `ADMIN005`/`GRANVILLE`/`LACHAPELLE`/`PASSWORD`/`A`
- `USER0001`/`LAWRENCE`/`THOMAS`/`PASSWORD`/`U`
- `USER0002`/`AJITH`/`KUMAR`/`PASSWORD`/`U`
- `USER0003`/`LAURITZ`/`ALME`/`PASSWORD`/`U`
- `USER0004`/`AVERARDO`/`MAZZI`/`PASSWORD`/`U`
- `USER0005`/`LEE`/`TING`/`PASSWORD`/`U`
So the last character of each row is `SEC-USR-TYPE` ('A'/'U'), the byte just before it is
the 8-char `SEC-USR-PWD`, and **all ten users share the single password `PASSWORD`**. ●
`▲ anomaly-candidate: S1 single shared credential — every seeded user (5 admin + 5 user)
carries the identical clear-text password 'PASSWORD'
[app/jcl/DUSRSECJ.jcl:35-44]; the password is never rotated by any file in this packet.` ●
`▲ anomaly-candidate: S1 plaintext secret in JCL — the credentials are stored in the
in-stream JCL data set in the open [app/jcl/DUSRSECJ.jcl:34-45].` ●
