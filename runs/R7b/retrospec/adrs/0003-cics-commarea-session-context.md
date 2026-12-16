# ADR-0003: CICS commarea as the session context sharing mechanism

- **Status:** retro-documented
- **Date:** 2022-02-19 (earliest CSD change time)
- **Decided by:** inferred from the codebase

## Context

CardDemo's CICS online programs need to share the authenticated user's
identity, current navigation state, and selected business entities
(customer, account, card) across pseudo-conversational transaction
boundaries. CICS pseudo-conversational programs return control to CICS
between terminal interactions; state must survive across these
returns.

## Decision

A single monolithic communication area (`CARDDEMO-COMMAREA`,
defined in copybook `COCOM01Y`) is used as the **shared session
context** for all CICS online programs. The commarea is:

- Populated by `COSGN00C` on successful sign-on (identity fields:
  `CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-FROM-TRANID`,
  `CDEMO-FROM-PROGRAM`, `CDEMO-PGM-CONTEXT`). ●
  [app/cbl/COSGN00C.cbl:224-228].
- Passed to the menu program via `EXEC CICS XCTL PROGRAM(...)
  COMMAREA(CARDDEMO-COMMAREA)`. ●
  [app/cbl/COSGN00C.cbl:230-239].
- Returned to CICS via `EXEC CICS RETURN TRANSID(...)
  COMMAREA(CARDDEMO-COMMAREA) LENGTH(...)`, which re-invokes the
  same transaction when the user presses a key. ●
  [app/cbl/COSGN00C.cbl:98-102].
- Extended by downstream programs to carry customer, account, and
  card state (`CDEMO-CUST-ID`, `CDEMO-ACCT-ID`, `CDEMO-CARD-NUM`,
  etc.). ● [app/cpy/COCOM01Y.cpy:32-44].

The commarea is a flat structure with no encapsulation, no versioning,
and no validation.

## Consequences (as observed)

### Positive

- State persists across pseudo-conversational returns without a
  database or temporary storage queue. The program does not need to
  re-read the user record on every interaction. ●
  [app/cbl/COSGN00C.cbl:98-102].
- All online programs share a common context structure, enabling
  seamless navigation between transactions (menu → card list → card
  update → back to menu). ● [app/cpy/COCOM01Y.cpy:19-44].
- Simple to implement in COBOL: the copybook is COPY'd into
  WORKING-STORAGE and passed by reference to CICS commands. ●
  [app/cbl/COSGN00C.cbl:48].

### Negative

- **Tight coupling between all online programs.** Every program that
  uses the commarea depends on the full `COCOM01Y` layout. Adding a
  field requires recompiling all dependent programs; removing or
  reordering a field breaks them. ● [app/cpy/COCOM01Y.cpy:19-44].
- **No encapsulation.** Any program can read or overwrite any field
  in the commarea, including fields it does not own. `COSGN00C`
  populates identity fields but also has access to customer, account,
  and card fields (which it does not set). ●
  [app/cpy/COCOM01Y.cpy:32-44] (fields not set by COSGN00C).
- **No versioning.** There is no version number or length field in
  the commarea to detect mismatches between programs compiled with
  different versions of `COCOM01Y`. ● [app/cpy/COCOM01Y.cpy:19-44].
- **Size limitation.** The CICS commarea has a maximum size
  (typically 32 KB); the current structure is small, but adding more
  business state could approach the limit. ◐
- **Security concern.** The user ID and type are carried in clear
  text in the commarea; any program that receives the commarea can
  read or modify the identity fields. There is no signature or
  integrity check. ● [app/cpy/COCOM01Y.cpy:25-28].

## Links

- Debt D16 (commarea carries customer/account/card state — monolithic
  coupling) — architecture.md
