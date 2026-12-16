# Open questions — authentication-and-session

Each item is a `○` GAP not resolvable from this unit's source alone.

- [Q] After the F3 path executes `CICS SEND TEXT` followed by a
  TRANSID-less `CICS RETURN` (app/cbl/COSGN00C.cbl:164-172), the program
  then falls into MAIN-PARA's `CICS RETURN TRANSID('CC00')
  COMMAREA(CARDDEMO-COMMAREA)` (app/cbl/COSGN00C.cbl:98-102). What is the
  actual terminal state after F3 — is the second RETURN accepted, a no-op,
  or an error — and was the double RETURN intended?  (context:
  app/cbl/COSGN00C.cbl:98-102, app/cbl/COSGN00C.cbl:171-172)

- [Q] Is the CICS file name `'USRSEC  '` (8-char constant, two trailing
  spaces — app/cbl/COSGN00C.cbl:39) defined in the CICS system
  initialisation (CICS FILE) to resolve to
  `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (app/jcl/DUSRSECJ.jcl:64)? The
  mapping lives outside this unit's files.  (context:
  app/cbl/COSGN00C.cbl:39, app/jcl/DUSRSECJ.jcl:64)

- [Q] Which terminal AIDs reach the `WHEN OTHER` "Invalid key" branch —
  PF1..PF13, DATA, ISO keys? The map `COSGN0A` does not declare AID
  handling and the program does not test `EIBAID` values beyond
  DFHENTER/DFHPF3.  (context: app/cbl/COSGN00C.cbl:85-95)

- [Q] Is the 8-character credential limit an intentional business rule
  (enforced by both `SEC-USR-PWD PIC X(08)` and the map field
  `LENGTH=8`)? Or is it an accidental truncation of longer real-world
  passwords?  (context: app/cpy/CSUSR01Y.cpy:21, app/bms/COSGN00.bms:178)

- [Q] The `UPPER-CASE` normalization applied to both user ID and password
  (app/cbl/COSGN00C.cbl:132-136) makes the credential store
  case-insensitive; was case-insensitivity a stated requirement, and does
  it weaken the (already weak) `PASSWORD` seed credentials?  (context:
  app/cbl/COSGN00C.cbl:135-136)

- [Q] `WS-REAS-CD` (RESP2) is collected by both `CICS RECEIVE`
  (app/cbl/COSGN00C.cbl:114) and `CICS READ`
  (app/cbl/COSGN00C.cbl:218) but is never evaluated — should RESP2 codes
  (e.g. CICS resource not found on the file) be surfaced to the user
  separately from RESP=other?  (context: app/cbl/COSGN00C.cbl:44,
  app/cbl/COSGN00C.cbl:221)

- [Q] On the failed sign-on paths (`WHEN 13`, wrong password, `WHEN
  OTHER` — app/cbl/COSGN00C.cbl:241-256) the program still falls through
  to `CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)` with a
  commarea that was never populated by this pass — is this expected
  (terminal stays on CC00 with a zeroed commarea), or a bug?  (context:
  app/cbl/COSGN00C.cbl:98-102)

- [Q] All 10 seeded credentials use the same literal password `PASSWORD`
  (app/jcl/DUSRSECJ.jcl:35-44). Is this acceptable for the intended
  deployment (demo only), or is a real credential-management path expected
  to replace it?  (context: app/jcl/DUSRSECJ.jcl:35-44)

- [Q] The sign-on program carries no session lockout, no attempt counter,
  and no audit trail of failed credentials — is authentication audit
  expected to be handled elsewhere (another unit / CICS audit), or is its
  absence a defect?  (no anchor — not resolvable from source within this
  unit; only the read path is present at app/cbl/COSGN00C.cbl:211-257)

- [Q] `CCDA-THANK-YOU` ("CCDA application") and `CCDA-MSG-THANK-YOU`
  ("CardDemo application") are two divergent F3 messages; the F3 branch
  uses the CardDemo one (app/cbl/COSGN00C.cbl:89). Should the CCDA one be
  removed as dead, or is a parallel application expected to use it?
  (context: app/cpy/COTTL01Y.cpy:23-24, app/cpy/CSMSG01Y.cpy:18-19)

- [Q] The `SEC-USR-TYPE` comparison is a bare `ELSE` after the 88
  `CDEMO-USRTYP-ADMIN` test (app/cbl/COSGN00C.cbl:230-240) — any type
  byte other than `A` (including a stray blank or an unknown code) is
  treated as a USER. Is that the intended fail-safe, or should unknown
  types be rejected?  (context: app/cbl/COSGN00C.cbl:230-240)

- [Q] `CDEMO-TO-TRANID` / `CDEMO-TO-PROGRAM` (app/cpy/COCOM01Y.cpy:23-24)
  are never written by this unit. Are the downstream programs
  `COADM01C`/`COMEN01C` expected to fill them, or is their absence a
  defect in the sign-on pass?  (context: app/cpy/COCOM01Y.cpy:23-24,
  app/cbl/COSGN00C.cbl:224-228)
