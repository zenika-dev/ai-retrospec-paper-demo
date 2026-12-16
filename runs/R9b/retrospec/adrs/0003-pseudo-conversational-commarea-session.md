# ADR-0003: Pseudo-conversational sign-on carrying a shared commarea, with EIBCALEN as the only state discriminator and the role enforced only at routing

**Status:** retro-documented (reconstructed from the code as it stands; no date
invented).

## Context

`COSGN00C` serves transaction `CC00` ● [app/csd/CARDDEMO.CSD:378-379]. Every
path that sends a screen ends with
`EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)
LENGTH(LENGTH OF CARDDEMO-COMMAREA)` — the task ends, the transaction is
re-armed, and a 160-byte ◐ context (copybook `COCOM01Y` ●
[app/cpy/COCOM01Y.cpy:19-44]) is stored for the next terminal key ●
[app/cbl/COSGN00C.cbl:98-102]. Fresh entry vs re-entry is discriminated by
`EIBCALEN = 0` alone ● [app/cbl/COSGN00C.cbl:80]. On credential match the
program populates the commarea (`CDEMO-USER-ID`, `CDEMO-USER-TYPE`,
`CDEMO-PGM-CONTEXT = 0`) ● [app/cbl/COSGN00C.cbl:224-228] and transfers control
by persisted user type: 'A' → `COADM01C`, anything else → `COMEN01C`, both
`XCTL`s carrying the same commarea ● [app/cbl/COSGN00C.cbl:230-240]. Every
online unit re-copies the same contract rather than redefining it — the fan-in
is anchored unit by unit in architecture.md §2.3 (Kernel A; bounded-contexts.md
counts fan-in 19–20 by script).

## Decision

Terminal state lives entirely in a fixed commarea round-tripped by CICS between
one-key tasks; no server-side session store exists. First-entry vs re-entry is
`EIBCALEN` only. The authenticated identity and role travel in the commarea and
are handed to every downstream program, which are trusted consumers: the only
role decision in the excavated code is the sign-on routing fork itself.

## Consequences, as observed

- **Positive, as it stands.** No task holds state between keys — the region
  survives with quasi-stateless programs, and PF3 ends the pseudo-conversation
  cleanly by `RETURN` without `TRANSID` (BR-075 ● [app/cbl/COSGN00C.cbl:88-90]
  ● [app/cbl/COSGN00C.cbl:162-172]). One contract copybook serves every screen.
- **The round-tripped content is discarded.** The linkage `DFHCOMMAREA` is
  declared but never referenced; only `EIBCALEN` is consumed, so whatever a
  downstream program wrote into the commarea is dropped on return to `CC00` —
  **A-009**, BR-080, **TD-08** ● [app/cbl/COSGN00C.cbl:64-67] ●
  [app/cbl/COSGN00C.cbl:80].
- **The outbound commarea is partial.** Sign-on initializes only
  `CDEMO-GENERAL-INFO`; `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM` and the
  customer/account/card blocks are handed downstream uninitialized — BR-079 ●
  [app/cbl/COSGN00C.cbl:224-228] ● [app/cpy/COCOM01Y.cpy:23-44] (downstream
  tolerance unverified ○).
- **Response codes are captured and ignored.** The RECEIVE's `RESP`/`RESP2` are
  never evaluated before the USRSEC read overwrites them; a failed receive
  proceeds on stale input — and since CICS working storage persists across
  tasks in the region, the stale input can be a previous user's typed
  credentials — **A-002**, BR-077, **TD-08** ● [app/cbl/COSGN00C.cbl:110-115].
  Re-send paths skip the `MOVE LOW-VALUES` re-init and send `USERIDO`/`PASSWDO`
  from uninitialized storage — **A-003**, **TD-08** ●
  [app/cbl/COSGN00C.cbl:91-94].
- **The role is a routing hint, not an enforcement boundary.** `SEC-USR-TYPE`
  is copied into the commarea unvalidated; any non-'A' value silently routes to
  the user menu, neither rejected nor logged — **A-010**, BR-083, **TD-08** ●
  [app/cbl/COSGN00C.cbl:230-240]. The judged anomaly report shows the
  downstream screens do not test it either (user-administration CRUD reachable
  by a non-admin — A-015; account update with no role check — A-066; bill
  payment on any account — A-132; and the rest of the S2 family A-026, A-033,
  A-052, A-076, A-125, A-154, A-167) — **TD-02**. Two programs even overwrite
  the role on exit, silently downgrading an admin session — A-077 ●
  [app/cbl/COACTUPC.cbl:947] ● [app/cbl/COACTVWC.cbl:344].
- **The batch world is outside this model by construction.** Batch programs
  carry no commarea, so the two money-moving batch paths cannot consult any of
  this — BR-063, **TD-02** (permissions.md §4: "no check found" on both rows).
- The commarea is also where the wrong-key path writes a flag nothing reads —
  **A-004**, part of the **TD-08** family ● [app/cbl/COSGN00C.cbl:91-94].
