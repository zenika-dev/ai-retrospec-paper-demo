# ERD — CardDemo (AS-IS)

One `erDiagram` over the entities evidenced by the three in-scope units'
data dictionaries. Glyphs: `●` enforced/assumed in code or JCL with anchor;
`◐` deduced from key composition, not enforced by a visible constraint;
`○` not determinable from the in-scope sources.

```mermaid
erDiagram
    CUSTOMER {
        int9 "FD-CUST-ID PIC 9(09)  ◐ key (never read in scope)"
        "FD-CUST-DATA PIC X(491)"
    }
    CARD {
        x16 "FD-CARD-NUM PIC X(16)  ◐ key (never read in scope)"
        "FD-CARD-DATA PIC X(134)"
    }
    CARD_XREF {
        x16 "FD-XREF-CARD-NUM PIC X(16) - KSDS primary key"
        int9 "FD-XREF-CUST-NUM PIC 9(09)"
        int11 "FD-XREF-ACCT-ID PIC 9(11) - alternate key (AIX)"
        x14 "FD-XREF-FILLER PIC X(14)"
    }
    ACCOUNT {
        int11 "FD-ACCT-ID PIC 9(11) - KSDS key"
        "FD-ACCT-DATA PIC X(289) incl. ACCT-CURR-BAL / CYC-CREDIT / CYC-DEBIT / CREDIT-LIMIT / EXPIRAION"
        "x10 ACCT-GROUP-ID (CVACT01Y, outside packet)"
    }
    DAILY_TRAN {
        x16 "DALYTRAN-ID PIC X(16)"
        "DALYTRAN-TYPE-CD X(02) + CAT-CD 9(04)"
        s9v99 "DALYTRAN-AMT S9(09)V99"
        x16 "DALYTRAN-CARD-NUM PIC X(16) - XREF lookup key"
        x26 "DALYTRAN-ORIG-TS / PROC-TS X(26)"
    }
    TRAN_MASTER {
        x16 "TRAN-ID PIC X(16) - KSDS primary key"
        "TRAN-TYPE-CD X(02) + CAT-CD 9(04)"
        s9v99 "TRAN-AMT S9(09)V99"
        x16 "TRAN-CARD-NUM PIC X(16)"
        x26 "TRAN-PROC-TS X(26) - AIX NONUNIQUEKEY"
    }
    DISCGRP {
        x10 "DIS-ACCT-GROUP-ID X(10) (seed: A000000000 / DEFAULT / ZEROAPR)"
        x2 "DIS-TRAN-TYPE-CD X(02)"
        int4 "DIS-TRAN-CAT-CD 9(04)"
        s9v99 "DIS-INT-RATE S9(04)V99"
    }
    SEC_USER {
        x8 "SEC-USR-ID PIC X(08) - KSDS key"
        "SEC-USR-FNAME / LNAME X(20)"
        x8 "SEC-USR-PWD PIC X(08)  plaintext"
        x1 "SEC-USR-TYPE 'A'/'U'"
    }

    CUSTOMER   ||--o{  CARD_XREF   "owns (FD-XREF-CUST-NUM)  ◐"
    CARD       ||--||  CARD_XREF   "keyed (FD-XREF-CARD-NUM = KSDS key)  ●"
    CARD_XREF  }|--||  ACCOUNT     "points to (FD-XREF-ACCT-ID, AIX non-unique)  ●"
    DAILY_TRAN ||--||  CARD_XREF   "references (DALYTRAN-CARD-NUM -> XREF READ)  ●"
    DAILY_TRAN ||--o{  TRAN_MASTER "posts as accepted (one per accepted record)  ●"
    TRAN_MASTER }|--o| CARD_XREF   "carries (TRAN-CARD-NUM copied from XREF)  ◐"
    ACCOUNT    }|--o|  DISCGRP     "rate via (ACCT-GROUP-ID -> DIS-ACCT-GROUP-ID)  ◐"
    SEC_USER   ||--||  CUSTOMER    "no linkage evidenced  ○"
```

## Cardinality evidence

| relationship | cardinality | evidence |
|---|---|---|
| CARD_XREF → CARD | exactly 1 | `FD-XREF-CARD-NUM PIC X(16)` is the KSDS primary key of `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` [app/cbl/CBACT04C.cbl:37], [app/jcl/INTCALC.jcl:29-32] — card number unique in the store ● |
| CARD_XREF → ACCOUNT | many to 1 | `FD-XREF-ACCT-ID` is the **alternate** key (non-unique AIX path member) [app/cbl/CBACT04C.cbl:38], [app/jcl/INTCALC.jcl:31-32]; looked up to get the account in the XREF READ [app/cbl/CBACT04C.cbl:393-398], account read by `XREF-ACCT-ID` [app/cbl/CBTRN02C.cbl:394] ● |
| CARD_XREF → CUSTOMER | many to 1 | `FD-XREF-CUST-NUM PIC 9(09)` sits inside the xref record [app/cbl/CBACT04C.cbl:69-74]; `XREF-CUST-ID` consumed at [app/cbl/CBTRN01C.cbl:236-238] ●; "exactly one active card per customer" not proven ◐ |
| DAILY_TRAN → CARD_XREF | many to 1 | `DALYTRAN-CARD-NUM` is the XREF lookup key; miss → reject code 100 `INVALID CARD NUMBER FOUND` [app/cbl/CBTRN02C.cbl:382-387], [app/cpy/CVTRA06Y.cpy:4-18] ● |
| DAILY_TRAN → TRAN_MASTER | 1 to 0..1 | one `TRAN-RECORD` written per accepted record [app/cbl/CBTRN02C.cbl:424-444, 562-579]; rejected rows go to `DALYREJS(+1)` instead [app/cbl/CBTRN02C.cbl:446-465] ● |
| TRAN_MASTER key uniqueness | exactly 1 per TRAN-ID | VSAM `KEYS(16 0)` on `TRAN-ID` [app/jcl/TRANFILE.jcl:49-62]; AIX `KEYS(26 304) NONUNIQUEKEY` on `PROC-TS` explicitly non-unique [app/jcl/TRANFILE.jcl:82-92] ● |
| ACCOUNT → DISCGRP | many to 1 (per type/cat) | rate key built `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID` + type/cat, then keyed READ [app/cbl/CBACT04C.cbl:210-213], [app/cbl/CBACT04C.cbl:415-420]; `ACCT-GROUP-ID` lives in `CVACT01Y` outside the in-scope packet ○ — "many accounts per group" ◐ |
| SEC_USER → session | exactly 1 row per user ID | `KEYS(8 0)` KSDS on `SEC-USR-ID` [app/jcl/DUSRSECJ.jcl:64-73]; keyed `CICS READ` RIDFLD `WS-USER-ID` [app/cbl/COSGN00C.cbl:211-219] ● |
| ACCOUNT balance rewrite | 1 account row mutated | `REWRITE ACCOUNT-RECORD` after the per-month interest accrual [app/cbl/CBACT04C.cbl:356] (context [app/cbl/CBACT04C.cbl:291]); balance += amt per post [app/cbl/CBTRN02C.cbl:545-560] ● |
| SEC_USER ↔ CUSTOMER | none | no field or join links a credential row to a customer in any in-scope artifact ○ |
| CARD / CUSTOMER masters | unverifiable | `CUSTOMER-FILE`/`CARD-FILE` FDs declared but OPENed never READ [app/cbl/CBTRN01C.cbl:155-197] — no constraint enforceable in scope ○ |
