# authentication-and-session — entities

Verbatim entity/record/table/dataset names this unit's packet files introduce, with one-line roles and defining anchors. The shared ledger (`retrospec/ledger/canonical.md`) is not edited here; the orchestrator merges. Checked against the ledger: **no name conflicts** with the entities already registered for `interest-calculation` and `transaction-posting` (programs `CBACT04C`, `CBTRN01C`, `CBTRN02C`, their `FD-*`/`WS-*` structures and `AWS.M2.CARDDEMO.*` datasets do not overlap the names below).

## Programs

- `COSGN00C` — CICS pseudo-conversational sign-on program (transaction `CC00`) ● [app/cbl/COSGN00C.cbl:23]

## Maps (BMS)

- `COSGN00` — BMS mapset for the sign-on screen (`DFHMSD ... TYPE=&&SYSPARM`) ● [app/bms/COSGN00.bms:19]
- `COSGN0A` — the sign-on screen map, `SIZE=(24,80)` ● [app/bms/COSGN00.bms:26-28]

## Records / structures owned by this unit

- `SEC-USER-DATA` — one `USRSEC` user-security record, 80 bytes ◐; key `SEC-USR-ID` ● [app/cpy/CSUSR01Y.cpy:17-23]
- `CARDDEMO-COMMAREA` — the shared CICS session/commarea context, 160 bytes ◐, copied by `COSGN00C` and handed to every downstream program via `XCTL`/`RETURN` ● [app/cpy/COCOM01Y.cpy:19] [app/cbl/COSGN00C.cbl:224-239]. Note: copybook `COCOM01Y` is also copied by many programs outside this unit ◐ (file-content search); ownership of the declaration is recorded here because `COCOM01Y.cpy` is in this unit's packet.
- `COSGN0AI` — BMS symbolic input structure for map `COSGN0A` ● [app/cpy-bms/COSGN00.CPY:17]
- `COSGN0AO` — BMS symbolic output structure, `REDEFINES COSGN0AI` ● [app/cpy-bms/COSGN00.CPY:85]
- `WS-VARIABLES` — `COSGN00C` working group (`WS-PGMNAME`, `WS-TRANID`, `WS-MESSAGE`, `WS-USRSEC-FILE`, `WS-ERR-FLG` + 88s, `WS-RESP-CD`, `WS-REAS-CD`, `WS-USER-ID`, `WS-USER-PWD`) ● [app/cbl/COSGN00C.cbl:35-46]
- `WS-DATE-TIME` — current date/time group incl. display groups and `WS-TIMESTAMP` (copybook `CSDAT01Y`) ● [app/cpy/CSDAT01Y.cpy:17]
- `CCDA-SCREEN-TITLE` — screen title constants (`CCDA-TITLE01`, `CCDA-TITLE02`, `CCDA-THANK-YOU`) (copybook `COTTL01Y`) ● [app/cpy/COTTL01Y.cpy:17]
- `CCDA-COMMON-MESSAGES` — common message constants (`CCDA-MSG-THANK-YOU`, `CCDA-MSG-INVALID-KEY`) (copybook `CSMSG01Y`) ● [app/cpy/CSMSG01Y.cpy:17]
- `DFHCOMMAREA` / `LK-COMMAREA` — linkage commarea declared by `COSGN00C`, never referenced by it ● [app/cbl/COSGN00C.cbl:64-67]

## Datasets / CICS resources

- `AWS.M2.CARDDEMO.USRSEC.PS` — sequential user-security source file (LRECL=80, RECFM=FB), created from in-stream seed data by `DUSRSECJ` ● [app/jcl/DUSRSECJ.jcl:46-49]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — user-security VSAM KSDS (KEYS(8,0), RECORDSIZE(80,80)), read by `COSGN00C` through CICS FILE `USRSEC` ● [app/jcl/DUSRSECJ.jcl:64-71] [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:212]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT` / `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX` — KSDS DATA/INDEX components ● [app/jcl/DUSRSECJ.jcl:72-73]
- `USRSEC` (as `'USRSEC  '`) — CICS FILE resource name used by the sign-on `READ`; DSN binding defined outside the packet ● [app/cbl/COSGN00C.cbl:39] (targeted read) [app/csd/CARDDEMO.CSD:88-89]
- `CC00` — transaction id served by `COSGN00C` (`WS-TRANID`); PCT-style binding outside the packet ● [app/cbl/COSGN00C.cbl:37] (targeted read) [app/csd/CARDDEMO.CSD:378-379]

## Programs referenced but not owned by this unit

- `COADM01C` — admin-menu program, `XCTL` target when `CDEMO-USRTYP-ADMIN` ● [app/cbl/COSGN00C.cbl:231-234]
- `COMEN01C` — user-menu program, `XCTL` target for non-admin users ● [app/cbl/COSGN00C.cbl:235-239]
