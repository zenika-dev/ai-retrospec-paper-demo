# interest-calculation — flows

Single-packet unit: full flows (trigger → steps → persisted effect) plus one algorithm-level Mermaid flowchart per critical path.

Glyphs: `●` confirmed · `◐` inferred · `○` gap.

## Flow 1 — Monthly interest run (job INTCALC → CBACT04C)

**Trigger.** ● Batch job `INTCALC`, single step `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:22]. ○ Scheduling (monthly? end of cycle?) and the upstream job that populates `TCATBALF` are not in this packet.

**Inputs.** ● `TCATBALF` (driver, key order), `ACCTFILE` (I-O), `XREFFILE`+`XREFFIL1` (alternate index on account id), `DISCGRP` [app/jcl/INTCALC.jcl:27-36] [app/cbl/CBACT04C.cbl:28-51].

**Steps.**
1. ● Open all five files; any failure → `DISPLAY` + `CEE3ABD` U0999 [app/cbl/CBACT04C.cbl:182-186,234-323,628-632].
2. ● For each `TRAN-CAT-BAL-RECORD` in key order [app/cbl/CBACT04C.cbl:188-190,325-348]:
   1. ● On account change: flush previous account (Flow 2), zero `WS-TOTAL-INT`, READ `ACCOUNT-RECORD` by `FD-ACCT-ID`, READ `CARD-XREF-RECORD` by alternate key `FD-XREF-ACCT-ID` (both misses are fatal) [app/cbl/CBACT04C.cbl:194-206,372-413].
   2. ● Build rate key (`ACCT-GROUP-ID`, `TRANCAT-TYPE-CD`, `TRANCAT-CD`); READ `DISCGRP`; on `'23'` retry with group `'DEFAULT'`; a second miss is fatal (Flow 3) [app/cbl/CBACT04C.cbl:210-213,415-460].
   3. ● If `DIS-INT-RATE NOT = 0`: `WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200` (truncated to cents), `WS-TOTAL-INT += WS-MONTHLY-INT`, WRITE one `TRAN-RECORD` (type `'01'`, category `'05'`, source `'System'`, amount `WS-MONTHLY-INT`, card from xref, both timestamps = now) to `TRANSACT`; then the empty `1400-COMPUTE-FEES` [app/cbl/CBACT04C.cbl:214-217,462-520].
3. ● At EOF (`'10'`): **no flush**. The `ELSE PERFORM 1050-UPDATE-ACCOUNT` at lines 219-220 belongs to the outer `IF END-OF-FILE = 'N'` (line 189), which is always true inside a `PERFORM UNTIL END-OF-FILE = 'Y'` test-before loop; the branch is unreachable and the last account in key order is never updated (analysis §1.4 step 9) [app/cbl/CBACT04C.cbl:137,188-191,218-222,340].
4. ● Close files, `GOBACK` [app/cbl/CBACT04C.cbl:224-232].

**Persisted effects.**
- ● `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`: each account present in `TCATBALF` **except the last one in key order** is REWRITTEN with `ACCT-CURR-BAL += Σ WS-MONTHLY-INT` and `ACCT-CURR-CYC-CREDIT = ACCT-CURR-CYC-DEBIT = 0`; the last account keeps its pre-run balance and counters although its interest transactions are written [app/cbl/CBACT04C.cbl:188-222,352-356] [app/jcl/INTCALC.jcl:33-34].
- ● New GDG generation `AWS.M2.CARDDEMO.SYSTRAN(+1)` (LRECL 350) holding one interest transaction per (account, type, category) row with a non-zero rate; deleted if the step abends (`DISP=(NEW,CATLG,DELETE)`) [app/jcl/INTCALC.jcl:37-41] [app/cbl/CBACT04C.cbl:500].
- ● `TCATBALF` and `DISCGRP` are not modified [app/cbl/CBACT04C.cbl:236,272].
- ● SYSOUT: every input record echoed, plus start/end and error messages [app/cbl/CBACT04C.cbl:181,193,230].

**Calls out.** ● `CEE3ABD` only [app/cbl/CBACT04C.cbl:632]. **Calls in.** ● JCL `EXEC PGM=` only; no other program in the packet references CBACT04C [app/jcl/INTCALC.jcl:22].

```mermaid
flowchart TD
    A([INTCALC STEP15: CBACT04C, PARM-DATE]) --> B[Open TCATBALF, XREFFILE, DISCGRP, ACCTFILE I-O, TRANSACT OUTPUT]
    B -->|any status != 00| X[[DISPLAY + CEE3ABD U0999]]
    B --> C{READ next TCATBAL record}
    C -->|status 10 EOF| Z[Close files, GOBACK - last account NOT flushed: ELSE at 219-220 is unreachable]
    C -->|status other than 00/10| X
    C -->|status 00| D{TRANCAT-ACCT-ID != WS-LAST-ACCT-NUM ?}
    D -->|yes, not first| F0[1050-UPDATE-ACCOUNT for previous account]
    D -->|yes, first record| G
    F0 --> G[WS-TOTAL-INT = 0; READ ACCOUNT-RECORD by acct id; READ CARD-XREF-RECORD by alt key acct id]
    G -->|not found| X
    D -->|no| H
    G --> H[key = ACCT-GROUP-ID + TRANCAT-TYPE-CD + TRANCAT-CD; READ DISCGRP]
    H -->|status 23| H2[group = 'DEFAULT'; READ DISCGRP again]
    H2 -->|status != 00| X
    H -->|status not 00/23| X
    H -->|status 00| I
    H2 -->|status 00| I{DIS-INT-RATE != 0 ?}
    I -->|no: skip row| C
    I -->|yes| J["WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200  (no ROUNDED: truncate to cents)"]
    J --> K[WS-TOTAL-INT += WS-MONTHLY-INT]
    K --> L["WRITE TRAN-RECORD: TRAN-ID = PARM-DATE + ++suffix(6); type 01; cat 05; 'System'; 'Int. for a/c ' + ACCT-ID; amt = WS-MONTHLY-INT; card = XREF-CARD-NUM; ORIG-TS = PROC-TS = now"]
    L -->|write status != 00| X
    L --> M[1400-COMPUTE-FEES: empty stub]
    M --> C
```
◐ Diagram derived from the anchored steps above; every box maps to [app/cbl/CBACT04C.cbl:181-232,325-520].

## Flow 2 — Account flush (`1050-UPDATE-ACCOUNT`)

**Trigger.** ● Account break only, for the previous account (line 196). The EOF call at line 220 is in a dead `ELSE` branch and never executes, so the last account of the run is never flushed [app/cbl/CBACT04C.cbl:188-196,219-221].

**Steps / effect.** ● `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`; `MOVE 0 TO ACCT-CURR-CYC-CREDIT`; `MOVE 0 TO ACCT-CURR-CYC-DEBIT`; `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`; status ≠ `'00'` → abend [app/cbl/CBACT04C.cbl:350-369].

- ● The REWRITE happens even when `WS-TOTAL-INT` = 0 (all rows zero-rated): the cycle counters are still reset [app/cbl/CBACT04C.cbl:352-356,214].
- ● Interest is added to `ACCT-CURR-BAL` once per account as a total, while the transaction file carries the per-category detail [app/cbl/CBACT04C.cbl:352,467,490].
- ▲ anomaly-candidate: **last account never updated** — its per-row interest transactions reach `TRANSACT` but `ACCT-CURR-BAL` and the cycle counters are left untouched, so account master and transaction file disagree by that account's monthly interest on every run [app/cbl/CBACT04C.cbl:188-222,350-356,462-468]. (Replaces an earlier "empty driver file" anomaly, which relied on the same unreachable branch and is withdrawn: an empty `TCATBALF` ends the program normally without any REWRITE [app/cbl/CBACT04C.cbl:188-191,218-232].)

```mermaid
flowchart LR
    T([account break - previous account only]) --> A["ACCT-CURR-BAL += WS-TOTAL-INT"]
    A --> B[ACCT-CURR-CYC-CREDIT = 0]
    B --> C[ACCT-CURR-CYC-DEBIT = 0]
    C --> D[REWRITE ACCOUNT-RECORD by FD-ACCT-ID]
    D -->|status 00| E([continue])
    D -->|else| X[[abend U0999]]
```

## Flow 3 — Rate lookup with DEFAULT fallback (`1200-GET-INTEREST-RATE`)

**Trigger.** ● Every driver record [app/cbl/CBACT04C.cbl:213].

**Steps.**
1. ● READ `DISCGRP` with (`ACCT-GROUP-ID`, type, category) [app/cbl/CBACT04C.cbl:210-212,416].
2. ● `'00'` → rate found. `'23'` → DISPLAY two messages, set group to `'DEFAULT'`, READ again (`1200-A-GET-DEFAULT-INT-RATE`) [app/cbl/CBACT04C.cbl:417-420,436-439,444].
3. ● Second read `'00'` → DEFAULT rate used; anything else → `'ERROR READING DEFAULT DISCLOSURE GROUP'` + abend [app/cbl/CBACT04C.cbl:446-459].
4. ● Any other status on the first read → `'ERROR READING DISCLOSURE GROUP FILE'` + abend [app/cbl/CBACT04C.cbl:422-435].

**Persisted effect.** ● None (read-only) [app/cbl/CBACT04C.cbl:272].

```mermaid
flowchart TD
    S([rate key: ACCT-GROUP-ID, TRANCAT-TYPE-CD, TRANCAT-CD]) --> R1{READ DISCGRP}
    R1 -->|00| OK([DIS-INT-RATE from group row])
    R1 -->|23 not found| D["FD-DIS-ACCT-GROUP-ID = 'DEFAULT   ' (type/cat unchanged)"]
    R1 -->|other| X[[abend]]
    D --> R2{READ DISCGRP}
    R2 -->|00| OK2([DIS-INT-RATE from DEFAULT row])
    R2 -->|any other incl. 23| X
```

## Flow 4 — Rate table (re)load (job DISCGRP)

**Trigger.** ● Manual/one-off IDCAMS job `DISCGRP` [app/jcl/DISCGRP.jcl:1].

**Steps.** ● `STEP05` DELETE cluster (tolerated if absent, `SET MAXCC = 0`); `STEP10` DEFINE KSDS `KEYS(16 0) RECORDSIZE(50 50) SHAREOPTIONS(2 3)`; `STEP15` `REPRO` from `AWS.M2.CARDDEMO.DISCGRP.PS` [app/jcl/DISCGRP.jcl:22-61].

**Persisted effect.** ● `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` fully replaced by the content of the flat file; ◐ `app/data/ASCII/discgrp.txt` is the ASCII image of that flat file [app/jcl/DISCGRP.jcl:36,57] [app/data/ASCII/discgrp.txt:1-51].

**Constraint on Flow 1.** ● INTCALC reads this cluster `DISP=SHR`; the rate in force is whatever the last DISCGRP load contained — there is no effective-date on `DIS-GROUP-RECORD` [app/cpy/CVTRA02Y.cpy:4-10] [app/jcl/INTCALC.jcl:35-36]. ○ Rate-change governance (when DISCGRP is rerun relative to INTCALC) is not in the source.

## Cross-flow observations

- ● Ordering dependency: `INTCALC` requires `TCATBALF` to be populated for the cycle and `DISCGRP` loaded; the packet contains no job that builds `TCATBALF` [app/jcl/INTCALC.jcl:27-28]. ○ Upstream job identity is a question.
- ● Downstream: `SYSTRAN(+1)` is produced but no consumer is in the packet [app/jcl/INTCALC.jcl:41]. ○ Posting of interest transactions (and compounding into next cycle's `TCATBALF`) is a question.
- ● No restart: rerunning `INTCALC` re-applies interest to `ACCT-CURR-BAL` and produces another `SYSTRAN` generation with identical `TRAN-ID`s if `PARM` is unchanged [app/jcl/INTCALC.jcl:22,41] [app/cbl/CBACT04C.cbl:352,474-480].
- ● Reconciliation invariant that does NOT hold: Σ `TRAN-AMT` in `SYSTRAN(+1)` ≠ Σ (`ACCT-CURR-BAL` deltas) in `ACCTDATA` — the difference is the interest total of the last account in `TCATBALF` key order (Flow 2 anomaly) [app/cbl/CBACT04C.cbl:188-222,352,490]. ○ Scheduling frequency of `INTCALC` (monthly? per cycle date?) is not in the packet (`questions.md`).
