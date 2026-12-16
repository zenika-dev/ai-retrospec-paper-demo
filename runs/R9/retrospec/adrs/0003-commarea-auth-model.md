# 0003 — Session and auth model: commarea session token, cleartext USRSEC credentials, one-byte role routing

- Status: retro-documented
- Date observed: 2026-09-19 (interpret phase, Lens 3)

## Context

The online region needs operator sign-on, a way to carry "who is signed on"
across the pseudo-conversation, and an admin/user split for menus. There is no
external security manager involvement in the sources; the CSD binds
transactions to programs with `PROFILE(DFHCICST)` [app/csd/CARDDEMO.CSD:306-480]
but no per-transaction security attributes are defined ◐.

## Decision

- Keep credentials in a dedicated VSAM KSDS, `USRSEC` (`KEYS(8,0)
  RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:58-74]) with an 80-byte record:
  id, first/last name, 8-char password, 1-char type [app/cpy/CSUSR01Y.cpy:17-23].
- Validate by direct read and string equality, case-folded:
  `EXEC CICS READ DATASET('USRSEC') RIDFLD(WS-USER-ID)` then
  `IF SEC-USR-PWD = WS-USER-PWD` ● [app/cbl/COSGN00C.cbl:211-223],
  `FUNCTION UPPER-CASE` on both halves ● [app/cbl/COSGN00C.cbl:132-136].
- Make the session context a fixed commarea (`CARDDEMO-COMMAREA` from
  `COCOM01Y`, shared by ~19 programs ◐, `retrospec/ledger/communities.json`
  god-node) parked on transaction `CC00` via
  `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)`
  ● [app/cbl/COSGN00C.cbl:98-102].
- Route by the one-byte record field: admin (`SEC-USR-TYPE 'A'`) `XCTL`s to
  `COADM01C`, others to `COMEN01C`, passing the commarea ●
  [app/cbl/COSGN00C.cbl:224-239], 88-levels on `'A'`/`'U'` [app/cpy/COCOM01Y.cpy:26-28].

## Consequences (as observed)

- **Positive:** the whole auth surface is one small program plus one copybook;
  no tokens to mint, no externalizer to configure; the commarea survives the
  pseudo-conversation for free ● [app/cbl/COSGN00C.cbl:98-102].
- **Negative — cleartext, shared, seeded credentials:** all ten seeded accounts
  share literal password material (`'PASSWORD'`-family strings) generated
  in-stream by JCL ● [app/jcl/DUSRSECJ.jcl:35-44], stored unhashed
  [app/cpy/CSUSR01Y.cpy:21] and compared by equality [app/cbl/COSGN00C.cbl:222-223];
  no failure counter, delay or lockout exists — a wrong password simply
  re-prompts ● [app/cbl/COSGN00C.cbl:241-246] (debt **D-20** in
  `retrospec/system/architecture.md`).
- **Negative — keyspace shrinkage:** `UPPER-CASE` folding makes both user id
  and password case-insensitive ● [app/cbl/COSGN00C.cbl:132-136] (debt **D-20**).
- **Negative — trust by convention:** the admin/user decision is a record byte
  copied into inter-transaction state; the `XCTL` targets receive the commarea
  with no re-validation in this packet, and downstream programs are not
  excavated, so whether any screen re-checks `CDEMO-USER-TYPE` is ○ (open
  question in `retrospec/questions.md`, authentication unit Q2-adjacent).
- **Negative — failed attempts leak state:** the attempted user id is stamped
  into the commarea before validation is skipped ● [app/cbl/COSGN00C.cbl:132-136],
  and the incoming commarea is never read (only `EIBCALEN` tested ●
  [app/cbl/COSGN00C.cbl:80-96]) — the session token is write-only state.
- **Negative — fixed-size session:** adding a field to the session context
  changes a 160-byte layout shared by every online program ◐ (fan-in 19,
  `retrospec/ledger/communities.json`), making the change cross-cutting.
