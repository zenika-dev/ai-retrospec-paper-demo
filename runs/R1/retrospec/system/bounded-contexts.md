# CardDemo — bounded contexts and context map (DDD reading)

> ## ▲ COVERAGE — READ THIS FIRST
>
> **This context map is derived from 3 of the 15 analysis units. It is partial
> by construction.**
>
> | | Units |
> |---|---|
> | **Excavated** (source read end to end, `●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> The twelve unexcavated units are **drawn on the map as known-but-unanalysed
> contexts**, never omitted. An omitted box would read "this context does not
> exist", which would be false: `retrospec/ledger/units.json` names every one of
> them, with its files. Nothing about an unexcavated context is asserted `●`;
> everything is `◐` (inferred from declaration files — CSD, DDL, DBD, copybook
> headers, scheduler exports) or `○` (gap).
>
> Consequently **the relationship arrows between an excavated and an
> unexcavated context are candidates, not verdicts**, and three quarters of the
> context map's edges are simply not yet known. **Regenerate this file when
> excavation completes.**

`●` CONFIRMED · `◐` INFERRED · `○` GAP. Every claim carries an anchor
`[path:Lstart-Lend]`. Vocabulary is verbatim from `retrospec/ledger/canonical.md`
— no term below was invented, normalised or de-typo'd.

---

## 1. Context map

```mermaid
flowchart TB
    subgraph EXC["EXCAVATED CONTEXTS (● evidence)"]
        TP["Transaction Posting<br/>CBTRN02C, CBTRN01C"]
        IC["Interest Accrual<br/>CBACT04C"]
        IDS["Identity and Session<br/>COSGN00C"]
    end

    SK["SHARED KERNEL<br/>CVACT01Y, CVACT03Y, CVTRA01Y, CVTRA05Y<br/>over ACCTDATA, CARDXREF, TCATBALF, TRANSACT"]
    SKO["ONLINE SHARED KERNEL<br/>COCOM01Y CARDDEMO-COMMAREA"]
    RATE["Rate Reference<br/>DISCGRP.VSAM.KSDS, no program"]
    SEC["Security Reference<br/>USRSEC.VSAM.KSDS, no program"]

    TP --> SK
    IC --> SK
    TP -->|"supplier: TCATBALF rows"| IC
    IC -->|"supplier: SYSTRAN GDG then COMBTRAN REPRO"| TP
    RATE -->|"conformist: whole-table REPRO"| IC
    SEC -->|"conformist: whole-file REPRO"| IDS
    IDS --> SKO

    subgraph UNX["NOT EXCAVATED (◐ declarations only, ○ behaviour)"]
        MENU["menu-navigation"]
        UADM["user-administration"]
        ACCT["account-management"]
        CARD["card-management"]
        TINQ["transaction-inquiry"]
        BILL["bill-payment"]
        CUST["customer-data-management"]
        TTYP["transaction-type-reference"]
        AUTHZ["authorization-processing"]
        STMT["statements"]
        RPT["reporting"]
        ORCH["batch-orchestration"]
    end

    SKO -.->|"conformist, XCTL with commarea"| MENU
    SKO -.->|"conformist, XCTL with commarea"| UADM
    SKO -.-> ACCT
    SKO -.-> CARD
    SKO -.-> TINQ
    SKO -.-> BILL
    SK -.-> ACCT
    SK -.-> CARD
    SK -.-> CUST
    SK -.-> TINQ
    SK -.-> STMT
    SK -.-> RPT
    TTYP -.->|"duplicate model, no translation"| SK
    AUTHZ -.->|"separate ways: own CSD, DB2 + IMS + MQ"| SK
    ORCH -.->|"run order lives only here"| TP
    ORCH -.-> IC
```

`◐` Dotted edges touch an unexcavated context and are inferred from declaration
files only. `●` Solid edges are proven in excavated source; their anchors are in
§3 and §4.

---

## 2. The contexts

### 2.1 Excavated contexts

| Context | Unit | Core concern | Store it owns | Evidence |
|---|---|---|---|---|
| **Transaction Posting** | `transaction-posting` | validate the daily feed, move money, emit rejects | `DALYREJS` GDG (sole writer) | `●` [app/cbl/CBTRN02C.cbl:23], [app/cbl/CBTRN02C.cbl:451] |
| **Interest Accrual** | `interest-calculation` | accrue monthly interest per (account, type, category), reset the cycle buckets | `SYSTRAN` GDG (sole writer) | `●` [app/cbl/CBACT04C.cbl:23], [app/jcl/INTCALC.jcl:37-41] |
| **Identity and Session** | `authentication-and-session` | verify a credential, stamp a role byte, hand over the session context | `USRSEC.VSAM.KSDS` (sole reader) | `●` [app/cbl/COSGN00C.cbl:23], [app/cbl/COSGN00C.cbl:211-219] |

`●` **No excavated context owns the entity it mutates most.** Posting and
Interest both `REWRITE` `ACCOUNT-RECORD` [app/cbl/CBTRN02C.cbl:554],
[app/cbl/CBACT04C.cbl:356] and both `WRITE` `TRAN-RECORD`
[app/cbl/CBTRN02C.cbl:564], [app/cbl/CBACT04C.cbl:500]. In DDD terms the
aggregate root has no owning context — it lives in the shared kernel, §3.

### 2.2 Contexts known to exist but not yet analysed

`◐` Every row is evidenced by a declaration file; **no behaviour is claimed**.
Absence of detail here means *not yet analysed*, not *empty*.

| Context | Unit | Declaration evidence | What is unknown |
|---|---|---|---|
| Menu / navigation | `menu-navigation` | `◐` [app/csd/CARDDEMO.CSD:399-401] | `○` everything it does with `CARDDEMO-COMMAREA` |
| User administration | `user-administration` | `◐` [app/csd/CARDDEMO.CSD:327-329] | `○` whether it rewrites `USRSEC`, i.e. whether Security Reference has a second writer |
| Account management | `account-management` | `◐` [app/csd/CARDDEMO.CSD:306-308], [app/csd/CARDDEMO.CSD:317-319] | `○` the online mutation path on `ACCOUNT-RECORD` |
| Card management | `card-management` | `◐` [app/csd/CARDDEMO.CSD:357-359], [app/csd/CARDDEMO.CSD:367-369] | `○` who writes `CARD-XREF-RECORD` — the excavated set has no writer |
| Transaction inquiry | `transaction-inquiry` | `◐` [app/csd/CARDDEMO.CSD:419-421] | `○` the online reader of the transaction master |
| Bill payment | `bill-payment` | `◐` [app/csd/CARDDEMO.CSD:337-339] | `○` a second online money-moving path |
| Customer data management | `customer-data-management` | `◐` [app/cpy/CVCUS01Y.cpy:4-23] | `○` the whole customer lifecycle |
| Transaction type reference | `transaction-type-reference` | `◐` [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3], [app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:1-7] | `○` which of the DB2 and VSAM twins is authoritative |
| Authorization processing | `authorization-processing` | `◐` [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-59], [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41] | `○` the only MQ and IMS code in the estate is unread |
| Statements | `statements` | `◐` [app/cpy/CUSTREC.cpy:4-23] | `○` its reads over the transaction master |
| Reporting | `reporting` | `◐` [app/csd/CARDDEMO.CSD:409-411], [app/cpy/CVTRA07Y.cpy:1-10] | `○` |
| Batch orchestration | `batch-orchestration` | `◐` [app/scheduler/CardDemo.ca7:18-48], [app/scheduler/CardDemo.controlm:3-30] | `○` which scheduler export is authoritative |

---

## 3. The shared kernel

`●` **The shared kernel of this system is a set of copybooks, not a library and
not a service.** There is no DDL for the VSAM estate; the record layout *is* the
copybook, and the same copybook text is `COPY`d into each program that touches
the file.

| Kernel copybook | Entity | Copied by Posting | Copied by Interest |
|---|---|---|---|
| `CVACT01Y` | `ACCOUNT-RECORD` [app/cpy/CVACT01Y.cpy:4-17] | `●` [app/cbl/CBTRN02C.cbl:121] | `●` [app/cbl/CBACT04C.cbl:112] |
| `CVACT03Y` | `CARD-XREF-RECORD` [app/cpy/CVACT03Y.cpy:4-8] | `●` [app/cbl/CBTRN02C.cbl:112] | `●` [app/cbl/CBACT04C.cbl:102] |
| `CVTRA01Y` | `TRAN-CAT-BAL-RECORD` [app/cpy/CVTRA01Y.cpy:4-10] | `●` [app/cbl/CBTRN02C.cbl:126] | `●` [app/cbl/CBACT04C.cbl:97] |
| `CVTRA05Y` | `TRAN-RECORD` [app/cpy/CVTRA05Y.cpy:4-18] | `●` [app/cbl/CBTRN02C.cbl:107] | `●` [app/cbl/CBACT04C.cbl:117] |

`●` A fifth copybook, `COCOM01Y`, is the **online** shared kernel: its own header
calls it the "Communication area for CardDemo application programs"
[app/cpy/COCOM01Y.cpy:1-44], and the sign-on copies it
[app/cbl/COSGN00C.cbl:48] and passes it on every handover
[app/cbl/COSGN00C.cbl:233], [app/cbl/COSGN00C.cbl:238].

### 3.1 The kernel is violated — `TRAN-ID`, one key, two generation rules

`●` **This is the shared kernel's integrity problem, and it is literal, not
theoretical.** `CVTRA05Y` declares `TRAN-ID PIC X(16)`
[app/cpy/CVTRA05Y.cpy:5] and the cluster is keyed `KEYS(16 0)` on it
[app/jcl/TRANFILE.jcl:53]. Both excavated contexts write that record into the
same cluster, under **two incompatible rules**:

- `●` **Interest Accrual mints it**: `STRING PARM-DATE, WS-TRANID-SUFFIX
  DELIMITED BY SIZE INTO TRAN-ID` — a run date plus a 6-digit in-run sequence
  [app/cbl/CBACT04C.cbl:473-480].
- `●` **Transaction Posting copies it**: `MOVE DALYTRAN-ID TO TRAN-ID` — whatever
  the upstream feed supplied, verbatim [app/cbl/CBTRN02C.cbl:425],
  [app/cpy/CVTRA06Y.cpy:5].

`●` The canonical ledger records the pair as a **DISAGREE**, kept side by side
and deliberately not merged (`retrospec/ledger/canonical.md`, *Cross-unit name
conflicts*). The consequence, stated in the source's own terms: the transaction
master holds **two id families with no shared format guarantee**, and the
two families are merged by key order in a single `SORT FIELDS=(TRAN-ID,A)` with
no de-duplication and no discriminator [app/jcl/COMBTRAN.jcl:22-31].

`●` Neither context validates the other's ids: the poster never reads the master
before writing — it opens it `OUTPUT` [app/cbl/CBTRN02C.cbl:256] — so a
collision between a minted id and a fed id is discovered, if at all, as a VSAM
duplicate-key abend after both balances have already moved
[app/cbl/CBTRN02C.cbl:566-578]. Debt item **D-22** of
`retrospec/system/architecture.md`.

`◐` In DDD terms this is a shared kernel with **no shared invariant owner**: the
two teams share the type and share nothing about its meaning. A kernel that
guarantees a layout but not the identity rule guarantees the wrong half.

### 3.2 The kernel is violated a second time — `CDEMO-CARD-NUM`, one concept, two types

`●` The card number is `PIC X(16)` on every record of the batch kernel
[app/cpy/CVACT03Y.cpy:5], [app/cpy/CVTRA05Y.cpy:15], [app/cpy/CVTRA06Y.cpy:15]
— and `PIC 9(16)`, **numeric**, on the online session context
[app/cpy/COCOM01Y.cpy:41]. `retrospec/ledger/canonical.md` records it as a
cross-unit **DISAGREE** ("a genuine type disagreement across the estate, not a
naming one").

`●` **There is no anti-corruption layer between them.** The sign-on performs one
file operation and no translation of any kind [app/cbl/COSGN00C.cbl:72-257]; the
commarea is passed through untouched at handover [app/cbl/COSGN00C.cbl:233]. `○`
Which online program first moves a card number into that field, and whether it
pads, justifies or blows up on a non-numeric card, is in an unexcavated context.

### 3.3 A third kernel weakness — every record is declared twice

`●` Each program re-declares the same bytes a second time as an `FD`
key-plus-blob view alongside the copybook [app/cbl/CBTRN02C.cbl:66-97],
[app/cbl/CBACT04C.cbl:62-92]. `●` The two declarations of `FD-ACCT-DATA` inside
one program disagree on length — `PIC X(289)` in the account FD against
`PIC X(334)` in the transaction FD [app/cbl/CBTRN01C.cbl:89],
[app/cbl/CBTRN01C.cbl:94]. Debt item **D-28**.

---

## 4. Context relationships

Each row names the DDD pattern, then the anchor that proves the mechanism.

| Upstream | Downstream | Pattern | Mechanism and evidence |
|---|---|---|---|
| Interest Accrual | Transaction Posting | `●` **Shared Kernel** | Four copybooks and four clusters copied into both [app/cbl/CBACT04C.cbl:97-117], [app/cbl/CBTRN02C.cbl:107-126]; no interface, no adapter |
| Transaction Posting | Interest Accrual | `●` **Customer / Supplier** (upstream = Posting) | Posting creates and accumulates `TRAN-CAT-BAL-RECORD` rows [app/cbl/CBTRN02C.cbl:503-528]; the interest run reads that file sequentially as its *driver* [app/cbl/CBACT04C.cbl:236] |
| Interest Accrual | Transaction Posting | `●` **Customer / Supplier** (upstream = Interest) | Interest writes `SYSTRAN(+1)` [app/jcl/INTCALC.jcl:37-41], the posting unit's `COMBTRAN` job reads `SYSTRAN(0)`, sorts it with the backup and REPROs the result into the master [app/jcl/COMBTRAN.jcl:22-48] |
| Rate Reference | Interest Accrual | `●` **Conformist** | The rate table has no program and no API; `DISCGRP` deletes, redefines and REPROs it wholesale [app/jcl/DISCGRP.jcl:36-61] and the interest run reads it by key, falling back to the hard-coded literal `'DEFAULT'` when the key misses [app/cbl/CBACT04C.cbl:416], [app/cbl/CBACT04C.cbl:437] |
| Security Reference | Identity and Session | `●` **Conformist** | `DUSRSECJ` deletes, redefines and REPROs the entire user population from in-stream JCL data [app/jcl/DUSRSECJ.jcl:58-88]; the sign-on conforms to the 80-byte layout and can express nothing the layout does not carry [app/cpy/CSUSR01Y.cpy:17-23] |
| Identity and Session | every online context | `●` **Conformist / Published Language** (the commarea *is* the language) | `EXEC CICS XCTL … COMMAREA(CARDDEMO-COMMAREA)` to `'COADM01C'` or `'COMEN01C'` [app/cbl/COSGN00C.cbl:230-239]; the downstream program inherits the struct and must conform to it byte for byte [app/cpy/COCOM01Y.cpy:19-44] |
| Identity and Session | the whole batch half | `●` **Separate Ways** | Zero name overlap: `retrospec/ledger/canonical.md` records **0 cross-unit name conflicts** for this unit against the 84 pre-existing entries. The security record carries no customer, account or card identifier at all [app/cpy/CSUSR01Y.cpy:17-23] |
| Transaction Posting | the CICS region | `●` **Shared-database handover, hostile** | The posting unit's own JCL issues `CEMT SET FIL(TRANSACT) CLO` against region `CICSAWSA`, rewrites the cluster, then reopens it [app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:116-122] — batch reaches into the online context's runtime |
| `transaction-type-reference` | the kernel | `◐` **Duplicate model, no translation** | The same reference pair exists as VSAM copybooks [app/cpy/CVTRA03Y.cpy:4-7], [app/cpy/CVTRA04Y.cpy:4-9] and as DB2 tables with a real `FOREIGN KEY … ON DELETE RESTRICT` [app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:6-7]. `○` No synchronisation is evidenced anywhere |
| `authorization-processing` | everything else | `◐` **Separate Ways** | Its own CSD group [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-59], its own DB2 table repeating `ACCT_ID` and `CUST_ID` in a different notation [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:26-27], its own IMS database [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41] |
| `batch-orchestration` | Posting, Interest | `◐` **Implicit temporal contract** | The ordering that makes the two contexts consistent exists only in the scheduler exports [app/scheduler/CardDemo.ca7:18-48], [app/scheduler/CardDemo.controlm:3-30], not in the JCL [app/jcl/POSTTRAN.jcl:1-42] |

### 4.1 There is no anti-corruption layer anywhere in the excavated set

`●` **Not one adapter, translator or facade exists between any two contexts.**
In the excavated set there is no program-to-program `CALL` other than the
Language Environment abend service [app/cbl/CBTRN02C.cbl:711],
[app/cbl/CBACT04C.cbl:632], [app/cbl/CBTRN01C.cbl:473]. Every integration is a
file read under a copybook, and the copybook *is* the contract.

`●` The two places where an ACL is most obviously owed have none: the
`TRAN-ID` rule difference (§3.1) and the `CDEMO-CARD-NUM` type difference
(§3.2). `◐` The cost is that any change to a kernel copybook is a simultaneous,
untestable change to every context that copies it — and the estate has no
compile-time listing of who copies what.

### 4.2 The cross-context invariant that nobody owns

`●` Posting grows `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT`
[app/cbl/CBTRN02C.cbl:549], [app/cbl/CBTRN02C.cbl:551] and tests the credit
limit against them [app/cbl/CBTRN02C.cbl:403-413]. `●` The **only** place those
buckets are zeroed is the interest run — `MOVE 0 TO ACCT-CURR-CYC-CREDIT` /
`MOVE 0 TO ACCT-CURR-CYC-DEBIT` [app/cbl/CBACT04C.cbl:353-354].

`●` So the ubiquitous term **"current cycle"** does not mean a calendar month in
this system. It means *since the last successful interest run* — a definition
owned by neither context and enforced by no job dependency [app/jcl/POSTTRAN.jcl:1-42].
Debt item **D-23**. `◐` This is the clearest case in the estate of a business
invariant that spans a context boundary with no owner on either side.

---

## 5. Ubiquitous language — the terms the code actually uses

Every term below is taken verbatim from `retrospec/ledger/canonical.md`, with the
anchor the ledger recorded. **Typos are preserved.** Nothing here was invented.

### 5.1 Shared-kernel terms (both batch contexts)

| Term | Meaning as the code uses it | Anchor |
|---|---|---|
| `ACCOUNT-RECORD` | the account master entity | `●` [app/cpy/CVACT01Y.cpy:4-17] |
| `CARD-XREF-RECORD` | card / account / customer cross reference | `●` [app/cpy/CVACT03Y.cpy:4-8] |
| `TRAN-CAT-BAL-RECORD` | the balance one account carries for one (type, category) pair | `●` [app/cpy/CVTRA01Y.cpy:4-10] |
| `TRAN-RECORD` | the transaction entity written to the master | `●` [app/cpy/CVTRA05Y.cpy:4-18] |
| `TRAN-CAT-KEY` | account id + transaction type code + transaction category code | `●` [app/cpy/CVTRA01Y.cpy:5-8] |
| `TRAN-ID` | the transaction identifier — **two rules, §3.1** | `●` [app/cbl/CBACT04C.cbl:476-480], [app/cbl/CBTRN02C.cbl:425] |
| `ACCT-EXPIRAION-DATE` | the account expiry used as a posting cut-off; **typo verbatim** | `●` [app/cpy/CVACT01Y.cpy:11], [app/cbl/CBTRN02C.cbl:414] |

### 5.2 Interest Accrual

| Term | Meaning | Anchor |
|---|---|---|
| **disclosure group** / `DIS-GROUP-RECORD` | the rate table row for one (account group, type, category) | `●` [app/cpy/CVTRA02Y.cpy:4-10] |
| `DIS-INT-RATE` | the rate, divided by the bare literal `1200` at use | `●` [app/cpy/CVTRA02Y.cpy:9], [app/cbl/CBACT04C.cbl:464-465] |
| `DEFAULT` | reserved `ACCT-GROUP-ID` value, the hard-coded rate fallback | `●` [app/cbl/CBACT04C.cbl:437], [app/data/ASCII/discgrp.txt:18] |
| `ZEROAPR` | an account group whose every seeded rate is `0.00` | `●` [app/data/ASCII/discgrp.txt:35-51] |
| `'System'` | the `TRAN-SOURCE` value marking a machine-generated transaction | `●` [app/cbl/CBACT04C.cbl:484] |
| type `'01'` + category `'05'` | the pair that *identifies* an interest transaction — a magic value, not a lookup | `●` [app/cbl/CBACT04C.cbl:482-483] |

### 5.3 Transaction Posting

| Term | Meaning | Anchor |
|---|---|---|
| `DALYTRAN-RECORD` | the daily transaction feed record, the input entity | `●` [app/cpy/CVTRA06Y.cpy:4-18] |
| `REJECT-RECORD` | a rejected feed record plus its verdict | `●` [app/cbl/CBTRN02C.cbl:176-178] |
| `0100` `'INVALID CARD NUMBER FOUND'` | card absent from the cross-reference | `●` [app/cbl/CBTRN02C.cbl:385-387] |
| `0101` `'ACCOUNT RECORD NOT FOUND'` | the account the card points to does not exist | `●` [app/cbl/CBTRN02C.cbl:397-399] |
| `0102` `'OVERLIMIT TRANSACTION'` | projected cycle exposure exceeds the credit limit | `●` [app/cbl/CBTRN02C.cbl:410-412] |
| `0103` `'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'` | origination date past the account expiry | `●` [app/cbl/CBTRN02C.cbl:417-419] |
| **current cycle** (`ACCT-CURR-CYC-CREDIT` / `-DEBIT`) | *since the last interest run* — §4.2 | `●` [app/cpy/CVACT01Y.cpy:13-14], [app/cbl/CBACT04C.cbl:353-354] |

### 5.4 Identity and Session

| Term | Meaning | Anchor |
|---|---|---|
| `SEC-USER-DATA` | the user security record, 80 bytes, flat | `●` [app/cpy/CSUSR01Y.cpy:17-23] |
| `CARDDEMO-COMMAREA` | the shared session context passed between every online program | `●` [app/cpy/COCOM01Y.cpy:19-44] |
| `SEC-USR-TYPE` / `CDEMO-USER-TYPE` | the one-byte role, the sole authorisation input of the sign-on | `●` [app/cpy/CSUSR01Y.cpy:22], [app/cpy/COCOM01Y.cpy:26-28] |
| `'A'` = `CDEMO-USRTYP-ADMIN` | administrator; the only value that routes to the admin menu | `●` [app/cpy/COCOM01Y.cpy:27], [app/cbl/COSGN00C.cbl:230] |
| `'U'` = `CDEMO-USRTYP-USER` | regular user; declared, **never referenced by the sign-on** | `●` [app/cpy/COCOM01Y.cpy:28] |
| `CDEMO-FROM-TRANID` / `CDEMO-FROM-PROGRAM` | the navigation breadcrumb written on a successful sign-on | `●` [app/cbl/COSGN00C.cbl:224-225] |
| `CDEMO-PGM-CONTEXT` | the commarea's own first-entry / re-entry indicator | `●` [app/cpy/COCOM01Y.cpy:29-31] |
| `'CC00'` | the sign-on transaction id, re-armed on every pseudo-conversational return | `●` [app/cbl/COSGN00C.cbl:37], [app/cbl/COSGN00C.cbl:98-102] |

### 5.5 The language is not one language

`●` The same concept is named differently on each side of the batch/online
boundary, and the ledger records **no name collision at all** between the online
unit and the two batch units. Examples, all `●`:

| Concept | Batch name(s) | Online name | Disagreement |
|---|---|---|---|
| account identifier | `ACCT-ID` / `XREF-ACCT-ID` / `TRANCAT-ACCT-ID`, `9(11)` [app/cpy/CVACT01Y.cpy:5] | `CDEMO-ACCT-ID`, `9(11)` [app/cpy/COCOM01Y.cpy:38] | AGREE on type |
| customer identifier | `XREF-CUST-ID`, `9(09)` [app/cpy/CVACT03Y.cpy:6] | `CDEMO-CUST-ID`, `9(09)` [app/cpy/COCOM01Y.cpy:33] | AGREE on type |
| card number | `XREF-CARD-NUM` / `TRAN-CARD-NUM`, `X(16)` [app/cpy/CVACT03Y.cpy:5] | `CDEMO-CARD-NUM`, `9(16)` [app/cpy/COCOM01Y.cpy:41] | **DISAGREE — §3.2** |
| VSAM component suffixes | `.DATA` / `.INDEX` [app/jcl/TRANFILE.jcl:59-62] | `.DAT` / `.IDX` [app/jcl/DUSRSECJ.jcl:72-73] | **DISAGREE** |
| user identifier | — | `SEC-USR-ID` / `CDEMO-USER-ID` / `WS-USER-ID`, three names in three layers [app/cpy/CSUSR01Y.cpy:18], [app/cpy/COCOM01Y.cpy:25], [app/cbl/COSGN00C.cbl:45] | in-unit alias set |

`◐` A ubiquitous language that changes name at every layer boundary is the
symptom the copybook-as-schema decision produces: nothing forces two copybooks
to agree, so nothing does.

---

## 6. What this map cannot tell you yet

1. `○` **Three quarters of the contexts have no proven relationship.** Twelve
   units are unanalysed; the dotted edges in §1 are declaration-level guesses.
2. `○` **`CARD-XREF-RECORD` has no writer in the excavated set** — the
   cross-reference every posting run depends on is populated by an
   unexcavated context [app/cbl/CBTRN02C.cbl:382], [app/cbl/CBACT04C.cbl:394-395].
3. `○` **The consumer of `CDEMO-USER-TYPE` is unknown.** Nothing in the excavated
   set shows whether `COADM01C` or `COMEN01C` re-checks the role byte
   [app/cpy/COCOM01Y.cpy:26-28]. Open question `Q-061` in
   `retrospec/questions.md`.
4. `○` **Whether `authorization-processing` shares the account and customer
   identifiers with the VSAM estate, or merely repeats them**, is undetermined
   [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:26-27].

---

## 7. Related artifacts

- Architecture and the debt table this file references: `retrospec/system/architecture.md`
- C4: `retrospec/system/c4-context.md`, `c4-containers.md`, `c4-components.md`
- Data: `retrospec/system/erd.md`
- The decisions behind these boundaries: `retrospec/adrs/`
- Vocabulary source of record: `retrospec/ledger/canonical.md`
