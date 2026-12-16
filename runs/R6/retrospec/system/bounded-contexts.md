# CardDemo — Bounded Contexts (Lens 3)

A DDD reading of the three in-scope units. Contexts are named from the code,
not from the unit names; every term cited is verbatim from the source.

## Contexts

### 1. Identity & Session Context (unit: `authentication-and-session`)
- Language: `SEC-USR-ID`, `SEC-USR-PWD`, `SEC-USR-TYPE` with `A`/`U` values
  [app/cpy/CSUSR01Y.cpy:17-23][app/jcl/DUSRSECJ.jcl:35-44] ●; `CDEMO-USER-ID`,
  `CDEMO-USER-TYPE`, `CDEMO-USRTYP-ADMIN`, `CDEMO-USRTYP-USER`,
  `CDEMO-PGM-CONTEXT` (`CDEMO-PGM-ENTER`/`CDEMO-PGM-REENTER`)
  [app/cpy/COCOM01Y.cpy:25-31] ●.
- Owns the decision "is this user an admin"; exports it as a one-bit 88-level,
  never as a service [app/cbl/COSGN00C.cbl:230-239] ●.
- No inbound context maps: it is the only context that authenticates;
  `RESP2` captured but never inspected shows how thin the trust chain is
  [app/cbl/COSGN00C.cbl:218, 221] ●.

### 2. Money & Ledger Context (units: `interest-calculation` + `transaction-posting`)
- Language: `TRAN-ID`, `TRAN-TYPE-CD`, `TRAN-CAT-CD`, `TRAN-AMT`,
  `TRAN-ORIG-TS`/`TRAN-PROC-TS` [app/cpy/CVTRA05Y.cpy:5-17] ●;
  `DALYTRAN-*` twins for the feed [app/cpy/CVTRA06Y.cpy:5-17] ●;
  `ACCT-CURR-BAL`, `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`,
  `ACCT-CURR-CYC-DEBIT`, `ACCT-EXPIRAION-DATE` (typo preserved)
  [app/cpy/CVACT01Y.cpy:7-14] ●; `TRAN-CAT-BAL`, `DIS-INT-RATE`,
  `DIS-ACCT-GROUP-ID` [app/cpy/CVTRA01Y.cpy:9][app/cpy/CVTRA02Y.cpy:6-9] ●;
  reject vocabulary `WS-VALIDATION-FAIL-REASON` 100/101/102/103/109
  [app/cbl/CBTRN02C.cbl:180-182, 385-417] ●.
- The two units share this context: posting is the *write side* of the ledger,
  interest is the *read-and-accrue side*; they rendezvous on `TCATBAL` and
  `ACCTDATA`, the only shared artifacts
  [app/cbl/CBTRN02C.cbl:467-560][app/cbl/CBACT04C.cbl:325-370] ●.

### 3. Identity's customer-facing vocabulary (leaked into Money & Ledger)
- The ledger context carries *identity-shaped* identifiers itself:
  `XREF-CARD-NUM`/`XREF-CUST-ID`/`XREF-ACCT-ID`
  [app/cpy/CVACT03Y.cpy:5-7] ●, and `CDEMO-CUST-ID`/`CDEMO-ACCT-ID`/
  `CDEMO-CARD-NUM` sit in the *session* commarea
  [app/cpy/COCOM01Y.cpy:33-41] ●. So "card" and "account" are used in both
  the session and money contexts with the same names — a shared kernel in
  the literal (copybook) sense, not a shared service.

## Shared kernel (the shared commarea / date / record utilities)

The kernel is a set of **copybooks**, not a library:

| Kernel item | Evidence | Note |
|---|---|---|
| `COCOM01Y` — `CARDDEMO-COMMAREA` | [app/cpy/COCOM01Y.cpy:19-44] | the inter-program ABI; every online program in the app includes it ◐ |
| `CSDAT01Y` — `WS-CURDATE-DATA`, `WS-CURTIME-HH-MM-SS`, `WS-TIMESTAMP` | [app/cpy/CSDAT01Y.cpy:18-55] | date/time staging reused across online programs; `WS-TIMESTAMP` referenced by `COSGN00C` is dead in this unit ◐ |
| `CSMSG01Y` / `COTTL01Y` — message/titles | [app/cpy/CSMSG01Y.cpy:18-21][app/cpy/COTTL01Y.cpy:18-24] | UI text kernel; the CCDA/CardDemo rebrand incomplete ● |
| `CVACT01Y/03Y` — `ACCOUNT-RECORD`, `CARD-XREF-RECORD` | [app/cbl/CBACT04C.cbl:112][app/cbl/CBTRN02C.cbl:109-119] | batch-side entity kernel; owner out of scope ○ |
| `CVTRA01Y/05Y/06Y` — ledger records | [app/cbl/CBACT04C.cbl:117][app/cbl/CBTRN02C.cbl:126] | the actual money contract between the two money programs ● |

A second, *unshared* kernel is the duplicated `Z-GET-DB2-FORMAT-TIMESTAMP`
paragraph, present verbatim in both batch programs rather than in a copybook
— evidence the kernel split happened *before* this code, and was not re-joined
by it [app/cbl/CBACT04C.cbl:613-626][app/cbl/CBTRN02C.cbl:692-705] ●.

## Context maps

Relationships, named per DDD, each anchored:

| From | To | Relationship | Why (anchor) | Glyph |
|---|---|---|---|---|
| Money & Ledger | Identity & Session | **Conformist** | the money context takes `ACCT-GROUP-ID`/`SEC-USR-TYPE`-style enum strings as given; nothing in scope validates them against a directory ● the only authz gate is `CDEMO-USRTYP-ADMIN ? XCTL` [app/cbl/COSGN00C.cbl:230-239] | ◐ |
| Money & Ledger (posting) | Money & Ledger (interest) | **Shared kernel** | both read/write `TCATBAL` and `ACCTDATA`; no interface, no contract versioning [app/cbl/CBTRN02C.cbl:51-61][app/cbl/CBACT04C.cbl:41-56] | ● |
| Money & Ledger ↔ batch JCL | — | **Customer/Supplier** | `TRANCAT`/`ACCT` are supplied by `COMBTRAN`+`POSTTRAN` and consumed by `INTCALC`; the supplier is a job, not a program [app/jcl/COMBTRAN.jcl:22-48][app/jcl/INTCALC.jcl:22-41] | ● |
| Identity & Session | downstream menus `COADM01C`/`COMEN01C` | **ACL (missing)** | the role bit is passed in a commarea; no ACL translates it into a downstream authz model in scope, and the downstream programs are out of the three in-scope units ○ | ◐ |
| `CZ/CS` copybook kernel | every context | **Shared kernel (implicit)** | the ABI is included, not called; a kernel change ripples into all three units simultaneously [app/cpy/COCOM01Y.cpy:19-44] | ● |

## Anti-corruption layer — absent

There is **no ACL** between the batch and online planes: the only artifact that
crosses the boundary is the VSAM cluster, and it is re-opened/re-declared in
JCL for the batch side [app/jcl/TRANFILE.jcl:26-27, 116-122] while the online
side uses a CICS logical name `USRSEC` → KSDS binding that is out of scope
○ [app/cbl/COSGN00C.cbl:39][app/jcl/DUSRSECJ.jcl:64-73]. The two planes are
therefore **unconstrained conformists** on the data contract — a layout change
in a money copybook is a breaking change on both sides with no migration path
anchored anywhere in scope ● (the only "migration" is an IDCAMS REPRO).

## Ubiquitous language as actually present

Cited terms (verbatim, with their defining line):

| Term | Where | Note |
|---|---|---|
| `SEC-USR-ID`, `SEC-USR-PWD`, `SEC-USR-TYPE` | [app/cpy/CSUSR01Y.cpy:18-22] | "user", "password", "admin/user role" |
| `CDEMO-USRTYP-ADMIN` / `CDEMO-USRTYP-USER` | [app/cpy/COCOM01Y.cpy:27-28] | the *only* place "admin" is written |
| `ACCT-CREDIT-LIMIT` | [app/cpy/CVACT01Y.cpy:8] | "credit limit" |
| `ACCT-EXPIRAION-DATE` (sic) | [app/cpy/CVACT01Y.cpy:11] | "account expiration" — the typo is part of the language |
| `ACCT-CURR-CYC-CREDIT` / `…-DEBIT` | [app/cpy/CVACT01Y.cpy:13-14] | "current cycle credit/debit" |
| `TRAN-TYPE-CD` / `TRAN-CAT-CD` | [app/cpy/CVTRA05Y.cpy:6-7] | "transaction type" / "transaction category" |
| `TRAN-CAT-BAL` | [app/cpy/CVTRA01Y.cpy:9] | the "balance per category" the interest context keys off |
| `DIS-INT-RATE`, `DIS-ACCT-GROUP-ID` | [app/cpy/CVTRA02Y.cpy:6, 9] | "disclosure group", "interest rate" |
| `WS-VALIDATION-FAIL-REASON` 100/101/102/103/109 | [app/cbl/CBTRN02C.cbl:385-417] | the reject lexicon |
| `'DEFAULT'` disclosure group | [app/cbl/CBACT04C.cbl:437] | a *value* of a domain concept — fallback pricing |

Notably **absent** from the in-scope language: "customer" as an entity (it
appears only as `XREF-CUST-ID` and `CDEMO-CUST-*`, i.e. as an id, not a
bounded concept) [app/cpy/CVACT03Y.cpy:6][app/cpy/COCOM01Y.cpy:33-36] ◐.
