# System state machines (merged)

Merged from the state-machine sections of the three in-scope unit fragments:
- authentication-and-session `knowledge-fragments.md` §2 (SM-1, SM-2)
- interest-calculation `knowledge-fragments.md` §2 (S1 + non-qualifying list)
- transaction-posting `knowledge-fragments.md` §2 (SM-post-1 … SM-post-5)

Glyphs: `●` confirmed · `◐` inferred · `○` gap
(`.specify/extensions/retrospec/references/confidence.md`).
Rule: a state = a persisted value; every transition edge is labeled with its
triggering program + anchor; fragment "○ unobserved" lines appear as edges
labeled "unobserved ○" — never omitted.

---

## SM-A — User-security store `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (record `SEC-USER-DATA`) ●

Fragment source: authentication-and-session SM-1. The 80-byte `SEC-USER-DATA`
row [app/cpy/CSUSR01Y.cpy:17-23], cluster `KEYS(8,0) RECORDSIZE(80,80)`
[app/jcl/DUSRSECJ.jcl:64-73]. Mutated only by the batch seed job; `COSGN00C`
never writes it [app/cbl/COSGN00C.cbl:211-257] ●.

```mermaid
stateDiagram-v2
  [*] --> ABSENT
  ABSENT --> DEFINED_EMPTY : "DUSRSECJ STEP02 IDCAMS DEFINE CLUSTER [app/jcl/DUSRSECJ.jcl:62-73] ●"
  DEFINED_EMPTY --> SEEDED : "DUSRSECJ STEP03 IDCAMS REPRO [app/jcl/DUSRSECJ.jcl:80-88] ●"
  SEEDED --> SEEDED : "unobserved ○ — no write path anywhere in the unit [app/jcl/DUSRSECJ.jcl:23-88], [app/cbl/COSGN00C.cbl:211-257]"
  SEEDED --> ABSENT : "KSDS DELETE then re-DEFINE + REPRO re-arms SEEDED→SEEDED→ABSENT cycle each run [app/jcl/DUSRSECJ.jcl:62], [app/jcl/DUSRSECJ.jcl:63], [app/jcl/DUSRSECJ.jcl:64-88] ●"
```

Note on persistence: `SEEDED` assumes the input PS is key-sorted — holds for
this seed, `◐` [app/jcl/DUSRSECJ.jcl:35-44]. CICS binding of the online name
`'USRSEC  '` to this cluster is outside the corpus ○
[app/cbl/COSGN00C.cbl:39].

States (state | persisted field | anchor):

| state | persisted field | anchor |
|---|---|---|
| ABSENT (pre-DEFINE) | no cluster exists; `PREDEL`/`DELETE` precondition | [app/jcl/DUSRSECJ.jcl:23-26] ● |
| DEFINED_EMPTY | cluster `KEYS(8,0) RECORDSIZE(80,80)`, zero records | [app/jcl/DUSRSECJ.jcl:64-73] ● |
| SEEDED | 10 `SEC-USER-DATA` rows: `ADMIN001`–`ADMIN005` `SEC-USR-TYPE=A`, `USER0001`–`USER0005` `SEC-USR-TYPE=U`, all `SEC-USR-PWD=PASSWORD` | [app/jcl/DUSRSECJ.jcl:35-44], [app/jcl/DUSRSECJ.jcl:80-88] ● |

Transitions (transition | trigger | anchor | observed/○):

| transition | trigger | anchor | observed/○ |
|---|---|---|---|
| ABSENT → DEFINED_EMPTY | `DUSRSECJ` STEP02 `IDCAMS DEFINE CLUSTER` | [app/jcl/DUSRSECJ.jcl:62-73] | ● |
| DEFINED_EMPTY → SEEDED | `DUSRSECJ` STEP03 `IDCAMS REPRO INFILE(IN) OUTFILE(OUT)` | [app/jcl/DUSRSECJ.jcl:80-88] | ● (key-sort precondition `◐`) |
| SEEDED → SEEDED (add/rewrite/delete any record) | — none exists | [app/jcl/DUSRSECJ.jcl:23-88], [app/cbl/COSGN00C.cbl:211-257] | ○ unobserved (application is read-only) |
| SEEDED → ABSENT | `DUSRSECJ` STEP02 IDCAMS `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, delete tolerated via `SET MAXCC = 0`, then re-`DEFINE` + `REPRO` reseed — re-runs of `DUSRSECJ` delete and reseed the cluster each time (DEFINE→SEEDED re-arm) | [app/jcl/DUSRSECJ.jcl:62], [app/jcl/DUSRSECJ.jcl:63] | ● (DELETE and the re-arm observed in the seed JCL; [app/jcl/DUSRSECJ.jcl:23-26] delete/PS-drop are a separate, pre-existing step) |
| (any) → (any), online sign-on | `CICS READ` — non-mutating | [app/cbl/COSGN00C.cbl:211-219] | ● (no state change asserted) |

---

## SM-B — Session role state `CARDDEMO-COMMAREA` (runtime session) ◐

Fragment source: authentication-and-session SM-2. **Not a datastore record:**
CICS-held runtime context parked on the terminal across `CICS RETURN`. Listed
because it is where the role state is mutated and carried across program
boundaries. Persistence beyond the CICS terminal attachment: ○ unobserved
(CICS-side, outside the unit).

```mermaid
stateDiagram-v2
  [*] --> ZEROED
  ZEROED --> POPULATED : "COSGN00C successful sign-on (password match) [app/cbl/COSGN00C.cbl:223-228] ●"
  POPULATED --> ZEROED : "unobserved ○ — consumer COADM01C/COMEN01C out of scope; re-entry with child-passed commarea [app/cbl/COSGN00C.cbl:80], [app/cbl/COSGN00C.cbl:231-239]"
  POPULATED --> POPULATED : "unobserved ○ / not prevented — role 'U' overwritten to 'A' in same commarea undetected [app/cbl/COSGN00C.cbl:227]"
```

Note: the ZEROED state also covers every failed sign-on pass, which falls
through to `CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)` with a
never-populated commarea ○ [app/cbl/COSGN00C.cbl:98-102],
[app/cbl/COSGN00C.cbl:241-256]. The `U→A` overwrite edge is the S2 evidence
marker cited by the fragment (analysis.md line 312 wording): "CDEMO-USER-TYPE
is copied verbatim from the KSDS into the commarea … this unit provides no
signature or re-read to detect that." ● [app/cbl/COSGN00C.cbl:227].

States (state | persisted field | anchor):

| state | persisted field | anchor |
|---|---|---|
| ZEROED / unpopulated | `EIBCALEN = 0` fresh entry, or failed sign-on pass | [app/cbl/COSGN00C.cbl:80], [app/cbl/COSGN00C.cbl:98-102] ● |
| POPULATED (authenticated) | `CDEMO-FROM-TRANID='CC00'`, `CDEMO-FROM-PROGRAM='COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE` (`'A'`/`'U'`), `CDEMO-PGM-CONTEXT=0` | [app/cbl/COSGN00C.cbl:224-228], [app/cbl/COSGN00C.cbl:231-239] ● |

Transitions (transition | trigger | anchor | observed/○):

| transition | trigger | anchor | observed/○ |
|---|---|---|---|
| ZEROED → POPULATED | `COSGN00C` successful sign-on | [app/cbl/COSGN00C.cbl:223-228] | ● |
| POPULATED → ZEROED (or re-populated) | consumer return; `COADM01C`/`COMEN01C` out of scope | [app/cbl/COSGN00C.cbl:80], [app/cbl/COSGN00C.cbl:231-239] | ○ unobserved |
| POPULATED(role `'U'`) → POPULATED(role `'A'`) | nothing detects the overwrite | [app/cbl/COSGN00C.cbl:227] | ○ unobserved / not prevented |

---

## SM-C — Account record `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` (record `ACCOUNT-RECORD`) ●

Fragment sources: interest-calculation S1 **and** transaction-posting SM-post-3
(both cite the same KSDS [app/jcl/INTCALC.jcl:33-34],
[app/jcl/POSTTRAN.jcl:39-40]). Fields this pair of units reads/mutates:
`ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, plus read-only
`ACCT-CREDIT-LIMIT` [app/cbl/CBTRN02C.cbl:407],
`ACCT-EXPIRAION-DATE` [app/cbl/CBTRN02C.cbl:414], `ACCT-GROUP-ID`
[app/cbl/CBACT04C.cbl:210-213]. **No status/state-code field on the record was
read in either unit ○** (interest S1; posting SM-post-3 — the two fragments
agree, no disagreement).

```mermaid
stateDiagram-v2
  CARRYING --> POST_INTEREST : "interest batch: 1050-UPDATE-ACCOUNT, CBACT04C at account-change/EOF [app/cbl/CBACT04C.cbl:194-200], [app/cbl/CBACT04C.cbl:219-221] ● (job [app/jcl/INTCALC.jcl:22])"
  POST_INTEREST --> CARRYING : "posting: step-2 account update CBTRN02C [app/cbl/CBTRN02C.cbl:547-552] ● (order [app/cbl/CBTRN02C.cbl:440-442])"
  POST_INTEREST --> CARRYING : "posting REWRITE reason-109 fallthrough: reason 109 set, no abend, step 3 still runs [app/cbl/CBTRN02C.cbl:554-560]"
  CARRYING --> CARRYING : "unobserved ○ — nothing in either unit writes non-zero CYC-CREDIT/CYC-DEBIT (both units zero them only) [app/cbl/CBACT04C.cbl:353-354]"
  CARRYING --> CARRYING : "unobserved ○ — any other ACCT-CURR-BAL writer [app/cbl/CBACT04C.cbl:352]"
```

Note: the two state names are value-space labels, not a persisted field — the
fragment evidence reaches only the value space `(ACCT-CURR-BAL, CYC-CREDIT,
CYC-DEBIT)`; `POST_INTEREST` is the zeroed-pair value
[app/cbl/CBACT04C.cbl:353-354] ●. `CARRYING` (non-zero accumulators) is
inferred from posting's signed add [app/cbl/CBTRN02C.cbl:547-552] ◐.

States (state | persisted field | anchor):

| state | persisted field | anchor |
|---|---|---|
| CARRYING (value-space ○) | `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` | [app/cbl/CBACT04C.cbl:112, 352-354], [app/cbl/CBTRN02C.cbl:547-552] ● |
| POST_INTEREST (zeroed cycle pair) | `ACCT-CURR-CYC-CREDIT = 0`, `ACCT-CURR-CYC-DEBIT = 0` after `REWRITE` | [app/cbl/CBACT04C.cbl:353-356] ● |

Transitions (transition | trigger | anchor | observed/○):

| transition | trigger | anchor | observed/○ |
|---|---|---|---|
| (value-space) → POST_INTEREST | `1050-UPDATE-ACCOUNT` executed by `CBACT04C` at account-change or EOF: `ACCT-CURR-BAL += WS-TOTAL-INT` (signed, may decrease), `CYC-CREDIT = 0`, `CYC-DEBIT = 0`, `REWRITE FD-ACCTFILE-REC` | [app/cbl/CBACT04C.cbl:352-356], triggered [app/cbl/CBACT04C.cbl:194-200], [app/cbl/CBACT04C.cbl:219-221]; job [app/jcl/INTCALC.jcl:22] | ● (T1, interest S1) |
| (posting) → value-space mutation | `CBTRN02C` step 2: `ACCT-CURR-BAL += DALYTRAN-AMT`; `DALYTRAN-AMT >= 0` → `CYC-CREDIT` +=, else `CYC-DEBIT` += | [app/cbl/CBTRN02C.cbl:547-552] | ● (SM-post-3) |
| — (failure variant of the above) | step-2 `REWRITE` hits `INVALID KEY` → reason `109` set, **no abend**, master write still executes (partial-posting state) | [app/cbl/CBTRN02C.cbl:554-560], [app/cbl/CBTRN02C.cbl:562-579] | ● |
| non-zero CYC accumulation → CARRYING | — not in either unit's sources | [app/cbl/CBACT04C.cbl:353-354] | ○ unobserved (T2, interest S1) |
| any → ACCT-CURR-BAL by other writer | — not in either unit's sources | [app/cbl/CBACT04C.cbl:352] | ○ unobserved (T3, interest S1) |
| account lifecycle (open/closed/dormant) | — no such field or transition found in either unit | [app/cbl/CBACT04C.cbl:112, 352-354], [app/cbl/CBTRN02C.cbl:407, 414] | ○ unobserved (T4, interest S1) |

---

## SM-D — Daily-transaction record (state = file membership, no status field) ◐

Fragment source: transaction-posting SM-post-1 (plus SM-post-4). The 14-field
layouts contain **no** state/status field [app/cpy/CVTRA05Y.cpy:5-18],
[app/cpy/CVTRA06Y.cpy:5-18] ● — "state" being file membership is interpretation ◐.

```mermaid
stateDiagram-v2
  DAILY --> POSTED : "validation pass → master WRITE, CBTRN02C [app/cbl/CBTRN02C.cbl:562-579] (issued at [app/cbl/CBTRN02C.cbl:442]) ●"
  DAILY --> REJECTED : "fail-reason 100/101/102/103 → reject write, CBTRN02C [app/cbl/CBTRN02C.cbl:213-215], [app/cbl/CBTRN02C.cbl:446-465] ●"
  POSTED --> POSTED : "master del/define/seed rebuild, TRANFILE JCL [app/jcl/TRANFILE.jcl:32-75] ●; COMBTRAN REPRO BKUP+SYSTRAN [app/jcl/COMBTRAN.jcl:41-49] ●"
  REJECTED --> POSTED : "unobserved ○ — no reader of the rejects file in this unit (OUTPUT only [app/cbl/CBTRN02C.cbl:293])"
  DAILY --> DAILY : "unobserved ○ — nowhere in the unit's 9 files"
  POSTED --> REJECTED : "unobserved ○ — nowhere in the unit's 9 files"
  DAILY --> DAILY : "unobserved ○ — CBTRN01C header [app/cbl/CBTRN01C.cbl:5] claims DAILY → POSTED but all six files open INPUT [app/cbl/CBTRN01C.cbl:254], [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:291], [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:327], [app/cbl/CBTRN01C.cbl:345]; only observed effect is skip-within-DAILY [app/cbl/CBTRN01C.cbl:180-184]"
```

**Disagreement (kept verbatim, not reconciled):** the fragment records both
wordings of CBTRN01C: the header at [app/cbl/CBTRN01C.cbl:5] claims "Post the
records from daily transaction file" ◐-○ (operationally claimed transition,
unresolved role ○), **and** the code evidence "the code refutes this — header/
behavior divergence, confirmed ●" (all six opens INPUT
[app/cbl/CBTRN01C.cbl:254, 273, 291, 309, 327, 345], no WRITE/REWRITE in the
494-line program [app/cbl/CBTRN01C.cbl:22-494]). Both statements stand; the
diagram shows the claimed edge as unobserved.

States (state | persisted field | anchor):

| state | persisted field | anchor |
|---|---|---|
| DAILY | 350-byte daily record in `AWS.M2.CARDDEMO.DALYTRAN.PS` | [app/jcl/POSTTRAN.jcl:30-31] ● |
| POSTED | 14-field master record in `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (`KEYS(16 0)`) | [app/jcl/POSTTRAN.jcl:28-29], [app/jcl/TRANFILE.jcl:49-62] ● |
| REJECTED | 350-byte record + 80-byte validation trailer in `AWS.M2.CARDDEMO.DALYREJS(+1)` (LRECL 430) | [app/jcl/POSTTRAN.jcl:34-38], [app/jcl/DALYREJS.jcl:21-29] ● |

Transitions (transition | trigger | anchor | observed/○):

| transition | trigger | anchor | observed/○ |
|---|---|---|---|
| DAILY → POSTED | validation pass, `CBTRN02C` master `WRITE` | [app/cbl/CBTRN02C.cbl:562-579], issued [app/cbl/CBTRN02C.cbl:442] | ● |
| DAILY → REJECTED | reason 100/101/102/103, `CBTRN02C` reject `WRITE` | [app/cbl/CBTRN02C.cbl:213-215], [app/cbl/CBTRN02C.cbl:446-465] | ● |
| POSTED → POSTED (rebuild) | `TRANFILE` delete+define+seed; `COMBTRAN` REPRO BKUP+SYSTRAN | [app/jcl/TRANFILE.jcl:32-75], [app/jcl/COMBTRAN.jcl:41-49] | ● |
| REJECTED → POSTED (retry) | — no reader of the rejects file in this unit | [app/cbl/CBTRN02C.cbl:293] | ○ unobserved |
| DAILY → DAILY | — not in the unit's 9 files | (fragment SM-post-1) | ○ unobserved |
| POSTED → REJECTED | — not in the unit's 9 files | (fragment SM-post-1) | ○ unobserved |
| DAILY → POSTED (claimed by CBTRN01C header) | — refuted in code; skip-only behavior | [app/cbl/CBTRN01C.cbl:5] vs [app/cbl/CBTRN01C.cbl:180-184] | ○ unobserved (**disagreement** ●) |

---

## SM-E — TCATBAL category-balance record `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` ●

Fragment source: transaction-posting SM-post-2. Record key
`(ACCT-ID, TYPE-CD, CAT-CD)` = 17 bytes
[app/cbl/CBTRN02C.cbl:93-96]; value `TRAN-CAT-BAL` inside opaque
`FD-FD-TRAN-CAT-DATA PIC X(33)` [app/cbl/CBTRN02C.cbl:97] ● (field type
declared outside the unit ○).

**Disagreement (kept verbatim, not reconciled):** interest-calculation lists
TCATBAL as a non-qualifying entity — "read sequentially, never rewritten —
opened INPUT [app/cbl/CBACT04C.cbl:236]; no mutation in this unit ●" [app/cbl/CBACT04C.cbl:188-222] —
**while** transaction-posting owns the create/increment write
[app/cbl/CBTRN02C.cbl:504-510], [app/cbl/CBTRN02C.cbl:526-542]. Both wordings
are true in their respective units; the merged machine below carries both.

```mermaid
stateDiagram-v2
  ABSENT --> EXISTING : "INVALID KEY on read → INITIALIZE + TRAN-CAT-BAL = amount + WRITE, CBTRN02C [app/cbl/CBTRN02C.cbl:473-479], [app/cbl/CBTRN02C.cbl:504-510] ●"
  EXISTING --> EXISTING : "ADD + REWRITE, CBTRN02C [app/cbl/CBTRN02C.cbl:526-542] ●"
  EXISTING --> ABSENT : "unobserved ○ — fragment states 'no delete path exists in the unit's 9 files' [app/cbl/CBTRN02C.cbl:526-542]"
```

States (state | persisted field | anchor):

| state | persisted field | anchor |
|---|---|---|
| ABSENT | no record for key (read status `'23'`) | [app/cbl/CBTRN02C.cbl:473-479] ● (acceptance of `'00'`/`'23'` [app/cbl/CBTRN02C.cbl:481-493]) |
| EXISTING | `TRAN-CAT-BAL` inside `FD-FD-TRAN-CAT-DATA PIC X(33)` | [app/cbl/CBTRN02C.cbl:91-97] ● |

Transitions (transition | trigger | anchor | observed/○):

| transition | trigger | anchor | observed/○ |
|---|---|---|---|
| ABSENT → EXISTING | `CBTRN02C` create: `INITIALIZE`, `TRAN-CAT-BAL` = amount, `WRITE` | [app/cbl/CBTRN02C.cbl:473-479], [app/cbl/CBTRN02C.cbl:504-510] | ● |
| EXISTING → EXISTING | `CBTRN02C` `ADD` + `REWRITE` | [app/cbl/CBTRN02C.cbl:526-542] | ● |
| EXISTING → ABSENT | — no delete path in the unit's 9 files | [app/cbl/CBTRN02C.cbl:526-542] (evidence set) | ○ unobserved |
| state field on the record | — none observed; value field is opaque `X(33)` | [app/cbl/CBTRN02C.cbl:97] | ○ |
| (interest unit) sequential read | `CBACT04C` opens INPUT, reads only | [app/cbl/CBACT04C.cbl:236], [app/cbl/CBACT04C.cbl:188-222] | ● (non-qualifying per that fragment) |

Cross-unit contract the fragments agree on: sorted/contiguous by account
ordering of TCATBALF is an external contract — who populates/sorts it is not
in either unit ○ (interest RULE-int-07, [app/cbl/CBACT04C.cbl:194-200]).

---

## SM-F — Rejects GDG `AWS.M2.CARDDEMO.DALYREJS` (LIMIT(5) SCRATCH) ●

Fragment source: transaction-posting SM-post-5.

```mermaid
stateDiagram-v2
  NO_GEN --> GEN_1 : "POSTTRAN opens DALYREJS(+1) OUTPUT and appends rejects [app/jcl/POSTTRAN.jcl:34-38], [app/cbl/CBTRN02C.cbl:293] ●"
  GEN_1 --> PURGED : "SCRATCH auto-removes beyond 5 generations [app/jcl/DALYREJS.jcl:21-29] ●"
  GEN_1 --> GEN_1 : "further appends to +1 in the same run [app/cbl/CBTRN02C.cbl:213-215]"
  PURGED --> GEN_1 : "unobserved ○ — no reader of the GDG in this unit (REPOST from GDG "
```

States (state | persisted field | anchor):

| state | persisted field | anchor |
|---|---|---|
| NO_GEN | no generation data | [app/jcl/DALYREJS.jcl:21-29] ● |
| GEN_1..GEN_5 | up to 5 SCRATCH generations, LRECL 430 | [app/jcl/DALYREJS.jcl:21-29], [app/jcl/POSTTRAN.jcl:34-38] ● |
| PURGED | auto-removed beyond limit | [app/jcl/DALYREJS.jcl:21-29] ● |

Transitions (transition | trigger | anchor | observed/○):

| transition | trigger | anchor | observed/○ |
|---|---|---|---|
| NO_GEN → +1 | `POSTTRAN` opens `DALYREJS(+1)` OUTPUT, appends rejects | [app/jcl/POSTTRAN.jcl:34-38], [app/cbl/CBTRN02C.cbl:293] | ● |
| +N → PURGED | SCRATCH auto-removal beyond 5 generations | [app/jcl/DALYREJS.jcl:21-29] | ● |
| REJECTED → re-posted from GDG | — no reader of the GDG in this unit | [app/jcl/DALYREJS.jcl:21-29] | ○ unobserved |

---

## Not qualifying / out of scope as state machines (evidence)

Entities the fragments checked and excluded from the system machines:

- `TRAN-CAT-BAL-RECORD` as **interest-unit** input: read sequentially, never
  rewritten — opened INPUT [app/cbl/CBACT04C.cbl:236]; no mutation in that
  unit ● [app/cbl/CBACT04C.cbl:188-222] (writer lives in posting — SM-E).
- `DIS-GROUP-RECORD` (DISCGRP): read-only [app/cbl/CBACT04C.cbl:415-460];
  opened INPUT [app/cbl/CBACT04C.cbl:272] ●.
- `CARD-XREF-RECORD` (XREF): read-only [app/cbl/CBACT04C.cbl:393-398]; opened
  INPUT [app/cbl/CBACT04C.cbl:254] ●.
- `TRAN-RECORD` (SYSTRAN) as produced by the interest run: created by `WRITE`
  each run, not mutated in place [app/cbl/CBACT04C.cbl:500-514] ● — generated
  output, consumed by `COMBTRAN` REPRO [app/jcl/COMBTRAN.jcl:41-49] (that
  consumption **is** a transition, shown in SM-D).
- `WS-TRANID-SUFFIX`: mutated `ADD 1` [app/cbl/CBACT04C.cbl:474] but working-
  storage only, not persisted across runs [app/cbl/CBACT04C.cbl:173] ●.
- BMS map items (`COSGN0AI`/`COSGN0AO`, [app/cpy-bms/COSGN00.CPY:17],
  [app/cpy-bms/COSGN00.CPY:85-152]) and WS fields of `COSGN00C`: transient ●
  [app/cbl/COSGN00C.cbl:36-46].
- `SEC-USER-DATA` at runtime: read-only [app/cbl/COSGN00C.cbl:211-257] ●
  (mutation is the seed job only — SM-A).
