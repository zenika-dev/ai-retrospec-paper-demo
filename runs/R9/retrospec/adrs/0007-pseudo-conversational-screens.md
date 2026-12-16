# 0007 — Interface style: one CICS transaction per screen, pseudo-conversational, commarea chaining

- Status: retro-documented
- Date observed: 2026-09-19 (interpret phase, Lens 3)

## Context

The online region serves many single-purpose screens (sign-on, menus, user
CRUD, card list/detail/update, account view/update, transaction list/add/view,
bill pay, reports). CICS pseudo-conversation is the native pattern; the CSD
binds each screen program to its own 4-character transaction in group
`CARDDEMO` ● [app/csd/CARDDEMO.CSD:306-480], and the extension trees add
their own transactions in their own CSDs ●
[app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-60],
[app/app-transaction-type-db2/csd/CRDDEMOD.csd:25-36],
[app/app-vsam-mq/csd/CRDDEMOM.csd:17-28].

## Decision

- Give every screen its own transaction + program + BMS mapset + generated
  copybook (e.g. `CC00`/`COSGN00C`/`COSGN00` ● [app/csd/CARDDEMO.CSD:378-379],
  [app/bms/COSGN00.bms:19-28]); one screen program per unit of work.
- Run pseudo-conversationally: park the terminal with
  `EXEC CICS RETURN TRANSID(...) COMMAREA(...)` and resume with the commarea
  as the only session state ● [app/cbl/COSGN00C.cbl:98-102]; first invocation
  detected via `EIBCALEN = 0` ● [app/cbl/COSGN00C.cbl:80-83].
- Chain programs inside a task with `XCTL` carrying the commarea
  (`COSGN00C → COADM01C | COMEN01C`) ● [app/cbl/COSGN00C.cbl:230-239]; menus
  dispatch to the screen transactions ◐ (unit purpose,
  `retrospec/ledger/units.json`).
- Standardize the screen chrome in shared copybooks: titles `COTTL01Y`,
  date/time `CSDAT01Y`, messages `CSMSG01Y`, session `COCOM01Y` — each with
  fan-in ~19-20 across the online programs ◐
  (`retrospec/ledger/communities.json`, god-nodes), consumed e.g. at
  [app/cbl/COSGN00C.cbl:177-204].

## Consequences (as observed)

- **Positive:** tasks are short (state returns to the terminal between
  keystrokes ● [app/cbl/COSGN00C.cbl:98-102]); programs are individually
  testable and replaceable; the transaction code is a stable, documented
  entry point for every screen ● [app/csd/CARDDEMO.CSD:306-480].
- **Negative — chrome logic is copy-included per program, not shared code:**
  every screen program re-executes the header/date/message assembly against
  the same copybooks ◐ (fan-in evidence, `retrospec/ledger/communities.json`);
  the same reuse-by-copy failure mode as debts **D-01/D-02** in
  `retrospec/system/architecture.md` — and the copies already leave dead
  material behind (`CCDA-THANK-YOU` defined, never referenced ●
  [app/cpy/COTTL01Y.cpy:23-24], [app/cbl/COSGN00C.cbl:89]).
- **Negative — session is a fixed 160-byte struct:** any navigation or field
  addition re-shapes `COCOM01Y` for all ~19 consumers ◐; the sign-on program
  itself passes uninitialized customer/account/card subgroups across the
  `XCTL` boundary ● [app/cbl/COSGN00C.cbl:224-239] (excavated unit's
  observation) — downstream assumptions on that state are ○.
- **Negative — per-screen error handling drifts:** the sign-on program
  captures `RESP`/`RESP2` and ignores them ● [app/cbl/COSGN00C.cbl:110-115]
  (debt **D-06**); nothing in the convention forces testing them, so each
  screen decides individually.
- **Negative — the transaction list is the API surface:** 4-char transaction
  codes are the only routing contract (no menu program is excavated ○); a
  modernization must map 20+ codes ● [app/csd/CARDDEMO.CSD:306-480] plus
  three extension CSDs, and the MQ extraction pair (`CDRA`/`CDRD`) sits
  outside the 15-unit decomposition entirely ◐
  [app/app-vsam-mq/csd/CRDDEMOM.csd:17-28] (`retrospec/ledger/units.json`,
  "unassigned").
