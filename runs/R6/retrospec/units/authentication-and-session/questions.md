# authentication-and-session — open questions

Only questions a human can resolve (`○` gaps). Each has a concrete anchor.

- [Q] `SEC-USR-TYPE` is trusted verbatim from the `USRSEC` file to pick the
  `COADM01C`/`COMEN01C` target, and this unit performs no further authorization.
  Do the downstream `COADM01C`/`COMEN01C` programs re-check `CDEMO-USER-TYPE` or
  `CDEMO-USER-ID` before allowing privileged action, or is the sign-on role the only
  gate? The unit's files do not establish this (targets are outside the packet).
  (context: [app/cbl/COSGN00C.cbl:230-239])

- [Q] `PASSWD` in the BMS map is `ATTRB=(DRK,FSET,UNPROT)` with
  `HILIGHT=OFF` and `INITIAL='________'`. Is the typed password actually visible (UNPROT)
  or masked on the real display? If visible, this is a further plaintext-exposure issue
  on top of the stored `SEC-USR-PWD` plaintext. (context: [app/bms/COSGN00.bms:175-180])

- [Q] The CICS `READ` captures `RESP2` into `WS-REAS-CD` but only `WS-RESP-CD` is
  evaluated — should a non-zero `RESP2` (e.g. a specific not-found reason) be surfaced
  differently to the operator? (context: [app/cbl/COSGN00C.cbl:113-114, 217-218, 221])

- [Q] On a successful sign-on the program performs a one-way `XCTL`; the final
  `MAIN-PARA` `RETURN` (with the commarea) is therefore unreachable on the success path
  and only effective on the F3/blank/invalid-key paths. Can the operator ever reach
  `COSGN00C` again with a populated commarea (EIBCALEN≠0) and have it ignored, or is the
  program only ever invoked with a zero-length commarea? (context:
  [app/cbl/COSGN00C.cbl:80-102])

- [Q] All ten seeded credentials use the single password `PASSWORD` (5 admin + 5 user).
  Is this intentional (demo seed only) or an acceptable default that must be rotated
  before real use? (context: [app/jcl/DUSRSECJ.jcl:35-44])

- [Q] The CSD entry that binds the CICS file name `USRSEC` to
  `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` is not present in this packet. Confirm the
  `USRSEC` → KSDS binding and that the KSDS key length (8) matches `KEYLENGTH(8)` used
  by the program. (context: [app/cbl/COSGN00C.cbl:39, 212, 216] vs
  [app/jcl/DUSRSECJ.jcl:65])

- [Q] `WS-TIMESTAMP` (`YYYY-MM-DD HH:MM:SS.mmmmmm`) in `CSDAT01Y` is defined but never
  referenced by `COSGN00C`. Is it consumed by another program that also copies this
  copybook, or is it dead structure? (context: [app/cpy/CSDAT01Y.cpy:42-55] vs
  [app/cbl/COSGN00C.cbl:179-196])

- [Q] `CDEMO-PGM-CONTEXT` is set to `0` (ENTER) at sign-on; is the `1` (REENTER) state
  ever entered from `COSGN00C` in this flow, or do only downstream programs ever set it
  to REENTER? (context: [app/cpy/COCOM01Y.cpy:29-31][app/cbl/COSGN00C.cbl:228])
