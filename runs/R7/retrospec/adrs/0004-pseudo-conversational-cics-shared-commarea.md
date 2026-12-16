# ADR-0004: Pseudo-conversational CICS with shared COMMAREA

**Status:** retro-documented

**Date:** Unknown (observed in code)

## Context

CardDemo's online programs need to maintain user identity and navigation
context across multiple terminal interactions without holding CICS
resources between transactions.

## Decision

All online programs use CICS pseudo-conversational design: each program
issues `CICS RETURN TRANSID(...) COMMAREA(...) LENGTH(...)` to re-invoke
itself (or `CICS XCTL PROGRAM(...) COMMAREA(...)` to transfer to another
program) with the `CARDDEMO-COMMAREA` structure carrying session state.
The commarea is a variable-length byte array redefined as the
`CARDDEMO-COMMAREA` structure.

## Evidence

- `COSGN00C` issues `CICS RETURN TRANSID(WS-TRANID)
  COMMAREA(CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)`. ●
  [app/cbl/COSGN00C.cbl:98-102]
- `COSGN00C` issues `CICS XCTL PROGRAM('COADM01C')
  COMMAREA(CARDDEMO-COMMAREA)` for admin, or `CICS XCTL
  PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)` for user. ●
  [app/cbl/COSGN00C.cbl:230-239]
- `DFHCOMMAREA` is variable-length: `LK-COMMAREA OCCURS 1 TO 32767 TIMES
  DEPENDING ON EIBCALEN`. ● [app/cbl/COSGN00C.cbl:64-67]
- `CARDDEMO-COMMAREA` carries `CDEMO-GENERAL-INFO` (identity/session),
  `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO`, and
  `CDEMO-MORE-INFO` sub-groups. ● [app/cpy/COCOM01Y.cpy:19-44]
- First invocation detected via `EIBCALEN = 0`. ●
  [app/cbl/COSGN00C.cbl:80-83]

## Consequences (observed)

- **Positive:** No CICS resources held between transactions — the
  commarea is small (roughly 200 bytes) and passed through CICS
  temporary storage, making the design scalable.
- **Positive:** The commarea is a shared contract that carries identity,
  customer, account, and card context across all programs, eliminating
  the need for repeated lookups.
- **Negative:** The commarea is a monolithic shared structure with no
  versioning — any schema change in `COCOM01Y.cpy` requires recompiling
  every program that COPYs it. ● [app/cpy/COCOM01Y.cpy:19-44]
- **Negative:** `CDEMO-USER-ID` is populated before credential
  validation succeeds, meaning the commarea can carry an
  unauthenticated user-id on failed sign-on paths. ●
  [app/cbl/COSGN00C.cbl:134]
- **Negative:** The variable-length commarea trick (`OCCURS DEPENDING ON
  EIBCALEN`) means a program that does not COPY `COCOM01Y` would
  misinterpret the byte stream — there is no runtime type check.
