# ADR-0006: Copybook-based schema sharing with no anti-corruption layer

**Status:** retro-documented

**Date:** Unknown (observed in code)

## Context

Multiple COBOL programs — both online CICS and batch — need to read and
write the same VSAM files. The record layouts must be consistent across
all programs that access a given file.

## Decision

Record layouts are defined in COBOL copybooks (`.cpy` files) and shared
via the `COPY` statement. Programs that access the same VSAM file all
COPY the same copybook, ensuring byte-level schema consistency. There
is no anti-corruption layer (ACL), no data transfer object, and no
schema versioning — the copybook IS the schema.

## Evidence

- `ACCOUNT-RECORD` defined in `CVACT01Y.cpy`, COPY'd by `CBACT04C`,
  `CBTRN01C`, `CBTRN02C`. ● [app/cpy/CVACT01Y.cpy:4-17]
  [app/cbl/CBACT04C.cbl:112] [app/cbl/CBTRN01C.cbl:119]
  [app/cbl/CBTRN02C.cbl:121]
- `CARD-XREF-RECORD` defined in `CVACT03Y.cpy`, COPY'd by `CBACT04C`,
  `CBTRN01C`, `CBTRN02C`. ● [app/cpy/CVACT03Y.cpy:4-8]
  [app/cbl/CBACT04C.cbl:102] [app/cbl/CBTRN01C.cbl:109]
  [app/cbl/CBTRN02C.cbl:112]
- `TRAN-RECORD` defined in `CVTRA05Y.cpy`, COPY'd by `CBACT04C`,
  `CBTRN01C`, `CBTRN02C`. ● [app/cpy/CVTRA05Y.cpy:4-18]
  [app/cbl/CBACT04C.cbl:117] [app/cbl/CBTRN01C.cbl:124]
  [app/cbl/CBTRN02C.cbl:107]
- `TRAN-CAT-BAL-RECORD` defined in `CVTRA01Y.cpy`, COPY'd by `CBACT04C`,
  `CBTRN02C`. ● [app/cpy/CVTRA01Y.cpy:4-10]
  [app/cbl/CBACT04C.cbl:97] [app/cbl/CBTRN02C.cbl:126]
- `DALYTRAN-RECORD` defined in `CVTRA06Y.cpy`, COPY'd by `CBTRN01C`,
  `CBTRN02C`. ● [app/cpy/CVTRA06Y.cpy:4-18]
  [app/cbl/CBTRN01C.cbl:99] [app/cbl/CBTRN02C.cbl:102]
- `SEC-USER-DATA` defined in `CSUSR01Y.cpy`, COPY'd by `COSGN00C`. ●
  [app/cpy/CSUSR01Y.cpy:17-23] [app/cbl/COSGN00C.cbl:55]

## Consequences (observed)

- **Positive:** Byte-level schema consistency — every program that
  accesses a file uses exactly the same field offsets, lengths, and
  types, eliminating schema mismatch bugs.
- **Positive:** Single source of truth for each record layout — the
  copybook.
- **Negative:** Any schema change (adding a field, changing a length)
  requires recompiling every program that COPYs the copybook. There is
  no forward/backward compatibility mechanism.
- **Negative:** Typos in field names propagate across the codebase —
  `ACCT-EXPIRAION-DATE` (not `EXPIRATION`) is defined once in
  `CVACT01Y.cpy` and referenced by every program that touches the
  account record. ● [app/cpy/CVACT01Y.cpy:11]
  [app/cbl/CBTRN02C.cbl:414]
- **Negative:** No data encapsulation — any program can read or write
  any field in a record. The interest calc program zeroes
  `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` as a side effect of
  posting interest, which the posting program also maintains. ●
  [app/cbl/CBACT04C.cbl:353-354] [app/cbl/CBTRN02C.cbl:549-552]
- **Links to debt:** TD-12 in architecture.md
