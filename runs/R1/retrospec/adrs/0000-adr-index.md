# Retroactive ADR set — index and coverage

> ## ▲ COVERAGE — READ THIS FIRST
>
> **These ADRs are reconstructed from 3 of the 15 analysis units.**
>
> | | Units |
> |---|---|
> | **Excavated** (source read end to end, `●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> **Decisions taken inside the twelve unexcavated units are not represented in
> this set.** In particular, nothing here records the decisions behind
> authorization processing (the estate's only IMS DL/I and MQ code
> [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41],
> [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262]), the online
> account/card/customer maintenance path (the repository's largest program,
> 4 236 lines [app/cbl/COACTUPC.cbl:1-4236]), statement generation, reporting or
> bill payment. `retrospec/ledger/units.json` is the authority on what exists.
>
> An ADR missing from this set means **not yet reconstructed**, never *no
> decision was taken*. **Regenerate when excavation completes.**

`●` CONFIRMED · `◐` INFERRED · `○` GAP. Every claim carries an anchor.

## Status vocabulary

All ADRs in this set carry the status **`retro-documented`**: the decision is
read out of the code after the fact. `○` **No decision record, design document,
dated rationale or commit message stating a reason exists anywhere in the
repository** — every "Decision" section below is *the decision as observed in
the artefact*, not as anyone wrote it down. Who decided, when, and against which
alternatives is `○` throughout.

## The set

| ADR | Decision | Primary debt it causes |
|---|---|---|
| [0001](0001-vsam-ksds-as-system-of-record.md) | VSAM KSDS files as the system of record, not a relational database | D-16, D-24, D-33 |
| [0002](0002-sign-on-and-role-byte-authorisation.md) | Sign-on by clear-text compare; authorisation by one role byte carried in the commarea | D-01, D-02, D-03, D-04, D-06 |
| [0003](0003-batch-online-split-over-shared-files.md) | Two execution halves that never call each other and meet only on the file system | D-09, D-15, D-23 |
| [0004](0004-pseudo-conversational-cics.md) | Pseudo-conversational CICS: return the terminal, carry state in a commarea | D-05, D-08 |
| [0005](0005-copybook-as-schema.md) | The copybook is the schema; there is no DDL and no registry | D-22, D-26, D-27, D-28, D-29 |
| [0006](0006-file-replacement-posting.md) | Posting writes the master by replacement (`OPEN OUTPUT`) and reload (IDCAMS REPRO) | D-10, D-11, D-12 |
| [0007](0007-reference-data-replaced-wholesale.md) | Reference data is deleted, redefined and REPROed as a unit; never versioned | D-24, D-25 |
| [0008](0008-abend-as-the-only-error-strategy.md) | Batch error handling is `CEE3ABD`; no syncpoint, no restart, no compensation | D-09, D-13, D-17 |
| [0009](0009-run-order-externalised-to-the-scheduler.md) | Job order lives in the scheduler exports, not in the JCL | D-14, D-23, D-32 |

Debt identifiers `D-nn` refer to the technology-debt table in
`retrospec/system/architecture.md` §3.
