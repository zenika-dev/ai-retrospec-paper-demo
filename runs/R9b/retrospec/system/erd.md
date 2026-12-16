# System ERD — data model of the excavated evidence (Lens 3)

Confidence glyphs per [confidence.md](../../.specify/extensions/retrospec/references/confidence.md):
`●` confirmed (the anchor proves it), `◐` inferred (may be wrong), `○` gap
(needs a human / an unexcavated unit).

## Scope — read this before the diagram

**3 of 15 units are excavated** (Protocol A: `interest-calculation`,
`transaction-posting`, `authentication-and-session`, declared in
`analysis.scope_units`). This diagram covers only the data those three units'
evidence names. Entities of the 12 unexcavated units appear here only where
excavated evidence names them — nothing is invented. Consequences:

- `ACCOUNT-RECORD` (CVACT01Y) and `CARD-XREF-RECORD` (CVACT03Y) are declared in
  copybooks outside the excavated packets (`○`, owning unit `account-management`
  unexcavated); their datasets, keys and used fields are evidenced at usage
  sites and at the programs' FD declarations, which is what is drawn.
- `CUSTOMER-RECORD` (CVCUS01Y) and `CARD-RECORD` (CVACT02Y) are copied into
  `CBTRN01C` but never referenced, and their datasets (`CUSTFILE`, `CARDFILE`)
  are not allocated in any packet JCL [app/cbl/CBTRN01C.cbl:71-84] — they are
  **not** diagrammed (`○`).
- The cluster definitions for `ACCTDATA`, `CARDXREF` and `TCATBALF` live in
  unexcavated units (`○`); only `DISCGRP`, `TRANSACT`, `USRSEC` clusters are
  defined in the excavated JCL.
- Alternate-index paths (`AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH`,
  `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH`) are access paths over the base
  clusters, not separate data entities, and are recorded as attribute/registry
  notes only.

Diagram conventions: entity ids are the **verbatim dataset names** (DSN or GDG
base); the bracketed `["…"]` text is the display label. Attribute types are the
record layouts' PIC clauses with spaces removed for mermaid compatibility
(`PIC 9(11)` → `PIC9(11)`, `PIC S9(09)V99` → `PICS9(09)V99`); the verbatim
layouts are in the registry below. `FILLER` bytes are not diagrammed (keys and
behaviorally significant fields only, per the artifact brief). Every
relationship label carries the anchor that enforces or assumes its
cardinality, or the `◐` glyph where the cardinality is unobserved.

## Entity-relationship diagram

```mermaid
erDiagram
    AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS["account master / ACCOUNT-RECORD"] {
        PIC9(11) ACCT-ID PK "RECORD KEY FD-ACCT-ID [app/cbl/CBTRN02C.cbl:54] [app/cbl/CBACT04C.cbl:86]"
        PIC-unknown ACCT-GROUP-ID "disclosure-group lookup key component [app/cbl/CBACT04C.cbl:210]; PIC ○ CVACT01Y outside packet"
        PIC-unknown ACCT-CURR-BAL "ADD WS-TOTAL-INT at interest posting [app/cbl/CBACT04C.cbl:352]; ADD DALYTRAN-AMT at transaction posting [app/cbl/CBTRN02C.cbl:547]"
        PIC-unknown ACCT-CREDIT-LIMIT "overlimit check [app/cbl/CBTRN02C.cbl:407]"
        PIC-unknown ACCT-CURR-CYC-CREDIT "overlimit arithmetic [app/cbl/CBTRN02C.cbl:403-405]; reset at interest posting [app/cbl/CBACT04C.cbl:353-354]"
        PIC-unknown ACCT-CURR-CYC-DEBIT "overlimit arithmetic [app/cbl/CBTRN02C.cbl:403-405]"
        PIC-unknown ACCT-EXPIRAION-DATE "source spelling; compared to DALYTRAN-ORIG-TS first 10 bytes [app/cbl/CBTRN02C.cbl:414]"
    }
    AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS["transaction master / TRAN-RECORD"] {
        PICX(16) TRAN-ID PK "KEYS(16 0) [app/cpy/CVTRA05Y.cpy:5] [app/jcl/TRANFILE.jcl:53]"
        PICX(02) TRAN-TYPE-CD "'01' on interest rows [app/cbl/CBACT04C.cbl:482]"
        PIC9(04) TRAN-CAT-CD "'05' on interest rows [app/cbl/CBACT04C.cbl:483]"
        PICX(10) TRAN-SOURCE "'System' on interest rows [app/cbl/CBACT04C.cbl:484]"
        PICX(100) TRAN-DESC "'Int. for a/c ' + ACCT-ID on interest rows [app/cbl/CBACT04C.cbl:485-489]"
        PICS9(09)V99 TRAN-AMT "signed, 2 decimals [app/cpy/CVTRA05Y.cpy:10]"
        PIC9(09) TRAN-MERCHANT-ID "[app/cpy/CVTRA05Y.cpy:11]"
        PICX(50) TRAN-MERCHANT-NAME "[app/cpy/CVTRA05Y.cpy:12]"
        PICX(50) TRAN-MERCHANT-CITY "[app/cpy/CVTRA05Y.cpy:13]"
        PICX(10) TRAN-MERCHANT-ZIP "[app/cpy/CVTRA05Y.cpy:14]"
        PICX(16) TRAN-CARD-NUM "[app/cpy/CVTRA05Y.cpy:15]"
        PICX(26) TRAN-ORIG-TS "[app/cpy/CVTRA05Y.cpy:16]"
        PICX(26) TRAN-PROC-TS "alternate index KEYS(26 304) NONUNIQUEKEY [app/cpy/CVTRA05Y.cpy:17] [app/jcl/TRANFILE.jcl:82-91]"
    }
    AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS["transaction-category balance / TRAN-CAT-BAL-RECORD"] {
        PIC9(11) TRANCAT-ACCT-ID PK "key part [app/cpy/CVTRA01Y.cpy:6]"
        PICX(02) TRANCAT-TYPE-CD PK "key part [app/cpy/CVTRA01Y.cpy:7]"
        PIC9(04) TRANCAT-CD PK "key part [app/cpy/CVTRA01Y.cpy:8]"
        PICS9(09)V99 TRAN-CAT-BAL "running balance; ADD DALYTRAN-AMT [app/cpy/CVTRA01Y.cpy:9] [app/cbl/CBTRN02C.cbl:504-510]"
    }
    AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS["disclosure group / DIS-GROUP-RECORD"] {
        PICX(10) DIS-ACCT-GROUP-ID PK "values A000000000, DEFAULT, ZEROAPR [app/cpy/CVTRA02Y.cpy:6] [app/data/ASCII/discgrp.txt:1-51]"
        PICX(02) DIS-TRAN-TYPE-CD PK "[app/cpy/CVTRA02Y.cpy:7]"
        PIC9(04) DIS-TRAN-CAT-CD PK "[app/cpy/CVTRA02Y.cpy:8]"
        PICS9(04)V99 DIS-INT-RATE "annual rate; monthly = rate / 1200 [app/cpy/CVTRA02Y.cpy:9] [app/cbl/CBACT04C.cbl:464-465]"
    }
    AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS["card-account cross-reference / CARD-XREF-RECORD"] {
        PICX(16) FD-XREF-CARD-NUM PK "RECORD KEY [app/cbl/CBACT04C.cbl:71]"
        PIC9(09) FD-XREF-CUST-NUM "customer id; no customer dataset in excavated evidence ○ [app/cbl/CBACT04C.cbl:72]"
        PIC9(11) FD-XREF-ACCT-ID UK "ALTERNATE RECORD KEY, no DUPLICATES clause in CBACT04C ◐ [app/cbl/CBACT04C.cbl:73] [app/cbl/CBACT04C.cbl:38]"
    }
    AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS["user security / SEC-USER-DATA"] {
        PICX(08) SEC-USR-ID PK "KEYS(8,0) [app/cpy/CSUSR01Y.cpy:18] [app/jcl/DUSRSECJ.jcl:65]"
        PICX(20) SEC-USR-FNAME "[app/cpy/CSUSR01Y.cpy:19]"
        PICX(20) SEC-USR-LNAME "[app/cpy/CSUSR01Y.cpy:20]"
        PICX(08) SEC-USR-PWD "plaintext password [app/cpy/CSUSR01Y.cpy:21]"
        PICX(01) SEC-USR-TYPE "A admin / U user, from seed data ◐ [app/cpy/CSUSR01Y.cpy:22] [app/jcl/DUSRSECJ.jcl:35-44]"
    }
    AWS.M2.CARDDEMO.DALYTRAN.PS["daily transaction input / DALYTRAN-RECORD"] {
        PICX(16) DALYTRAN-ID "flat sequential input, no key enforcement [app/cpy/CVTRA06Y.cpy:5]"
        PICX(02) DALYTRAN-TYPE-CD "[app/cpy/CVTRA06Y.cpy:6]"
        PIC9(04) DALYTRAN-CAT-CD "[app/cpy/CVTRA06Y.cpy:7]"
        PICX(10) DALYTRAN-SOURCE "[app/cpy/CVTRA06Y.cpy:8]"
        PICX(100) DALYTRAN-DESC "[app/cpy/CVTRA06Y.cpy:9]"
        PICS9(09)V99 DALYTRAN-AMT "signed; positive = purchase side, negative = refund side ◐ [app/cpy/CVTRA06Y.cpy:10] [app/cbl/CBTRN02C.cbl:548-552]"
        PIC9(09) DALYTRAN-MERCHANT-ID "[app/cpy/CVTRA06Y.cpy:11]"
        PICX(50) DALYTRAN-MERCHANT-NAME "[app/cpy/CVTRA06Y.cpy:12]"
        PICX(50) DALYTRAN-MERCHANT-CITY "[app/cpy/CVTRA06Y.cpy:13]"
        PICX(10) DALYTRAN-MERCHANT-ZIP "[app/cpy/CVTRA06Y.cpy:14]"
        PICX(16) DALYTRAN-CARD-NUM "card under validation [app/cbl/CBTRN02C.cbl:382-383]"
        PICX(26) DALYTRAN-ORIG-TS "expiry string-compare source [app/cbl/CBTRN02C.cbl:414]"
        PICX(26) DALYTRAN-PROC-TS "declared, never referenced by either program [app/cbl/CBTRN02C.cbl:436]"
    }
    AWS.M2.CARDDEMO.SYSTRAN["system transactions GDG (+1) / TRAN-RECORD"] {
        PICX(16) TRAN-ID "PARM-DATE + 6-digit suffix [app/cbl/CBACT04C.cbl:476-480]"
        PICX(02) TRAN-TYPE-CD "'01' [app/cbl/CBACT04C.cbl:482]"
        PIC9(04) TRAN-CAT-CD "'05' [app/cbl/CBACT04C.cbl:483]"
        PICX(10) TRAN-SOURCE "'System' [app/cbl/CBACT04C.cbl:484]"
        PICX(100) TRAN-DESC "'Int. for a/c ' + ACCT-ID [app/cbl/CBACT04C.cbl:485-489]"
        PICS9(09)V99 TRAN-AMT "WS-MONTHLY-INT accumulated per account [app/cbl/CBACT04C.cbl:490]"
        PICX(16) TRAN-CARD-NUM "from the account-to-card AIX read [app/cbl/CBACT04C.cbl:495]"
        PICX(26) TRAN-ORIG-TS "DB2-FORMAT-TS [app/cbl/CBACT04C.cbl:497-498]"
        PICX(26) TRAN-PROC-TS "DB2-FORMAT-TS [app/cbl/CBACT04C.cbl:497-498]"
    }
    AWS.M2.CARDDEMO.DALYREJS["daily rejects GDG (+1) / REJECT-RECORD"] {
        PICX(350) REJECT-TRAN-DATA "verbatim DALYTRAN-RECORD copy [app/cbl/CBTRN02C.cbl:447]"
        PICX(80) VALIDATION-TRAILER "FAIL-REASON 9(04) + DESC X(76); codes 100-109 [app/cbl/CBTRN02C.cbl:176-178] [app/cbl/CBTRN02C.cbl:180-182]"
    }
    AWS.M2.CARDDEMO.DISCGRP.PS["disclosure-group seed (flat, 50-byte rows)"] {
        PICX(10) DIS-ACCT-GROUP-ID "51 seed rows, DIS-GROUP-RECORD layout [app/cpy/CVTRA02Y.cpy:5-9] [app/data/ASCII/discgrp.txt:1-51]"
        PICX(02) DIS-TRAN-TYPE-CD "[app/data/ASCII/discgrp.txt:1-51]"
        PIC9(04) DIS-TRAN-CAT-CD "[app/data/ASCII/discgrp.txt:1-51]"
        PICS9(04)V99 DIS-INT-RATE "zoned decimal, trailing overpunch ◐ [app/data/ASCII/discgrp.txt:1-2]"
    }
    AWS.M2.CARDDEMO.USRSEC.PS["user-security seed (flat, LRECL=80, RECFM=FB)"] {
        PICX(08) SEC-USR-ID "in-stream seed data ◐ [app/jcl/DUSRSECJ.jcl:35-44]"
        PICX(08) SEC-USR-PWD "SEC-USER-DATA layout [app/cpy/CSUSR01Y.cpy:17-23]"
    }
    AWS.M2.CARDDEMO.DALYTRAN.PS.INIT["transaction master initial seed (flat)"]
    AWS.M2.CARDDEMO.TRANSACT.COMBINED["merged transaction history GDG"]
    AWS.M2.CARDDEMO.TRANSACT.BKUP["transaction backup GDG"]
    CARDDEMO-COMMAREA["CICS session context / COCOM01Y, 160 bytes ◐"] {
        PICX(04) CDEMO-FROM-TRANID "'CC00' at sign-on [app/cbl/COSGN00C.cbl:224]"
        PICX(08) CDEMO-FROM-PROGRAM "'COSGN00C' [app/cbl/COSGN00C.cbl:225]"
        PICX(04) CDEMO-TO-TRANID "never set by COSGN00C [app/cpy/COCOM01Y.cpy:23]"
        PICX(08) CDEMO-TO-PROGRAM "never set by COSGN00C [app/cpy/COCOM01Y.cpy:24]"
        PICX(08) CDEMO-USER-ID "authenticated user id [app/cbl/COSGN00C.cbl:226]"
        PICX(01) CDEMO-USER-TYPE "88s CDEMO-USRTYP-ADMIN 'A', CDEMO-USRTYP-USER 'U' [app/cpy/COCOM01Y.cpy:26-28]"
        PIC9(01) CDEMO-PGM-CONTEXT "0 enter, 1 re-enter [app/cpy/COCOM01Y.cpy:29-31]"
        PIC9(09) CDEMO-CUST-ID "declared, unused by COSGN00C; consumers unexcavated ○ [app/cpy/COCOM01Y.cpy:33]"
        PIC9(11) CDEMO-ACCT-ID "declared, unused by COSGN00C; consumers unexcavated ○ [app/cpy/COCOM01Y.cpy:38]"
        PIC9(16) CDEMO-CARD-NUM "declared, unused by COSGN00C; consumers unexcavated ○ [app/cpy/COCOM01Y.cpy:41]"
    }

    AWS.M2.CARDDEMO.DALYTRAN.PS }o--o| AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS : "card-number lookup at validation; reject 100 if absent [app/cbl/CBTRN02C.cbl:382-383] [app/cbl/CBTRN02C.cbl:385-387]"
    AWS.M2.CARDDEMO.DALYTRAN.PS }o--o| AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS : "account read via XREF-ACCT-ID; reject 101 if absent [app/cbl/CBTRN02C.cbl:394] [app/cbl/CBTRN02C.cbl:397-399]"
    AWS.M2.CARDDEMO.DALYTRAN.PS |o--o| AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS : "accepted rows written as master records [app/cbl/CBTRN02C.cbl:564] ◐ reject-or-post exclusivity"
    AWS.M2.CARDDEMO.DALYTRAN.PS ||--o| AWS.M2.CARDDEMO.DALYREJS : "rejected rows copied verbatim with validation trailer [app/cbl/CBTRN02C.cbl:447-448] ◐ exclusive with posting"
    AWS.M2.CARDDEMO.DALYTRAN.PS }o--o| AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS : "accepted rows ADD DALYTRAN-AMT into the (acct,type,cat) balance, created when absent [app/cbl/CBTRN02C.cbl:504-510] [app/cbl/CBTRN02C.cbl:527-528]"
    AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS o|--|| AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS : "each xref row names one account via XREF-ACCT-ID [app/cbl/CBTRN02C.cbl:394]; account-to-card at most one via CBACT04C alternate key without DUPLICATES ◐ [app/cbl/CBACT04C.cbl:38] [app/cbl/CBACT04C.cbl:73]"
    AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS ||--o{ AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS : "one balance row per (account, type, category); key TRANCAT-ACCT-ID = ACCT-ID [app/cbl/CBTRN02C.cbl:469-471]"
    AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS }o--o{ AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS : "rate table shared by ACCT-GROUP-ID, fallback 'DEFAULT' ◐ [app/cbl/CBACT04C.cbl:210] [app/cbl/CBACT04C.cbl:437]"
    AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS }o--o| AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS : "rate per (account-group, type, category); status 23 tolerated then DEFAULT retry ◐ [app/cbl/CBACT04C.cbl:210] [app/cbl/CBACT04C.cbl:422] [app/cbl/CBACT04C.cbl:436-437]"
    AWS.M2.CARDDEMO.SYSTRAN }o--|| AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS : "one interest transaction per account per run ◐ [app/cbl/CBACT04C.cbl:474-498]"
    AWS.M2.CARDDEMO.SYSTRAN }o--o| AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS : "TRAN-CARD-NUM from the account-to-card AIX read [app/cbl/CBACT04C.cbl:394-398] [app/cbl/CBACT04C.cbl:495]"
    AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS }o--o| AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS : "stored TRAN-CARD-NUM validated against XREF-CARD-NUM at posting ◐ [app/cpy/CVTRA05Y.cpy:15] [app/cbl/CBTRN02C.cbl:382-383]"
    AWS.M2.CARDDEMO.DISCGRP.PS ||--|| AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS : "REPRO load; cluster deleted and redefined first [app/jcl/DISCGRP.jcl:54-62] [app/jcl/DISCGRP.jcl:25-27]"
    AWS.M2.CARDDEMO.USRSEC.PS ||--|| AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS : "REPRO load STEP03 [app/jcl/DUSRSECJ.jcl:82-83] [app/jcl/DUSRSECJ.jcl:87]"
    AWS.M2.CARDDEMO.DALYTRAN.PS.INIT ||--|| AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS : "REPRO initial seed into the master ◐ [app/jcl/TRANFILE.jcl:69-70]"
    AWS.M2.CARDDEMO.SYSTRAN |o--|| AWS.M2.CARDDEMO.TRANSACT.COMBINED : "SORTIN merged into COMBINED (+1) [app/jcl/COMBTRAN.jcl:25-26]"
    AWS.M2.CARDDEMO.TRANSACT.BKUP |o--|| AWS.M2.CARDDEMO.TRANSACT.COMBINED : "SORTIN (0) merged [app/jcl/COMBTRAN.jcl:23-24]"
    AWS.M2.CARDDEMO.TRANSACT.COMBINED ||--|| AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS : "REPRO reload of the master ◐ [app/jcl/COMBTRAN.jcl:45-48]"
    CARDDEMO-COMMAREA }o--|| AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS : "sign-on READ by SEC-USR-ID; session carries CDEMO-USER-ID and CDEMO-USER-TYPE [app/cbl/COSGN00C.cbl:212-216] [app/cbl/COSGN00C.cbl:226-227]"
```

## Entity registry (verbatim names and anchors)

| Mermaid entity id | Verbatim record (owner) | Layout anchor | Dataset anchor | Notes |
|---|---|---|---|---|
| `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | `ACCOUNT-RECORD` (CVACT01Y, declaration outside packets ○) | FD `FD-ACCTFILE-REC` `FD-ACCT-ID PIC 9(11)` + `FD-ACCT-DATA PIC X(289)` ● [app/cbl/CBTRN02C.cbl:86-89] [app/cbl/CBACT04C.cbl:84-87] | [app/jcl/POSTTRAN.jcl:39-40] [app/jcl/INTCALC.jcl:33-34] | 300 bytes ◐ arithmetic; cluster definition unexcavated ○; usage-level fields `ACCT-ID`, `ACCT-GROUP-ID`, `ACCT-CURR-BAL`, `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-EXPIRAION-DATE` ● at usage [app/cbl/CBTRN02C.cbl:403-407] [app/cbl/CBTRN02C.cbl:414] [app/cbl/CBACT04C.cbl:210] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | `TRAN-RECORD` (CVTRA05Y, transaction-posting) ● [app/cpy/CVTRA05Y.cpy:2-4] | [app/cpy/CVTRA05Y.cpy:4-18] | [app/jcl/TRANFILE.jcl:49-62] | KSDS `KEYS(16 0)` `RECORDSIZE(350 350)`; AIX on processed timestamp `KEYS(26 304)` `NONUNIQUEKEY` [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANIDX.jcl:25-34] |
| `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | `TRAN-CAT-BAL-RECORD` (CVTRA01Y, interest-calculation) ● [app/cpy/CVTRA01Y.cpy:2-4] | [app/cpy/CVTRA01Y.cpy:5-10] | [app/jcl/POSTTRAN.jcl:41-42] [app/jcl/INTCALC.jcl:27-28] | 17-byte compound key ◐ arithmetic; cluster definition unexcavated ○ |
| `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | `DIS-GROUP-RECORD` (CVTRA02Y, interest-calculation) ● [app/cpy/CVTRA02Y.cpy:2-4] | [app/cpy/CVTRA02Y.cpy:5-10] | [app/jcl/DISCGRP.jcl:36-41] | `KEYS(16 0)` `RECORDSIZE(50 50)`; 51-row effective rate table ● [app/data/ASCII/discgrp.txt:1-51] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | `CARD-XREF-RECORD` (CVACT03Y, declaration outside packets ○) | FD `FD-XREFFILE-REC` ● [app/cbl/CBACT04C.cbl:69-74] [app/cbl/CBTRN02C.cbl:76-79] | [app/jcl/POSTTRAN.jcl:32-33] [app/jcl/INTCALC.jcl:29-32] | 50 bytes ◐ arithmetic; usage-level fields `XREF-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID` ● [app/cbl/CBTRN02C.cbl:382] [app/cbl/CBTRN02C.cbl:394] [app/cbl/CBTRN01C.cbl:238] |
| `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` | `SEC-USER-DATA` (CSUSR01Y, authentication-and-session) ● [app/cpy/CSUSR01Y.cpy:17-23] | [app/cpy/CSUSR01Y.cpy:18-23] | [app/jcl/DUSRSECJ.jcl:64-71] | `KEYS(8,0)` `RECORDSIZE(80,80)`; read through CICS FILE `USRSEC` [app/cbl/COSGN00C.cbl:39] [app/csd/CARDDEMO.CSD:88-89] |
| `AWS.M2.CARDDEMO.DALYTRAN.PS` | `DALYTRAN-RECORD` (CVTRA06Y, transaction-posting) ● [app/cpy/CVTRA06Y.cpy:2-4] | [app/cpy/CVTRA06Y.cpy:4-18] | [app/jcl/POSTTRAN.jcl:30-31] | producer outside the excavated units ○ |
| `AWS.M2.CARDDEMO.SYSTRAN` | `TRAN-RECORD` layout (CVTRA05Y) | [app/cpy/CVTRA05Y.cpy:4-18] | [app/jcl/INTCALC.jcl:37-41] | generation data group; this run creates `(+1)`, `LRECL=350` |
| `AWS.M2.CARDDEMO.DALYREJS` | `REJECT-RECORD` (CBTRN02C) ● [app/cbl/CBTRN02C.cbl:176-178] | [app/cbl/CBTRN02C.cbl:81-84] [app/cbl/CBTRN02C.cbl:180-182] | [app/jcl/POSTTRAN.jcl:34-38] [app/jcl/DALYREJS.jcl:24-28] | GDG `LIMIT(5) SCRATCH`; generations `LRECL=430` (350 + 80) |
| `AWS.M2.CARDDEMO.DISCGRP.PS` | `DIS-GROUP-RECORD` rows | [app/cpy/CVTRA02Y.cpy:5-9] | [app/jcl/DISCGRP.jcl:56-57] | REPRO source for the KSDS [app/jcl/DISCGRP.jcl:54-62] |
| `AWS.M2.CARDDEMO.USRSEC.PS` | `SEC-USER-DATA` rows | [app/cpy/CSUSR01Y.cpy:17-23] | [app/jcl/DUSRSECJ.jcl:46-49] | IEBGENER from in-stream seed ◐ [app/jcl/DUSRSECJ.jcl:35-44] |
| `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` | record layout not stated in the excavated evidence ○ | — | [app/jcl/TRANFILE.jcl:69-70] | REPRO initial seed for the transaction master |
| `AWS.M2.CARDDEMO.TRANSACT.COMBINED` | 350-byte transaction record ◐ (REPRO target is the 350-byte master [app/jcl/TRANFILE.jcl:49-62]) | — | [app/jcl/COMBTRAN.jcl:33-37] | SORT of `TRANSACT.BKUP(0)` + `SYSTRAN(0)`; REPRO source for the master [app/jcl/COMBTRAN.jcl:43-44] |
| `AWS.M2.CARDDEMO.TRANSACT.BKUP` | producer outside the excavated units ○ | — | [app/jcl/COMBTRAN.jcl:23-24] | backup GDG, SORT input as `(0)` |
| `CARDDEMO-COMMAREA` | `CARDDEMO-COMMAREA` (COCOM01Y, authentication-and-session) ● [app/cpy/COCOM01Y.cpy:19] | [app/cpy/COCOM01Y.cpy:19-44] | — | transient CICS session context, 160 bytes ◐; handed to downstream programs via `XCTL`/`RETURN` [app/cbl/COSGN00C.cbl:224-239]; remaining declared fields `CDEMO-CUST-FNAME/MNAME/LNAME` `PIC X(25)`, `CDEMO-ACCT-STATUS` `PIC X(01)`, `CDEMO-LAST-MAP`/`CDEMO-LAST-MAPSET` `PIC X(7)` ● [app/cpy/COCOM01Y.cpy:34-44] |

## Relationship evidence and cardinality honesty

Numbering matches the diagram's order. Crow's-foot markers sit at an entity's
end and count that entity per one instance of the other.

| # | Relationship | Cardinality confidence |
|---|---|---|
| R1 | `DALYTRAN.PS }o--o| CARDXREF` | input → xref: `o|` ● prime-key read at validation, absent ⇒ reject 100 [app/cbl/CBTRN02C.cbl:382-383] [app/cbl/CBTRN02C.cbl:385-387]; xref → many inputs `}o` ◐ (data-dependent) |
| R2 | `DALYTRAN.PS }o--o| ACCTDATA` | `o|` ● account read after the xref by `XREF-ACCT-ID`, absent ⇒ reject 101 [app/cbl/CBTRN02C.cbl:394] [app/cbl/CBTRN02C.cbl:397-399] |
| R3 | `DALYTRAN.PS |o--o| TRANSACT` | accepted → exactly one `WRITE` ● [app/cbl/CBTRN02C.cbl:564]; master row ← ≤1 input row ◐ (INIT seed and COMBINED reload are other sources); per-row reject-or-post exclusivity ◐ |
| R4 | `DALYTRAN.PS ||--o| DALYREJS` | rejected → verbatim copy + trailer ● [app/cbl/CBTRN02C.cbl:447-448]; one record per rejected row ◐ (per-record write in the posting loop [app/cbl/CBTRN02C.cbl:446-465]) |
| R5 | `DALYTRAN.PS }o--o| TCATBALF` | accepted → exactly one balance row ADDed/created ● [app/cbl/CBTRN02C.cbl:469-471] [app/cbl/CBTRN02C.cbl:481-493] [app/cbl/CBTRN02C.cbl:504-510] [app/cbl/CBTRN02C.cbl:527-528]; only accepted rows reach the balance update ◐ |
| R6 | `CARDXREF o|--|| ACCTDATA` | xref → account exactly one ● [app/cbl/CBTRN02C.cbl:394]; account → ≤1 card row ◐ via CBACT04C's alternate key declared without DUPLICATES [app/cbl/CBACT04C.cbl:38] [app/cbl/CBACT04C.cbl:73]; the real AIX definition (`AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH`) is unexcavated ○ |
| R7 | `ACCTDATA ||--o{ TCATBALF` | ● one row per (account, type, category) — key semantics [app/cbl/CBTRN02C.cbl:469-471]; consumed sequentially per account by the interest unit [app/jcl/INTCALC.jcl:27-28] |
| R8 | `ACCTDATA }o--o{ DISCGRP` | ◐ many-to-many through the group code: lookup keyed `ACCT-GROUP-ID` + type + category [app/cbl/CBACT04C.cbl:210], fallback `'DEFAULT'` [app/cbl/CBACT04C.cbl:437]; group-id values inside ACCTDATA unobserved ○ |
| R9 | `TCATBALF }o--o| DISCGRP` | per balance row a rate lookup keyed (account-group, type, category) ● [app/cbl/CBACT04C.cbl:210]; file status `23` tolerated on the first DISCGRP read [app/cbl/CBACT04C.cbl:327-335] [app/cbl/CBACT04C.cbl:422] then DEFAULT retry ◐ [app/cbl/CBACT04C.cbl:436-437]; a balance row with no rate row even after fallback ○ |
| R10 | `SYSTRAN }o--|| ACCTDATA` | each interest transaction names one account ● (`TRAN-DESC` = `'Int. for a/c ' + ACCT-ID` [app/cbl/CBACT04C.cbl:485-489], account `REWRITE` posts `ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352]); one per account per run ◐ (per-account accumulation `WS-TOTAL-INT` + `WS-TRANID-SUFFIX` per write [app/cbl/CBACT04C.cbl:166-173] [app/cbl/CBACT04C.cbl:474-480]) |
| R11 | `SYSTRAN }o--o| CARDXREF` | card number taken from the account→card AIX read ● [app/cbl/CBACT04C.cbl:394-398] [app/cbl/CBACT04C.cbl:495]; behavior when that read misses ○ |
| R12 | `TRANSACT }o--o| CARDXREF` | stored `TRAN-CARD-NUM` ◐ — validated against the xref at posting [app/cbl/CBTRN02C.cbl:382-383]; rows loaded from INIT/COMBINED never pass that validation ○ |
| R13 | `DISCGRP.PS ||--|| DISCGRP` | ● REPRO load, cluster deleted/redefined first [app/jcl/DISCGRP.jcl:54-62] [app/jcl/DISCGRP.jcl:25-27] |
| R14 | `USRSEC.PS ||--|| USRSEC` | ● REPRO STEP03 [app/jcl/DUSRSECJ.jcl:82-83] [app/jcl/DUSRSECJ.jcl:87] |
| R15 | `DALYTRAN.PS.INIT ||--|| TRANSACT` | ● REPRO seed at provisioning [app/jcl/TRANFILE.jcl:69-70]; seed record layout ○ |
| R16 | `SYSTRAN |o--|| COMBINED` | ● SORTIN of COMBTRAN [app/jcl/COMBTRAN.jcl:25-26]; each COMBINED record from exactly one of the two inputs ◐ |
| R17 | `BKUP |o--|| COMBINED` | ● SORTIN `(0)` [app/jcl/COMBTRAN.jcl:23-24]; BKUP producer ○ |
| R18 | `COMBINED ||--|| TRANSACT` | ● REPRO reload of the master [app/jcl/COMBTRAN.jcl:45-48]; COMBINED record layout ◐ |
| R19 | `CARDDEMO-COMMAREA }o--|| USRSEC` | per session context exactly one user record ● (`READ` by `SEC-USR-ID` [app/cbl/COSGN00C.cbl:212-216]; `CDEMO-USER-ID`/`CDEMO-USER-TYPE` set at sign-on [app/cbl/COSGN00C.cbl:226-227]); many sessions per user over time ◐ (pseudo-conversational sign-on [app/cbl/COSGN00C.cbl:23]) |

## Gaps and exclusions (○)

- `CUSTOMER-RECORD` (CVCUS01Y) and `CARD-RECORD` (CVACT02Y): copied into
  `CBTRN01C` ● copy [app/cbl/CBTRN01C.cbl:104] [app/cbl/CBTRN01C.cbl:114], no
  field referenced; `CUSTFILE`/`CARDFILE` datasets not allocated in any packet
  JCL ○ [app/cbl/CBTRN01C.cbl:71-84] — not diagrammed.
- `XREF-CUST-ID` in the cross-reference has no customer entity to point at in
  the excavated evidence ○ (customer-data-management unexcavated).
- Cluster definitions for `ACCTDATA`, `CARDXREF`, `TCATBALF` ○ (owned by
  unexcavated units); the CARDXREF alternate index's real uniqueness ○.
- Producers of `AWS.M2.CARDDEMO.DALYTRAN.PS` and `AWS.M2.CARDDEMO.TRANSACT.BKUP`
  ○; record layouts of `DALYTRAN.PS.INIT` ○ and `TRANSACT.COMBINED` ◐.
- `CARDDEMO-COMMAREA`'s customer/account/card context fields
  (`CDEMO-CUST-ID`, `CDEMO-ACCT-ID`, `CDEMO-CARD-NUM`) are declared
  [app/cpy/COCOM01Y.cpy:33-41] but never set by `COSGN00C`; their consumers are
  unexcavated, so no relationships are drawn from them ○.
- CICS resource bindings (`USRSEC` FILE → DSN [app/csd/CARDDEMO.CSD:88-89],
  transaction `CC00` [app/csd/CARDDEMO.CSD:378-379]) are configuration, not
  record data; the `.CSD` was targeted-read only by the auth unit.
- The password comparison semantics inside `COSGN00C` were not part of the
  excavated data evidence ○; only the `READ` by user id and the session fields
  set after it are anchored here.

Blockers: none. This file was written by the Lens 3 worker from the three
excavated units' data dictionaries, their `entities.md`, and
`retrospec/ledger/canonical.md`; one copybook (`app/cpy/CVTRA06Y.cpy`) was read
directly to anchor its per-field line numbers.
