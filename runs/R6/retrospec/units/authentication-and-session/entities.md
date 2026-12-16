# authentication-and-session — entities

Verbatim entity names these files introduce (name + role + defining anchor).

- `SEC-USER-DATA` — the user-security record read from the `USRSEC` KSDS (id, fname,
  lname, pwd, type, filler). [app/cpy/CSUSR01Y.cpy:17-23]
- `CARDDEMO-COMMAREA` — the CardDemo inter-program commarea carrying the authenticated
  identity and the downstream customer/account/card context. [app/cpy/COCOM01Y.cpy:19-44]
- `CDEMO-USER-ID` — the authenticated user-id field of the commarea.
  [app/cpy/COCOM01Y.cpy:25]
- `CDEMO-USER-TYPE` — the role field (`'A'`/`'U'`) of the commarea.
  [app/cpy/COCOM01Y.cpy:26]
- `CDEMO-USRTYP-ADMIN` (88) — 88-level for `CDEMO-USER-TYPE = 'A'`.
  [app/cpy/COCOM01Y.cpy:27]
- `CDEMO-USRTYP-USER` (88) — 88-level for `CDEMO-USER-TYPE = 'U'`.
  [app/cpy/COCOM01Y.cpy:28]
- `CDEMO-PGM-CONTEXT` — 0/1 enter/re-enter discriminator on the commarea.
  [app/cpy/COCOM01Y.cpy:29]
- `CDEMO-PGM-ENTER` / `CDEMO-PGM-REENTER` (88) — valid values of
  `CDEMO-PGM-CONTEXT`. [app/cpy/COCOM01Y.cpy:30-31]
- `WS-VARIABLES` — `COSGN00C` working storage block. [app/cbl/COSGN00C.cbl:35]
- `WS-USRSEC-FILE` — the CICS logical file name (`'USRSEC  '`) used in `CICS READ`.
  [app/cbl/COSGN00C.cbl:39]
- `WS-USER-ID` / `WS-USER-PWD` — upper-cased credential staging in the program.
  [app/cbl/COSGN00C.cbl:45-46]
- `WS-CURDATE-DATA` — `CURRENT-DATE` staging block. [app/cpy/CSDAT01Y.cpy:18]
- `WS-CURDATE-MM-DD-YY` — display date format. [app/cpy/CSDAT01Y.cpy:30]
- `WS-CURTIME-HH-MM-SS` — display time format. [app/cpy/CSDAT01Y.cpy:36]
- `WS-TIMESTAMP` — `YYYY-MM-DD HH:MM:SS.mmmmmm` staging field (unused by
  `COSGN00C`). [app/cpy/CSDAT01Y.cpy:42]
- `CCDA-SCREEN-TITLE` — sign-on title constants record. [app/cpy/COTTL01Y.cpy:17]
- `CCDA-COMMON-MESSAGES` — message constants record. [app/cpy/CSMSG01Y.cpy:17]
- `COSGN0AI` / `COSGN0AO` — BMS input / output area records of the sign-on map.
  [app/cpy-bms/COSGN00.CPY:17, 85]
- `AWS.M2.CARDDEMO.USRSEC.PS.SEED` (rows) — the 10 in-stream credential rows
  (5 admin / 5 user, shared password `PASSWORD`); a seed dataset, not a COBOL-level
  entity declared by the code. [app/jcl/DUSRSECJ.jcl:35-44]
- `USRSEC` (CICS file) — the credential KSDS read by `CICS READ`.
  [app/cbl/COSGN00C.cbl:39, 212]
- `AWS.M2.CARDDEMO.USRSEC.PS` — PS seed file. [app/jcl/DUSRSECJ.jcl:46]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (+`.DAT`/`.IDX`) — the credential KSDS cluster.
  [app/jcl/DUSRSECJ.jcl:64-73]
- `COADM01C` — admin menu program (XCTL target). [app/cbl/COSGN00C.cbl:232]
- `COMEN01C` — user menu program (XCTL target). [app/cbl/COSGN00C.cbl:237]
