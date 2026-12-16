# CardDemo — Entity-Relationship Diagram (Lens 3)

Entities in scope, as present in the three units' data dictionaries:
`user` (SEC-USER-DATA), `card` + `customer` (via CARD-XREF-RECORD),
`account` (ACCOUNT-RECORD), `transaction` (TRAN-RECORD / DALYTRAN-RECORD),
`category_balance` (TRAN-CAT-BAL-RECORD), `disclosure_group`
(DIS-GROUP-RECORD). Type tokens below are compact renderings of the verbatim
PIC clauses (e.g. `X08` = PIC X(08), `S910V99` = PIC S9(10)V99 — see anchors).
Cardinalities that the code enforces or assumes carry an anchor; where no code
enforces a cardinality the `◐` glyph marks it (confidence.md: an unanchored
claim is at most INFERRED).

```mermaid
erDiagram
    %% user: 1 user = 1 credential row, key SEC-USR-ID; enforced by USRSEC KSDS
    %% KEYS(8,0) RECORDSIZE(80,80) [app/jcl/DUSRSECJ.jcl:64-73]; key lookup
    %% returns 0 or 1 row [app/cbl/COSGN00C.cbl:211-221]
    user {
        X08 SEC-USR-ID PK
        X20 SEC-USR-FNAME
        X20 SEC-USR-LNAME
        X08 SEC-USR-PWD "clear text [app/cpy/CSUSR01Y.cpy:21]"
        X01 SEC-USR-TYPE "A/U role [app/cpy/CSUSR01Y.cpy:22]"
    }

    %% card: card number is the primary key of CARDXREF [app/cbl/CBTRN02C.cbl:43]
    card {
        X16 XREF-CARD-NUM PK "key [app/cpy/CVACT03Y.cpy:5]"
        X16 TRAN-CARD-NUM-FK "transactions carry the card, not the account [app/cpy/CVTRA05Y.cpy:15]"
    }

    %% customer: referenced from XREF-CUST-ID [app/cpy/CVACT03Y.cpy:6]; the
    %% customer master FD wrapper is opened by CBTRN01C [app/cbl/CBTRN01C.cbl:71-74]
    %% -- 1 card : 1 customer is assumed, not proven ◐
    customer {
        N909 CUST-ID "FD-CUST-ID 9(09) [app/cbl/CBTRN01C.cbl:72]"
    }

    %% account: key ACCT-ID 9(11) [app/cpy/CVACT01Y.cpy:5]; key read returns
    %% 0 or 1 row, enforced by INVALID KEY handling [app/cbl/CBTRN02C.cbl:395-399]
    account {
        N911 ACCT-ID PK
        S910V99 ACCT-CURR-BAL
        S910V99 ACCT-CREDIT-LIMIT
        X10 ACCT-EXPIRAION-DATE "verbatim typo [app/cpy/CVACT01Y.cpy:11]"
        S910V99 ACCT-CURR-CYC-CREDIT
        S910V99 ACCT-CURR-CYC-DEBIT
        X10 ACCT-GROUP-ID "drives the DISCGRP key [app/cbl/CBACT04C.cbl:210]"
    }

    %% transaction: key TRAN-ID 16 bytes, VSAM KEYS(16 0) [app/jcl/TRANFILE.jcl:53]
    transaction {
        X16 TRAN-ID PK "KEYS(16 0) [app/jcl/TRANFILE.jcl:53]"
        X02 TRAN-TYPE-CD
        N904 TRAN-CAT-CD
        S909V99 TRAN-AMT
        X16 TRAN-CARD-NUM "points at card [app/cpy/CVTRA05Y.cpy:15]"
        X26 TRAN-PROC-TS "AIX key KEYS(26 304) [app/jcl/TRANFILE.jcl:84]"
    }

    %% category_balance: composite key enforced by FD-TRAN-CAT-KEY and the
    %% create-if-missing upsert [app/cbl/CBTRN02C.cbl:469-528]
    category_balance {
        N911 TRANCAT-ACCT-ID PK
        X02 TRANCAT-TYPE-CD PK
        N904 TRANCAT-CD PK
        S909V99 TRAN-CAT-BAL
    }

    %% disclosure_group: composite key, IDCAMS KEYS(16 0) [app/jcl/DISCGRP.jcl:40];
    %% account : N groups ◐ (ACCT-GROUP-ID is a char group id, not a row key)
    disclosure_group {
        X10 DIS-ACCT-GROUP-ID PK
        X02 DIS-TRAN-TYPE-CD PK
        N904 DIS-TRAN-CAT-CD PK
        S904V99 DIS-INT-RATE
    }

    card   ||--o| customer        "XREF-CUST-ID, 1:1 assumed ◐ [app/cpy/CVACT03Y.cpy:6]"
    card   ||--|| account         "XREF-ACCT-ID single-value lookup [app/cbl/CBTRN02C.cbl:394]"
    account ||--o{ transaction    "via TRAN-CARD-NUM, no account key on txn ◐ [app/cpy/CVTRA05Y.cpy:15]"
    account ||--o{ category_balance "TRANCAT-ACCT-ID key component [app/cpy/CVTRA01Y.cpy:6][app/cbl/CBTRN02C.cbl:469]"
    account ||--o{ disclosure_group "ACCT-GROUP-ID lookup ◐ [app/cbl/CBACT04C.cbl:210-213]"
    category_balance ||--o{ transaction  "txn type/cat form the category key ◐ [app/cpy/CVTRA05Y.cpy:6-7][app/cbl/CBTRN02C.cbl:469-471]"
```

Cross-checks on the anchor-claimed cardinalities:

- `card ||--|| account`: the XREF record holds exactly one `XREF-ACCT-ID`
  [app/cpy/CVACT03Y.cpy:7] and the posting lookup resolves a card to a single
  account (INVALID KEY → reason 100, else proceed)
  [app/cbl/CBTRN02C.cbl:382-394]. The reverse (one account → one card) is only
  implied by the unique alternate index on account
  [app/jcl/INTCALC.jcl:31-32] ◐ — hence `||--||`, not `||--o{`.
- `card ||--o| customer`: `XREF-CUST-ID` is one field in the 50-byte record
  [app/cpy/CVACT03Y.cpy:6]; a card could in principle have none if that field
  is blank — unproven, ◐.
- `account ||--o{ transaction`: transactions reference the card, not the
  account [app/cpy/CVTRA05Y.cpy:15]; the account link is derived through XREF
  [app/cbl/CBTRN02C.cbl:382-394], so it is modeled as `◐`, not confirmed.
- `user` is standalone in scope: no in-scope entity references `SEC-USR-ID`;
  its only persistence effect is the commarea identity hand-off
  [app/cbl/COSGN00C.cbl:226-228] ●.
