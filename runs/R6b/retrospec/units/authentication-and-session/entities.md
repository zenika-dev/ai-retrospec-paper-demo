# Entities — authentication-and-session

Verbatim names as they appear in this unit's sources, cross-checked against
`retrospec/ledger/canonical.md`. No conflicts with existing canonical names;
no renames applied. Name-conflict status: **none** (canonical.md untouched).

- `SEC-USER-DATA` — the 80-byte user/credential row (ID, FNAME, LNAME, PWD,
  TYPE, FILLER) ● [app/cpy/CSUSR01Y.cpy:17-23]
- `SEC-USR-ID` — key field of `SEC-USER-DATA`, 8 B, KSDS key
  (`KEYS(8,0)`) ● [app/cpy/CSUSR01Y.cpy:18], [app/jcl/DUSRSECJ.jcl:65]
- `SEC-USR-PWD` — plaintext credential field, 8 B, no transform in unit
  ● [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223]
- `SEC-USR-TYPE` — role field, 1 B, `A`/`U` ● [app/cpy/CSUSR01Y.cpy:22]
- `SEC-USR-FNAME` — given name, 20 B ● [app/cpy/CSUSR01Y.cpy:19]
- `SEC-USR-LNAME` — family name, 20 B ● [app/cpy/CSUSR01Y.cpy:20]
- `SEC-USR-FILLER` — 23-B padding to 80 B ● [app/cpy/CSUSR01Y.cpy:23]
- `CARDDEMO-COMMAREA` — the CICS commarea carrying session context between
  `COSGN00C` and `COADM01C`/`COMEN01C` ● [app/cpy/COCOM01Y.cpy:19-44]
- `CDEMO-USER-ID` — commarea field, authenticated user ID ●
  [app/cpy/COCOM01Y.cpy:25]
- `CDEMO-USER-TYPE` + 88 `CDEMO-USRTYP-ADMIN` / `CDEMO-USRTYP-USER` —
  commarea role field and its two 88-levels ● [app/cpy/COCOM01Y.cpy:26-28]
- `CDEMO-PGM-CONTEXT` + 88 `CDEMO-PGM-ENTER` / `CDEMO-PGM-REENTER` —
  commarea program-context nibble ● [app/cpy/COCOM01Y.cpy:29-31]
- `COSGN0A` — the sign-on BMS map (`SIZE=(24,80)`, `MODE=INOUT`) ●
  [app/bms/COSGN00.bms:19-28]
- `COSGN0AI` / `COSGN0AO` — generated input/output halves of `COSGN0A` ●
  [app/cpy-bms/COSGN00.CPY:17], [app/cpy-bms/COSGN00.CPY:85]
- `USERID` / `PASSWD` — the two 8-char credential input fields on the map
  ● [app/bms/COSGN00.bms:156-160], [app/bms/COSGN00.bms:175-180]
- `ERRMSG` — the 78-char bright message field on the map ●
  [app/bms/COSGN00.bms:197-200]
- `WS-USRSEC-FILE` — the 8-char CICS file-name constant `'USRSEC  '` used
  in the READ ● [app/cbl/COSGN00C.cbl:39], [app/cbl/COSGN00C.cbl:212]
- CICS file `USRSEC` — online file name the program reads; resolves to the
  KSDS below (mapping is CICS-side, not in this unit) ◐
  [app/cbl/COSGN00C.cbl:39]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (+ `.DAT` / `.IDX`) — the
  user-security KSDS, `RECORDSIZE(80,80)`, key 8 B ●
  [app/jcl/DUSRSECJ.jcl:64-73]
- `AWS.M2.CARDDEMO.USRSEC.PS` — the PS seed (10 in-stream rows, `LRECL=80`)
  ● [app/jcl/DUSRSECJ.jcl:25], [app/jcl/DUSRSECJ.jcl:46-49]
- `CCDA-TITLE01` / `CCDA-TITLE02` — header title constants ●
  [app/cpy/COTTL01Y.cpy:18-22]
- `CCDA-MSG-THANK-YOU` — F3 sign-off message constant (CardDemo) ●
  [app/cpy/CSMSG01Y.cpy:18-19]
- `CCDA-MSG-INVALID-KEY` — invalid-key message constant ●
  [app/cpy/CSMSG01Y.cpy:20-21]
- `CCDA-THANK-YOU` — parallel thank-you constant, **unused by `COSGN00C`**
  ● [app/cpy/COTTL01Y.cpy:23-24]
- `WS-USER-ID` / `WS-USER-PWD` — uppercased input credential work fields,
  also the `RIDFLD` of the KSDS read ● [app/cbl/COSGN00C.cbl:45-46],
  [app/cbl/COSGN00C.cbl:215]
- `ERR-FLG-ON` / `ERR-FLG-OFF` — program-local error-flag 88s ●
  [app/cbl/COSGN00C.cbl:41-42]
