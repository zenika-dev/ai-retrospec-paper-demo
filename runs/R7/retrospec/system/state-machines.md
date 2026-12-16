# State Machines — persisted, mutable entities (Lens 2)

Only entities whose state is **persisted** (written to VSAM/flat-file) and
**mutated** by programs in the three in-scope units are included. Each
diagram shows states, transitions with the triggering program and
`file:line` anchor. Unobserved transitions are marked `○`. Confidence
glyphs: `●` confirmed, `◐` inferred, `○` gap.

---

## 1. Account (`ACCOUNT-RECORD` / `ACCTFILE` VSAM KSDS)

The account master record is persisted in
`AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` and mutated by both
`interest-calculation` (interest posting) and `transaction-posting`
(balance and cycle-total updates). The record layout is in
[app/cpy/CVACT01Y.cpy:4-17].

**Mutable fields touched by in-scope units:**

| Field | PIC | Mutated by | Anchor |
|---|---|---|---|
| `ACCT-CURR-BAL` | `S9(10)V99` | CBACT04C (ADD interest), CBTRN02C (ADD tran amt) | [app/cbl/CBACT04C.cbl:352], [app/cbl/CBTRN02C.cbl:547] |
| `ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | CBACT04C (zeroed), CBTRN02C (ADD if amt >= 0) | [app/cbl/CBACT04C.cbl:353], [app/cbl/CBTRN02C.cbl:549] |
| `ACCT-CURR-CYC-DEBIT` | `S9(10)V99` | CBACT04C (zeroed), CBTRN02C (ADD if amt < 0) | [app/cbl/CBACT04C.cbl:354], [app/cbl/CBTRN02C.cbl:551] |

The account does not have an explicit status field that is mutated by the
in-scope units (`ACCT-ACTIVE-STATUS` at [app/cpy/CVACT01Y.cpy:6] is never
written by any of the three in-scope programs). However, the account's
*balance state* transitions are persisted and meaningful:

```mermaid
stateDiagram-v2
    [*] --> AccountExists : Account created (outside in-scope units) ○

    state "Balance = B0\nCyc-Credit = C0\nCyc-Debit = D0" as InitialBalance

    AccountExists --> InitialBalance : Account record first read

    InitialBalance --> BalanceWithTransactions : CBTRN02C posts valid transaction\nADD DALYTRAN-AMT to ACCT-CURR-BAL\nADD to Cyc-Credit (amt>=0) or Cyc-Debit (amt<0)\n[app/cbl/CBTRN02C.cbl:547-554]

    BalanceWithTransactions --> BalanceWithTransactions : CBTRN02C posts another valid transaction\n[app/cbl/CBTRN02C.cbl:547-554]

    BalanceWithTransactions --> InterestPosted : CBACT04C 1050-UPDATE-ACCOUNT\nADD WS-TOTAL-INT to ACCT-CURR-BAL\nZERO ACCT-CURR-CYC-CREDIT and ACCT-CURR-CYC-DEBIT\n[app/cbl/CBACT04C.cbl:352-356]

    InterestPosted --> BalanceWithTransactions : CBTRN02C posts next cycle's transactions\n[app/cbl/CBTRN02C.cbl:547-554]

    note right of InterestPosted
        Cycle totals are DESTROYED on interest posting.
        Any unposted cyc-credit/debit from the
        current cycle is lost when CBACT04C zeroes them.
    end note

    note left of BalanceWithTransactions
        Last account in TCATBAL stream
        never reaches InterestPosted —
        CBACT04C has no final flush at EOF.
        [app/cbl/CBACT04C.cbl:188, 219-220]
    end note
```

**Confidence:** ● (all transitions confirmed in source)

---

## 2. Per-Category Balance (`TRAN-CAT-BAL-RECORD` / `TCATBALF` VSAM KSDS)

The per-category balance ledger is persisted in
`AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`. It is created and updated by
`transaction-posting` (CBTRN02C) and read by `interest-calculation`
(CBACT04C, read-only). The record layout is in [app/cpy/CVTRA01Y.cpy:4-10].

**Mutable fields:**

| Field | PIC | Mutated by | Anchor |
|---|---|---|---|
| `TRAN-CAT-BAL` | `S9(09)V99` | CBTRN02C (ADD DALYTRAN-AMT) | [app/cbl/CBTRN02C.cbl:510, 528] |

```mermaid
stateDiagram-v2
    [*] --> NotFound : Record does not exist for\n(acct-id, type-cd, cat-cd) composite key

    NotFound --> Created : CBTRN02C 2700-A-CREATE-TCATBAL-REC\nINITIALIZE + set key + ADD DALYTRAN-AMT\nWRITE new record\n[app/cbl/CBTRN02C.cbl:503-524]

    Created --> Updated : CBTRN02C subsequent transaction\nfor same composite key\nADD DALYTRAN-AMT + REWRITE\n[app/cbl/CBTRN02C.cbl:526-542]

    Updated --> Updated : CBTRN02C posts more transactions\nfor same composite key\n[app/cbl/CBTRN02C.cbl:526-542]

    Updated --> ReadByInterest : CBACT04C reads TCATBAL sequentially\nfor interest computation (read-only)\n[app/cbl/CBACT04C.cbl:188-190, 325-348]

    NotFound --> ReadByInterest : CBACT04C reads TCATBAL sequentially\n(record existed from prior cycle)\n[app/cbl/CBACT04C.cbl:188-190]

    ReadByInterest --> Updated : Next posting cycle\nCBTRN02C adds new transactions\n[app/cbl/CBTRN02C.cbl:526-542]
```

**Confidence:** ● (all transitions confirmed in source)

---

## 3. Transaction Master (`TRAN-RECORD` / `TRANSACT` VSAM KSDS)

The transaction master is persisted in
`AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`. It is written by both
`transaction-posting` (CBTRN02C, daily transactions) and
`interest-calculation` (CBACT04C, settlement transactions). The record
layout is in [app/cpy/CVTRA05Y.cpy:4-18].

**Mutable fields (entire record is written, not updated):**

| Program | What it writes | Anchor |
|---|---|---|
| CBTRN02C | Daily transaction from DALYTRAN feed (mapped field-by-field) | [app/cbl/CBTRN02C.cbl:425-436, 564] |
| CBACT04C | Settlement transaction (interest accrual) | [app/cbl/CBACT04C.cbl:474-500] |

Transactions are written once and never REWRITTEN by the in-scope units.
The transaction master has an alternate index on `TRAN-PROC-TS`
[app/jcl/TRANFILE.jcl:82-91].

```mermaid
stateDiagram-v2
    [*] --> Written : CBTRN02C WRITE\n(daily transaction from DALYTRAN feed)\n[app/cbl/CBTRN02C.cbl:564]

    [*] --> Written : CBACT04C WRITE\n(settlement/interest transaction)\n[app/cbl/CBACT04C.cbl:500]

    Written --> LoadedByCOMBTRAN : JCL COMBTRAN\nSORT + REPRO into KSDS\n[app/jcl/COMBTRAN.jcl:22-49]

    LoadedByCOMBTRAN --> Written : CBTRN02C posts new transactions\nin next run\n[app/cbl/CBTRN02C.cbl:564]

    note right of Written
        Transaction records are WRITE-only
        in the in-scope units. No REWRITE
        or DELETE is performed.
    end note

    note right of LoadedByCOMBTRAN
        COMBTRAN's REPRO may overwrite or
        duplicate records if the master
        already has entries with the same
        TRAN-ID keys. ○
    end note
```

**Confidence:** ● for WRITE transitions; ○ for COMBTRAN overwrite behavior

---

## 4. Session / User Authentication State (CICS pseudo-conversational)

The session state is **not persisted in a file** — it is carried in the
`CARDDEMO-COMMAREA` structure [app/cpy/COCOM01Y.cpy:19-44] through CICS
pseudo-conversational RETURN/XCTL mechanisms. The `CDEMO-USER-TYPE` field
(role) is set from `SEC-USR-TYPE` read from the USRSEC VSAM file and
persists in the commarea for the life of the CICS transaction chain.

This is included because the role/identity state is the basis for all
downstream authorization decisions (see permissions.md).

**Mutable commarea fields set by COSGN00C:**

| Field | PIC | Set by | Anchor |
|---|---|---|---|
| `CDEMO-FROM-TRANID` | `X(04)` | COSGN00C = `'CC00'` | [app/cbl/COSGN00C.cbl:224] |
| `CDEMO-FROM-PROGRAM` | `X(08)` | COSGN00C = `'COSGN00C'` | [app/cbl/COSGN00C.cbl:225] |
| `CDEMO-USER-ID` | `X(08)` | COSGN00C = upper-cased input | [app/cbl/COSGN00C.cbl:134, 226] |
| `CDEMO-USER-TYPE` | `X(01)` | COSGN00C = `SEC-USR-TYPE` from VSAM | [app/cbl/COSGN00C.cbl:227] |
| `CDEMO-PGM-CONTEXT` | `9(01)` | COSGN00C = 0 (enter) | [app/cbl/COSGN00C.cbl:228] |

```mermaid
stateDiagram-v2
    [*] --> Unauthenticated : User enters transaction CC00\nEIBCALEN = 0 (first entry)\n[app/cbl/COSGN00C.cbl:80]

    Unauthenticated --> Unauthenticated : CICS RETURN TRANSID(CC00)\npseudo-conversational wait\n[app/cbl/COSGN00C.cbl:98-102]

    Unauthenticated --> InputValidationError : User presses ENTER with\nempty User ID or Password\n[app/cbl/COSGN00C.cbl:118-127]

    InputValidationError --> Unauthenticated : CICS RETURN\nre-display screen with error\n[app/cbl/COSGN00C.cbl:98-102]

    Unauthenticated --> CredentialCheck : User enters both fields\npresses ENTER\nUPPER-CASE applied\n[app/cbl/COSGN00C.cbl:132-140]

    CredentialCheck --> UserNotFound : CICS READ RESP=13\n[app/cbl/COSGN00C.cbl:247-251]

    UserNotFound --> Unauthenticated : CICS RETURN\nre-display with 'User not found'\n[app/cbl/COSGN00C.cbl:98-102]

    CredentialCheck --> WrongPassword : RESP=0 but\nSEC-USR-PWD ≠ WS-USER-PWD\n[app/cbl/COSGN00C.cbl:241-246]

    WrongPassword --> Unauthenticated : CICS RETURN\nre-display with 'Wrong Password'\n[app/cbl/COSGN00C.cbl:98-102]

    CredentialCheck --> ReadError : RESP = other (not 0, not 13)\n[app/cbl/COSGN00C.cbl:252-257]

    ReadError --> Unauthenticated : CICS RETURN\nre-display with 'Unable to verify'\n[app/cbl/COSGN00C.cbl:98-102]

    CredentialCheck --> Authenticated : RESP=0 and\nSEC-USR-PWD = WS-USER-PWD\nCOMMAREA populated with identity + role\n[app/cbl/COSGN00C.cbl:224-228]

    Authenticated --> AdminSession : CDEMO-USRTYP-ADMIN\n(SEC-USR-TYPE = 'A')\nCICS XCTL PROGRAM(COADM01C)\n[app/cbl/COSGN00C.cbl:230-234]

    Authenticated --> UserSession : ELSE (any non-'A' value)\nCICS XCTL PROGRAM(COMEN01C)\n[app/cbl/COSGN00C.cbl:235-239]

    Unauthenticated --> Exited : User presses PF3\nCICS SEND TEXT + RETURN (no TRANSID)\n[app/cbl/COSGN00C.cbl:88-90, 162-172]

    Exited --> [*]

    note right of Authenticated
        CDEMO-USER-ID is set BEFORE
        credential check at line 134.
        On failure paths it persists in
        commarea but no downstream program
        receives it (no XCTL).
    end note

    note right of AdminSession
        Control transfers to COADM01C.
        COSGN00C never regains control
        after XCTL.
    end note

    note right of UserSession
        Any SEC-USR-TYPE value other
        than 'A' routes here, including
        unexpected values (no validation).
        ○
    end note
```

**Confidence:** ● for all authentication transitions; ○ for behavior of
unexpected `SEC-USR-TYPE` values (routes to `COMEN01C` without validation)

---

## 5. Rejects (`REJECT-RECORD` / `DALYREJS` GDG)

Rejected transactions are persisted as records in the
`AWS.M2.CARDDEMO.DALYREJS(+1)` GDG generation. Each record is 430 bytes:
the original 350-byte daily transaction + an 80-byte validation trailer.
Written by CBTRN02C only.

```mermaid
stateDiagram-v2
    [*] --> Written : CBTRN02C 2500-WRITE-REJECT-REC\nvalidation failed (reason 100/101/102/103)\n[app/cbl/CBTRN02C.cbl:446-465]

    Written --> [*] : GDG generation ages out\nLIMIT(5) SCRATCH\n[app/jcl/DALYREJS.jcl:24-28]

    note right of Written
        Reason 109 (REWRITE failure) does NOT
        write a reject record — it is set inside
        2000-POST-TRANSACTION after partial posting.
        [app/cbl/CBTRN02C.cbl:554-559]
    end note
```

**Confidence:** ●

---

## Entities considered but excluded

- **User-security record (`SEC-USER-DATA` / `USRSEC` VSAM KSDS):** Read-only
  in the in-scope units. `COSGN00C` reads the record but never writes or
  updates it. The user-administration unit (out of scope) owns the CRUD
  operations on USRSEC. ● [app/cbl/COSGN00C.cbl:211-219]

- **Card cross-reference (`CARD-XREF-RECORD` / `XREF` VSAM KSDS):** Read-only
  in all three in-scope units (lookup by card number or account id). No
  WRITE/REWRITE/DELETE. ● [app/cbl/CBTRN02C.cbl:382-383,
  app/cbl/CBACT04C.cbl:394-395]

- **Disclosure-group rate table (`DIS-GROUP-RECORD` / `DISCGRP` VSAM KSDS):**
  Read-only by CBACT04C. Loaded by JCL DISCGRP (IDCAMS REPRO), not by a
  COBOL program in the in-scope units. ● [app/cbl/CBACT04C.cbl:415-420]

- **Daily transaction feed (`DALYTRAN-RECORD` / `DALYTRAN` flat file):**
  Read-only input to both CBTRN01C and CBTRN02C. No program in the
  in-scope units writes to it. ● [app/cbl/CBTRN02C.cbl:345-369]
