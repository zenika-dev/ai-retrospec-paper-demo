# transaction-posting — flows

Single-packet unit: full flows below (trigger → steps → persisted effect),
plus one Mermaid `flowchart` per critical path at algorithm level.

## Flow 1 — Daily transaction posting (critical: CBTRN02C via POSTTRAN)

**Trigger:** batch job `POSTTRAN` executes STEP15 `CBTRN02C` with `DALYTRAN`
bound to `AWS.M2.CARDDEMO.DALYTRAN.PS`
[app/jcl/POSTTRAN.jcl:23, 30-31].

**Bindings (POSTTRAN DD map):** `TRANFILE→AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`,
`XREFFILE→AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`,
`DALYREJS→AWS.M2.CARDDEMO.DALYREJS(+1)` (new GDG, `LRECL=430`),
`ACCTFILE→AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`,
`TCATBALF→AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`
[app/jcl/POSTTRAN.jcl:28-42]. ●

**Steps, per daily record:**
1. READ `DALYTRAN-FILE` [app/cbl/CBTRN02C.cbl:346].
2. Validate: XREF lookup by `DALYTRAN-CARD-NUM` [app/cbl/CBTRN02C.cbl:382-391];
   account lookup by `XREF-ACCT-ID` [app/cbl/CBTRN02C.cbl:394-395]; credit-limit
   check `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`
   [app/cbl/CBTRN02C.cbl:403-413]; expiration check
   `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS(1:10)` [app/cbl/CBTRN02C.cbl:414-420].
3. If rejected (reason 100/101/102/103): append 430-byte reject record with
   reason + reason description to `AWS.M2.CARDDEMO.DALYREJS(+1)`
   [app/cbl/CBTRN02C.cbl:446-465][app/jcl/POSTTRAN.jcl:34-38].
4. If accepted:
   1. Build `TRAN-RECORD` (copy of daily fields + DB2-format `TRAN-PROC-TS`)
      [app/cbl/CBTRN02C.cbl:425-438][app/cbl/CBTRN02C.cbl:692-705].
   2. Upsert `TRAN-CAT-BAL-RECORD` in `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`
      (ADD `DALYTRAN-AMT` to `TRAN-CAT-BAL`; create if absent, status 23)
      [app/cbl/CBTRN02C.cbl:467-542].
   3. Update account master in `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`:
      `ACCT-CURR-BAL += AMT`; plus/minus split into `ACCT-CURR-CYC-CREDIT` /
      `ACCT-CURR-CYC-DEBIT`; REWRITE [app/cbl/CBTRN02C.cbl:545-560].
   4. WRITE new `TRAN-RECORD` into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (opened OUTPUT)
      [app/cbl/CBTRN02C.cbl:562-579][app/jcl/POSTTRAN.jcl:28-29].
5. End of run: counters displayed; `RETURN-CODE=4` if any rejects
   [app/cbl/CBTRN02C.cbl:227-231].

**Persisted effects:** TCATBAL upsert, ACCOUNT rewrite, TRANSACT master append,
DALYREJS(+1) generation written for rejections. ●

### Mermaid — CBTRN02C posting algorithm (critical path)

```mermaid
flowchart TD
    A[READ daily record] --> V{xref by card?}
    V -- invalid --> R[reason 100]
    V -- ok --> B{account by XREF-ACCT-ID?}
    B -- invalid --> R2[reason 101]
    B -- ok --> C["limit: ACCT-CREDIT-LIMIT >= CYC-CREDIT - CYC-DEBIT + AMT?"]
    C -- no --> R3[reason 102]
    C -- yes --> D["expiry: ACCT-EXPIRAION-DATE >= ORIG-TS(1:10)?"]
    D -- no --> R4[reason 103]
    D -- yes --> E[build TRAN-RECORD, PROC-TS = CURRENT-DATE as YYYY-MM-DD-HH.MM.SS.MM0000]
    R --> W[WRITE reject 350+80 to DALYREJS(+1)]
    R2 --> W
    R3 --> W
    R4 --> W
    E --> F["TCATBAL upsert: ADD AMT TO TRAN-CAT-BAL (create if 23)"]
    F --> G["ACCT update: BAL += AMT; AMT>=0 ? CYC-CREDIT+=AMT : CYC-DEBIT+=AMT; REWRITE"]
    G --> H[WRITE TRAN-RECORD to TRANSACT master]
    W --> I[next record]
    H --> I
    I --> J{END-OF-FILE?}
    J -- no --> A
    J -- yes --> K["DISPLAY counts; RETURN-CODE = 4 if REJECT-COUNT > 0"]
```

## Flow 2 — Daily validation stub (CBTRN01C)

**Trigger:** program `CBTRN01C` — no job card in this unit's JCL references
`CBTRN01C`; its JCL binding is out of scope (○, see questions.md).

**Steps:** open 6 files (DALYTRAN INPUT, CUST/XREF/CARD/ACCT INPUT, TRANSACT
INPUT) [app/cbl/CBTRN01C.cbl:157-162]; per record: XREF lookup
[app/cbl/CBTRN01C.cbl:227-239]; on hit, account read
[app/cbl/CBTRN01C.cbl:241-250]; un-resolvable card → display + skip
[app/cbl/CBTRN01C.cbl:180-184].

**Persisted effects:** **none** — no WRITE/REWRITE anywhere in the program;
the only outputs are DISPLAY lines and an abend (999) on file errors. ●

## Flow 3 — Transaction master (re)build: TRANFILE

**Trigger:** job `TRANFILE` ("DEFINE TRANSACTION MASTER")
[app/jcl/TRANFILE.jcl:1].

**Steps (algorithm):**
1. Close master files in CICS region `CICSAWSA`: `CEMT SET FIL(TRANSACT|CXACAIX) CLO`
   [app/jcl/TRANFILE.jcl:22-28].
2. DELETE base cluster and AIX (tolerate not-found: `IF MAXCC LE 08 THEN SET MAXCC = 0`)
   [app/jcl/TRANFILE.jcl:32-41].
3. DEFINE CLUSTER `TRANSACT.VSAM.KSDS`: `KEYS(16 0)`, `RECORDSIZE(350 350)`, `ERASE`
   [app/jcl/TRANFILE.jcl:49-62].
4. REPRO `TRANSACT.VSAM.KSDS ← AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` (seed load)
   [app/jcl/TRANFILE.jcl:67-74].
5. Define AIX `TRANSACT.VSAM.AIX` `KEYS(26 304) NONUNIQUEKEY` (on `TRAN-PROC-TS`),
   PATH, BLDINDEX [app/jcl/TRANFILE.jcl:79-112].
6. Re-open the files in CICS [app/jcl/TRANFILE.jcl:116-122].

**Persisted effect:** rebuilt transaction master KSDS + AIX seeded from the
`.PS.INIT` flat file. ●

## Flow 4 — Feed merge load: COMBTRAN

**Trigger:** job `COMBTRAN` ("COMBINE TRANSACTIONS") [app/jcl/COMBTRAN.jcl:1].

**Steps:**
1. `PGM=SORT` (STEP05R): inputs `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` and
   `AWS.M2.CARDDEMO.SYSTRAN(0)` combined under `DD SORTIN` (second `DD` on
   lines 25–26), symbol name `TRAN-ID,1,16,CH`,
   `SORT FIELDS=(TRAN-ID,A)`, output GDG `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)`
   [app/jcl/COMBTRAN.jcl:22-37].
2. `PGM=IDCAMS` (STEP10): `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` into
   `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` [app/jcl/COMBTRAN.jcl:41-48].

**Persisted effect:** the combined (customer + system-generated) transaction
stream replaces/loads the VSAM master through the REPRO. ●

## Flow 5 — Rejects GDG definition: DALYREJS

**Trigger:** job `DALYREJS` ("DEF GDG FOR REJS") [app/jcl/DALYREJS.jcl:1].

**Step:** IDCAMS `DEFINE GENERATIONDATAGROUP NAME(AWS.M2.CARDDEMO.DALYREJS)
LIMIT(5) SCRATCH` [app/jcl/DALYREJS.jcl:23-28]. Note: the step comment says
"DELETE TRANSACTION MASTER VSAM FILE IF ONE ALREADY EXISTS" — a copy/paste
mismatch with the actual DEFINE command [app/jcl/DALYREJS.jcl:19, 24-28].
▲ anomaly-candidate: misleading step comment (dead/contradictory comment, D8-adjacent)
[app/jcl/DALYREJS.jcl:19-28]. ◐

**Persisted effect:** GDG pool with 5 generations, scratch on rollover —
this is what receives the `AWS.M2.CARDDEMO.DALYREJS(+1)` reject output of
POSTTRAN [app/jcl/POSTTRAN.jcl:38]. ●

## Flow 6 — AIX-only rebuild: TRANIDX

**Trigger:** job `TRANIDX` ("Define AIX on Transaction Master")
[app/jcl/TRANIDX.jcl:1].

**Steps:** identical to TRANFILE steps 5–7 (DEFINE ALTERNATEINDEX `KEYS(26 304)
NONUNIQUEKEY` [app/jcl/TRANIDX.jcl:25-34]; DEFINE PATH
[app/jcl/TRANIDX.jcl:42-44]; BLDINDEX from
`TRANSACT.VSAM.KSDS` [app/jcl/TRANIDX.jcl:52-54]).

**Persisted effect:** AIX rebuilt against the existing base cluster (no base
cluster re-create, no REPRO). ●

## Call in / call out

- **In:** batch dispatcher (JCL jobs of flows 1–6); CICS region files kept
  in sync via `CEMT SET FIL` — the master is shared with the CICS app
  [app/jcl/TRANFILE.jcl:26-27, 120-121]. ◐
- **Out (program → system):** `CBTRN02C` opens 6 files and calls
  `CEE3ABD` on failure [app/cbl/CBTRN02C.cbl:707-711]; `CBTRN01C` opens 6
  files and calls `CEE3ABD` [app/cbl/CBTRN01C.cbl:469-473]. No MQ, no DB2
  SQL, no CICS calls from the COBOL side. ●
