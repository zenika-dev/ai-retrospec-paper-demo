# State Machines — Persisted, Mutated Entities

Lens 2 — business knowledge. Every fact carries a `file:line` anchor and a
confidence glyph (`●` confirmed, `◐` inferred, `○` gap).

Only entities whose state is **persisted** (written to a file or dataset) and
**mutated** (updated, not just created once) are included. Transitions carry
the triggering program + `file:line` anchor. Unobserved transitions are
marked `○`.

---

## 1. ACCOUNT-RECORD (Account Master)

**Entity:** `ACCOUNT-RECORD` — account master record stored in
`AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` (VSAM KSDS, random access, I-O mode).
● [app/cpy/CVACT01Y.cpy:4]

**Persisted fields that mutate:**
- `ACCT-CURR-BAL` (S9(10)V99) — current balance ● [app/cpy/CVACT01Y.cpy:7]
- `ACCT-CURR-CYC-CREDIT` (S9(10)V99) — current cycle credit total ● [app/cpy/CVACT01Y.cpy:13]
- `ACCT-CURR-CYC-DEBIT` (S9(10)V99) — current cycle debit total ● [app/cpy/CVACT01Y.cpy:14]

**Note:** `ACCT-ACTIVE-STATUS` (X(01)) is persisted ● [app/cpy/CVACT01Y.cpy:6]
but no program in the three in-scope units reads or writes it. Its mutation
is unobserved from this scope.

```mermaid
stateDiagram-v2
    [*] --> AccountExists: Account created (outside scope)

    state AccountExists {
        [*] --> Idle
        Idle --> BalanceIncreasing: POSTTRAN: CBTRN02C 2800-UPDATE-ACCOUNT-REC\nADD DALYTRAN-AMT TO ACCT-CURR-BAL\n(positive amount)
        Idle --> BalanceDecreasing: POSTTRAN: CBTRN02C 2800-UPDATE-ACCOUNT-REC\nADD DALYTRAN-AMT TO ACCT-CURR-BAL\n(negative amount, reduces balance)
        BalanceIncreasing --> CycleCreditUpdated: CBTRN02C:548-549\nADD to ACCT-CURR-CYC-CREDIT (amt >= 0)
        BalanceDecreasing --> CycleDebitUpdated: CBTRN02C:550-551\nADD to ACCT-CURR-CYC-DEBIT (amt < 0)
        CycleCreditUpdated --> Idle: REWRITE ● [app/cbl/CBTRN02C.cbl:554]
        CycleDebitUpdated --> Idle: REWRITE ● [app/cbl/CBTRN02C.cbl:554]
        Idle --> InterestPosted: INTCALC: CBACT04C 1050-UPDATE-ACCOUNT\nADD WS-TOTAL-INT TO ACCT-CURR-BAL\nMOVE 0 TO ACCT-CURR-CYC-CREDIT\nMOVE 0 TO ACCT-CURR-CYC-DEBIT
        InterestPosted --> Idle: REWRITE ● [app/cbl/CBACT04C.cbl:356]
        InterestPosted --> Abended: REWRITE failure (ACCTFILE-STATUS ≠ '00')\nMOVE 12 TO APPL-RESULT\nDISPLAY 'ERROR RE-WRITING ACCOUNT FILE'\nPERFORM 9999-ABEND-PROGRAM\n○ ABEND — no recovery
        ● [app/cbl/CBACT04C.cbl:360-368]
        Idle --> Abended: empty-TCATBALF edge case\nTCATBALF empty → EOF on first read\n1050-UPDATE-ACCOUNT called without prior account READ\nREWRITE on uninitialized ACCOUNT-RECORD → failure\nPERFORM 9999-ABEND-PROGRAM
        ● [app/cbl/CBACT04C.cbl:219-220, 356]
    }

    AccountExists --> AccountNotFound: CBTRN02C:554-559\nREWRITE INVALID KEY (reason 109)\n○ no recovery — partial post
    AccountNotFound --> [*]: ○ unobserved
    Abended --> [*]: ○ terminal (CEE3ABD)
```

**Transition anchors:**
- Transaction posting (balance + cycle): ● [app/cbl/CBTRN02C.cbl:547-554]
- Interest posting (balance + cycle reset): ● [app/cbl/CBACT04C.cbl:352-356]
- REWRITE failure (reason 109): ● [app/cbl/CBTRN02C.cbl:554-559]
- Interest-batch REWRITE failure ABEND: ● [app/cbl/CBACT04C.cbl:360-368]
- Empty-TCATBALF edge case ABEND: ● [app/cbl/CBACT04C.cbl:219-220, 356]

**Unobserved transitions:**
- `ACCT-ACTIVE-STATUS` mutation (open/close account) — ○ not in scope
- Account creation — ○ outside the three in-scope units
- Recovery from REWRITE INVALID KEY — ○ no rollback exists
- Recovery from interest-batch REWRITE failure — ○ no rollback exists

---

## 2. TRAN-CAT-BAL-RECORD (Transaction Category Balance)

**Entity:** `TRAN-CAT-BAL-RECORD` — per-account, per-type, per-category balance
stored in `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` (VSAM KSDS, I-O mode in
posting, sequential INPUT in interest calculation).
● [app/cpy/CVTRA01Y.cpy:4]

**Persisted fields that mutate:**
- `TRAN-CAT-BAL` (S9(09)V99) — category balance ● [app/cpy/CVTRA01Y.cpy:9]

```mermaid
stateDiagram-v2
    [*] --> NonExistent: No record for composite key\n(acct-id, type-cd, cat-cd)

    NonExistent --> Created: POSTTRAN: CBTRN02C 2700-A-CREATE-TCATBAL-REC\nINITIALIZE + ADD DALYTRAN-AMT\nWRITE ● [app/cbl/CBTRN02C.cbl:503-510]
    Created --> Updated: POSTTRAN: CBTRN02C 2700-B-UPDATE-TCATBAL-REC\nADD DALYTRAN-AMT TO TRAN-CAT-BAL\nREWRITE ● [app/cbl/CBTRN02C.cbl:526-528]
    NonExistent --> Updated: POSTTRAN: CBTRN02C 2700-B-UPDATE-TCATBAL-REC\n(record found via READ)\nADD DALYTRAN-AMT\nREWRITE ● [app/cbl/CBTRN02C.cbl:526-528]
    Updated --> Updated: POSTTRAN: CBTRN02C (subsequent posts)\nADD DALYTRAN-AMT\nREWRITE ● [app/cbl/CBTRN02C.cbl:527-528]
    Updated --> Read: INTCALC: CBACT04C 1000-TCATBALF-GET-NEXT\nREAD sequential (INPUT mode)\n● [app/cbl/CBACT04C.cbl:326]
    Read --> Read: INTCALC: next sequential read\n● [app/cbl/CBACT04C.cbl:326]
    Read --> [*]: INTCALC: EOF (status 10)
    ● [app/cbl/CBACT04C.cbl:330-331]
    Created --> Abended: POSTTRAN: CBTRN02C 2700-A-CREATE-TCATBAL-REC\nWRITE failure (TCATBALF-STATUS ≠ '00')\n○ ABEND — no recovery
    ● [app/cbl/CBTRN02C.cbl:519-524]
    Updated --> Abended: POSTTRAN: CBTRN02C 2700-B-UPDATE-TCATBAL-REC\nREWRITE failure (TCATBALF-STATUS ≠ '00')\n○ ABEND — no recovery
    ● [app/cbl/CBTRN02C.cbl:530-542]
    Abended --> [*]: ○ terminal (CEE3ABD)
```

**Transition anchors:**
- Create (WRITE): ● [app/cbl/CBTRN02C.cbl:503-510]
- Update (REWRITE): ● [app/cbl/CBTRN02C.cbl:526-528]
- Sequential read for interest: ● [app/cbl/CBACT04C.cbl:326]
- EOF: ● [app/cbl/CBACT04C.cbl:330-331]
- WRITE failure ABEND (create path): ● [app/cbl/CBTRN02C.cbl:519-524]
- REWRITE failure ABEND (update path): ● [app/cbl/CBTRN02C.cbl:530-542]

**Note:** The interest calculation batch reads `TRAN-CAT-BAL-RECORD` records
sequentially (INPUT mode) but does not mutate them — it only reads the balance
to compute interest. The mutation (create/update) is exclusively performed by
the posting batch (CBTRN02C).

**Unobserved transitions:**
- TCATBAL record deletion — ○ not in scope
- TCATBAL record reset/zeroing — ○ not in scope

---

## 3. TRAN-RECORD (Transaction Master / Posted Transaction)

**Entity:** `TRAN-RECORD` — posted transaction record stored in
`AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (VSAM KSDS, random access by
`FD-TRANS-ID`, OUTPUT in posting) or `AWS.M2.CARDDEMO.SYSTRAN(+1)` (GDG,
sequential OUTPUT in interest calculation).
● [app/cpy/CVTRA05Y.cpy:4]

**Persisted fields:**
All fields are set at write time and not subsequently mutated within the
in-scope units. The record is append-only.

```mermaid
stateDiagram-v2
    [*] --> WrittenPosted: POSTTRAN: CBTRN02C 2900-WRITE-TRANSACTION-FILE\nWRITE FD-TRANFILE-REC FROM TRAN-RECORD\n(fields from DALYTRAN + generated TRAN-PROC-TS)\n● [app/cbl/CBTRN02C.cbl:562-564]
    [*] --> WrittenInterest: INTCALC: CBACT04C 1300-B-WRITE-TX\nWRITE FD-TRANFILE-REC FROM TRAN-RECORD\n(type=01, cat=05, source=System, amt=WS-MONTHLY-INT)\n● [app/cbl/CBACT04C.cbl:500]
    WrittenPosted --> Combined: COMBTRAN.jcl: SORT + REPRO into TRANSACT.VSAM.KSDS\n● [app/jcl/COMBTRAN.jcl:22-49]
    WrittenInterest --> Combined: COMBTRAN.jcl: SORT + REPRO into TRANSACT.VSAM.KSDS\n● [app/jcl/COMBTRAN.jcl:22-49]
    Combined --> [*]: ○ unobserved (read by downstream programs outside scope)
```

**Transition anchors:**
- Posted transaction WRITE: ● [app/cbl/CBTRN02C.cbl:562-564]
- Interest transaction WRITE: ● [app/cbl/CBACT04C.cbl:500]
- COMBTRAN combine (SORT + REPRO): ● [app/jcl/COMBTRAN.jcl:22-49]

**Note:** The transaction record is written to different physical targets
depending on the producer:
- CBTRN02C writes to `TRANSACT.VSAM.KSDS` (transaction master) ● [app/jcl/POSTTRAN.jcl:28-29]
- CBACT04C writes to `SYSTRAN(+1)` (system transaction GDG) ● [app/jcl/INTCALC.jcl:37-41]
- COMBTRAN.jcl later combines backup + system transactions via SORT, then REPROs into the transaction master VSAM. ● [app/jcl/COMBTRAN.jcl:22-49]

**Unobserved transitions:**
- Transaction record update/delete — ○ append-only within scope; no UPDATE or DELETE observed
- Transaction record read for inquiry — ○ read by out-of-scope programs (transaction-inquiry unit)

---

## 4. SEC-USER-DATA (User Security Record)

**Entity:** `SEC-USER-DATA` — user security record stored in
`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (VSAM KSDS, random access via CICS READ).
● [app/cpy/CSUSR01Y.cpy:17]

**Persisted fields:**
- `SEC-USR-ID` (X(08)) — user ID, primary key ● [app/cpy/CSUSR01Y.cpy:18]
- `SEC-USR-PWD` (X(08)) — password (clear text) ● [app/cpy/CSUSR01Y.cpy:21]
- `SEC-USR-TYPE` (X(01)) — user type (`A` or `U`) ● [app/cpy/CSUSR01Y.cpy:22]

**Mutation within scope:** None. COSGN00C only reads (CICS READ). The record
is created/loaded by JCL `DUSRSECJ.jcl` (IEBGENER + IDCAMS REPRO). No program
in the three in-scope units writes, rewrites, or deletes SEC-USER-DATA.

```mermaid
stateDiagram-v2
    [*] --> Provisioned: DUSRSECJ.jcl: IEBGENER creates PS\nIDCAMS DEFINE CLUSTER\nIDCAMS REPRO PS → VSAM\n● [app/jcl/DUSRSECJ.jcl:32-88]
    Provisioned --> Read: COSGN00C: CICS READ USRSEC\nRIDFLD=WS-USER-ID\nINTO=SEC-USER-DATA\n● [app/cbl/COSGN00C.cbl:211-219]
    Read --> Provisioned: (no mutation — read only)
    Provisioned --> [*]: ○ mutation by user-administration unit (out of scope)
```

**Transition anchors:**
- Provisioning (DEFINE + REPRO): ● [app/jcl/DUSRSECJ.jcl:32-88]
- Read (CICS READ): ● [app/cbl/COSGN00C.cbl:211-219]

**Unobserved transitions:**
- User creation/update/deletion — ○ handled by user-administration unit (out of scope)
- Password change — ○ out of scope
- Role change — ○ out of scope

**Note:** `SEC-USER-DATA` is included here because it is persisted and its
state (provisioned) is the precondition for authentication. However, no
mutation occurs within the three in-scope units — COSGN00C is strictly
read-only on this entity.

---

## 5. CARDDEMO-COMMAREA (Session/Communication Area)

**Entity:** `CARDDEMO-COMMAREA` — CICS communication area passed between
CardDemo programs. Not persisted to a file — it lives in CICS temporary
storage for the duration of a pseudo-conversational session.
● [app/cpy/COCOM01Y.cpy:19]

**Mutated fields (within scope):**
- `CDEMO-FROM-TRANID` (X(04)) — set to `WS-TRANID` (`CC00`) ● [app/cbl/COSGN00C.cbl:224]
- `CDEMO-FROM-PROGRAM` (X(08)) — set to `WS-PGMNAME` (`COSGN00C`) ● [app/cbl/COSGN00C.cbl:225]
- `CDEMO-USER-ID` (X(08)) — set to upper-cased user ID ● [app/cbl/COSGN00C.cbl:226]
- `CDEMO-USER-TYPE` (X(01)) — set to `SEC-USR-TYPE` ● [app/cbl/COSGN00C.cbl:227]
- `CDEMO-PGM-CONTEXT` (9(01)) — set to `ZEROS` (enter) ● [app/cbl/COSGN00C.cbl:228]

```mermaid
stateDiagram-v2
    [*] --> Empty: EIBCALEN = 0 (first invocation)
    Empty --> Populated: COSGN00C: successful sign-on\nMOVE WS-TRANID → CDEMO-FROM-TRANID\nMOVE WS-PGMNAME → CDEMO-FROM-PROGRAM\nMOVE WS-USER-ID → CDEMO-USER-ID\nMOVE SEC-USR-TYPE → CDEMO-USER-TYPE\nMOVE ZEROS → CDEMO-PGM-CONTEXT\n● [app/cbl/COSGN00C.cbl:224-228]
    Populated --> Transferred: COSGN00C: XCTL to COADM01C or COMEN01C\nCOMMAREA(CARDDEMO-COMMAREA)\n● [app/cbl/COSGN00C.cbl:231-239]
    Populated --> Empty: COSGN00C: CICS RETURN TRANSID(CC00)\nCOMMAREA(CARDDEMO-COMMAREA)\n(pseudo-conversational re-entry)\n● [app/cbl/COSGN00C.cbl:98-102]
    Transferred --> [*]: ○ further mutation by menu programs (out of scope)
```

**Transition anchors:**
- Populate on sign-on: ● [app/cbl/COSGN00C.cbl:224-228]
- Transfer via XCTL: ● [app/cbl/COSGN00C.cbl:231-239]
- Return for re-entry: ● [app/cbl/COSGN00C.cbl:98-102]

**Unobserved transitions:**
- `CDEMO-PGM-CONTEXT` set to `1` (reenter) — ○ set by downstream programs, not by COSGN00C
- `CDEMO-CUST-ID`, `CDEMO-ACCT-ID`, `CDEMO-CARD-NUM` population — ○ set by downstream programs (out of scope)
- `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM` — ○ never set by COSGN00C

---

## 6. REJECT-RECORD (Daily Rejects)

**Entity:** `REJECT-RECORD` — reject record written to
`AWS.M2.CARDDEMO.DALYREJS(+1)` (GDG, sequential OUTPUT, LRECL=430).
● [app/cbl/CBTRN02C.cbl:176-178]

**Note:** This entity is append-only (WRITE, never REWRITE or DELETE within
scope). It is included for completeness because it is persisted and created
within the transaction-posting unit. There is no state machine beyond
`[*] → Written`.

```mermaid
stateDiagram-v2
    [*] --> Written: POSTTRAN: CBTRN02C 2500-WRITE-REJECT-REC\nMOVE DALYTRAN-RECORD → REJECT-TRAN-DATA\nMOVE WS-VALIDATION-TRAILER → VALIDATION-TRAILER\nWRITE FD-REJS-RECORD\n● [app/cbl/CBTRN02C.cbl:446-465]
    Written --> [*]: ○ consumed by downstream reporting/review (out of scope)
```

**Transition anchors:**
- Write reject: ● [app/cbl/CBTRN02C.cbl:446-465]
- GDG definition: ● [app/jcl/DALYREJS.jcl:21-28]

**Unobserved transitions:**
- Reject record read/review — ○ out of scope
- Reject record purge (GDG LIMIT 5 rolls off oldest) — ○ automatic, not programmatic
