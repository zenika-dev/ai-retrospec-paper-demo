# State machines (Lens 2 — business knowledge)

One `stateDiagram-v2` per entity whose state is **persisted AND mutated** within
the three in-scope units. Every state/transition that matters traces to a
`file:line` anchor; transitions the source does not let us observe are drawn
**dashed** (`--`) and labelled `(unobserved)`, never omitted. Confidence glyphs:
`●` confirmed / `◐` inferred / `○` gap.

In-scope units: `interest-calculation` (CBACT04C), `transaction-posting`
(CBTRN02C/CBTRN01C), `authentication-and-session` (COSGN00C).

> **Card / customer master:** no in-scope program persists or mutates a
> `CARD-RECORD` or `CUST-RECORD` state — `CARD-FILE` is opened by CBTRN01C
> and never read in its main loop
> [app/cbl/CBTRN01C.cbl:46-50][app/cbl/CBTRN01C.cbl:164-186], and
> `CUSTOMER-FILE` likewise
> [app/cbl/CBTRN01C.cbl:34-38][app/cbl/CBTRN01C.cbl:164-186]. Their
> state is therefore **unobservable** in these three units (○), so no
> fabricated diagram is drawn.

---

## 1. Account master — `ACCOUNT-RECORD` in `ACCTDATA.VSAM.KSDS`

Persisted, distinguishable state is defined by the signed money fields
`ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`
[app/cpy/CVACT01Y.cpy:7-14], the limit `ACCT-CREDIT-LIMIT`
[app/cpy/CVACT01Y.cpy:8], the expiry `ACCT-EXPIRAION-DATE`
[app/cpy/CVACT01Y.cpy:11], and an `ACCT-ACTIVE-STATUS` flag
[app/cpy/CVACT01Y.cpy:6] that no in-scope program reads (see note below).

```mermaid
stateDiagram-v2
    direction LR
    [*] --> In_Limit
    state In_Limit : In_Limit (transient)\nGATE PREDICATE, not an account field\nACCT-CREDIT-LIMIT >= CYC-CREDIT - CYC-DEBIT\ninputs persisted [app/cpy/CVACT01Y.cpy:13-14]\nevaluated at [app/cbl/CBTRN02C.cbl:407-413]
    state Over_Limit : Over_Limit (transient)\nGATE PREDICATE, not an account field\ntesting CYC-CREDIT - CYC-DEBIT + AMT > ACCT-CREDIT-LIMIT\n[app/cbl/CBTRN02C.cbl:403-413]
    state Cycle_Reset : Cycle_Reset\nCYC-CREDIT = 0 and CYC-DEBIT = 0\n[app/cbl/CBACT04C.cbl:353-354]
    state Expired : Expired\nACCT-EXPIRAION-DATE < TRAN date (10-char string compare)\n[app/cbl/CBTRN02C.cbl:414-420][app/cpy/CVACT01Y.cpy:11]
    state Rejected_102 : Rejected_102\nover-limit daily txn: no state change\n[app/cbl/CBTRN02C.cbl:410-413]

    In_Limit --> Over_Limit : CBTRN02C post txn\nADD DALYTRAN-AMT TO CYC-CREDIT/CYC-DEBIT then REWRITE\n[app/cbl/CBTRN02C.cbl:547-559] ●
    In_Limit --> Cycle_Reset : CBACT04C interest run\nADD WS-TOTAL-INT TO ACCT-CURR-BAL\nMOVE 0 to CYC-CREDIT / CYC-DEBIT\nREWRITE\n[app/cbl/CBACT04C.cbl:352-356] ●
    Cycle_Reset --> In_Limit : next cycle begins\nnew postings re-accumulate\n[app/cbl/CBTRN02C.cbl:549-551] ◐

    In_Limit --> Rejected_102 : daily txn would exceed limit\nREJECT reason 102, no balance write\n[app/cbl/CBTRN02C.cbl:407-413][446-465] ●
    Rejected_102 --> In_Limit : record appended to DALYREJS(+1)\nstate returns to prior cycle totals\n[app/cbl/CBTRN02C.cbl:446-465][app/jcl/POSTTRAN.jcl:36] ●

    In_Limit --> Expired : CALENDAR passes ACCT-EXPIRAION-DATE\n(unobserved — no in-scope code changes this field)\n[app/cpy/CVACT01Y.cpy:11] ○
    Expired --> In_Limit : re-issue / re-date\n(unobserved — COACTUPC / other out-of-scope program)\n[app/cbl/COSGN00C.cbl:232 (target out of scope)] ○

    note left of Over_Limit
        TRANSIENT STATE GUARD: In_Limit and Over_Limit are NOT
        persisted account states. No field of ACCOUNT-RECORD
        stores a limit-status flag — the record carries only the
        inputs CYC-CREDIT / CYC-DEBIT / ACCT-CREDIT-LIMIT
        [app/cpy/CVACT01Y.cpy:8][app/cpy/CVACT01Y.cpy:13-14].
        Both states are computed gate predicates evaluated solely
        at the CBTRN02C validation
        [app/cbl/CBTRN02C.cbl:407-413]; nothing persists them,
        so "In_Limit" on the next run is recomputed from the
        same fields, never read back.
    end note
    note right of In_Limit
        ACCT-ACTIVE-STATUS field exists [app/cpy/CVACT01Y.cpy:6]
        but NO in-scope program reads or gates on it:
        rg 'ACCT-ACTIVE-STATUS' over the 3 in-scope cbl files
        returns zero matches. Flagged unguarded (feeds S2),
        not written into anomalies.md (Lens 1).
    end note
```

**States:** In_Limit, Over_Limit, Cycle_Reset, Expired, Rejected_102.
Cycle_Reset, Expired, Rejected_102 trace to a persisted field or an in-scope
program write, ●; **In_Limit and Over_Limit are transient** — they are gate
predicates recomputed from the persisted inputs at
[app/cbl/CBTRN02C.cbl:407-413] and stored in no account field, so the diagram
uses them as named guards over the same record, not as two persisted
configurations. ●

**Transitions:**
- In_Limit → Over_Limit: CBTRN02C posting, [app/cbl/CBTRN02C.cbl:547-559] ●
- In_Limit → Cycle_Reset: CBACT04C interest write-back, [app/cbl/CBACT04C.cbl:352-356] ●
- Cycle_Reset → In_Limit: re-accumulation by CBTRN02C, [app/cbl/CBTRN02C.cbl:549-551] ◐
- In_Limit → Rejected_102 → In_Limit: CBTRN02C validation + rejects,
  [app/cbl/CBTRN02C.cbl:407-413][446-465] ●
- In_Limit ↔ Expired: dashed `(unobserved)` — calendar pass and re-issue are not
  performed by in-scope programs
  [app/cpy/CVACT01Y.cpy:11] ○

---

## 2. Category-balance — `TRAN-CAT-BAL-RECORD` in `TCATBALF.VSAM.KSDS`

Persisted state = signed balance `TRAN-CAT-BAL PIC S9(09)V99`
[app/cpy/CVTRA01Y.cpy:9], keyed by
`(TRANCAT-ACCT-ID, TRANCAT-TYPE-CD, TRANCAT-CD)`
[app/cpy/CVTRA01Y.cpy:5-8].

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Absent
    state Absent : Absent\nnot present in TCATBALF\n[app/cbl/CBTRN02C.cbl:474-479 INVALID KEY]
    state Positive : Positive\nTRAN-CAT-BAL > 0\n[app/cpy/CVTRA01Y.cpy:9]
    state Negative : Negative\nTRAN-CAT-BAL < 0\n[app/cpy/CVTRA01Y.cpy:9 signed S9(09)V99]

    Absent --> Positive : CBTRN02C 2700-A-CREATE\nADD DALYTRAN-AMT (amt >= 0) TO TRAN-CAT-BAL = AMT\nWRITE\n[app/cbl/CBTRN02C.cbl:503-510] ●
    Absent --> Negative : CBTRN02C 2700-A-CREATE (amt < 0)\nWRITE\n[app/cbl/CBTRN02C.cbl:503-510] ●
    Positive --> Negative : CBTRN02C 2700-B-UPDATE\nADD negative DALYTRAN-AMT, REWRITE\n[app/cbl/CBTRN02C.cbl:526-528] ●
    Negative --> Positive : CBTRN02C 2700-B-UPDATE\nADD positive DALYTRAN-AMT, REWRITE\n[app/cbl/CBTRN02C.cbl:526-528] ●
    Positive --> Positive : CBTRN02C 2700-B-UPDATE (amt >= 0)\n[app/cbl/CBTRN02C.cbl:526-528] ●
    Negative --> Negative : CBTRN02C 2700-B-UPDATE (amt < 0)\n[app/cbl/CBTRN02C.cbl:526-528] ●

    note right of Absent
        CBACT04C OPENs TCATBALF as INPUT and reads
        TRAN-CAT-BAL as the interest basis
        [app/cbl/CBACT04C.cbl:236][app/cbl/CBACT04C.cbl:464-465].
        It does NOT mutate this entity in-scope —
        the interest basis is consumed, not reset.
    end note
```

**States:** Absent, Positive, Negative — each traced to the signed field
[app/cpy/CVTRA01Y.cpy:9] ● or the INVALID KEY branch
[app/cbl/CBTRN02C.cbl:474-479] ●.

**Transitions:** Absent→Positive / Absent→Negative / Positive↔Negative —
all triggered by CBTRN02C 2700-A / 2700-B, [app/cbl/CBTRN02C.cbl:503-510]
[526-528] ●. No unobserved transitions: the only in-scope writer is CBTRN02C.

---

## 3. Transaction master — `TRAN-RECORD` in `TRANSACT.VSAM.KSDS`

Persisted state = the 350-byte master record
[app/cpy/CVTRA05Y.cpy:4-18], keyed by `TRAN-ID` (16 bytes) and indexed on
`TRAN-PROC-TS` [app/jcl/TRANFILE.jcl:53, 84-92].

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Daily_Feed
    state Daily_Feed : Daily_Feed\nDALYTRAN.PS row, not yet posted\n[app/cpy/CVTRA06Y.cpy:4-18]
    state Posted : Posted\nrecord in TRANSACT.VSAM.KSDS\n[app/cbl/CBTRN02C.cbl:562-579][app/cbl/CBACT04C.cbl:500]
    state Rejected : Rejected\nrecord in DALYREJS(+1)\n[app/cbl/CBTRN02C.cbl:446-465][app/jcl/POSTTRAN.jcl:36]
    state Rebuilt : Rebuilt\nKSDS re-defined + seed REPRO by TRANFILE job\n[app/jcl/TRANFILE.jcl:49-74]

    Daily_Feed --> Posted : CBTRN02C 2900-WRITE-TRANSACTION-FILE\n2900 WRITE FD-TRANFILE-REC FROM TRAN-RECORD\n[app/cbl/CBTRN02C.cbl:562-579] ●
    Daily_Feed --> Rejected : CBTRN02C 2500-WRITE-REJECT-REC\nvalidation failed (100/101/102/103)\n[app/cbl/CBTRN02C.cbl:446-465] ●
    Posted --> Posted : CBACT04C 1300-B interest settlement\nWRITE additional TRAN-RECORD row\n[app/cbl/CBACT04C.cbl:500] ●
    Posted --> Rebuilt : TRANFILE job (out-of-scope JCL)\nDELETE + DEFINE + REPRO from .PS.INIT\n[app/jcl/TRANFILE.jcl:49-74] ◐
    Rejected --> Daily_Feed : re-process from rejects\n(unobserved — no in-scope program re-reads DALYREJS)\n[app/cbl/COSGN00C.cbl:232 (target out of scope)] ○
    Rebuilt --> Daily_Feed : next POSTTRAN run resumes\n(unobserved — JCL orchestration, not code)\n[app/jcl/TRANFILE.jcl:116-122] ○

    note right of Posted
        POSTTRAN binds TRANFILE to the KSDS
        [app/jcl/POSTTRAN.jcl:29] and the AIX on
        TRAN-PROC-TS is built by TRANFILE /
        TRANIDX [app/jcl/TRANFILE.jcl:82-112][app/jcl/TRANIDX.jcl:25-54].
    end note
```

**States:** Daily_Feed, Posted, Rejected, Rebuilt — each traced to a persisted
record or to an in-scope/out-of-scope writer. ●

**Transitions:**
- Daily_Feed → Posted: CBTRN02C, [app/cbl/CBTRN02C.cbl:562-579] ●
- Daily_Feed → Rejected: CBTRN02C, [app/cbl/CBTRN02C.cbl:446-465] ●
- Posted → Posted (add settlement row): CBACT04C, [app/cbl/CBACT04C.cbl:500] ●
- Posted → Rebuilt: TRANFILE job, [app/jcl/TRANFILE.jcl:49-74] ◐
- Rejected → Daily_Feed: dashed `(unobserved)` — no in-scope reprocessor ○
- Rebuilt → Daily_Feed: dashed `(unobserved)` — JCL orchestration ○

---

## 4. Sign-on session — CICS transaction `CC00` (COSGN00C)

The session itself is **not persisted** inside the three in-scope units — the
only persisted state is the credential row in `USRSEC` (read-only in scope,
[app/cbl/COSGN00C.cbl:211-219]) and the in-memory commarea
[app/cpy/COCOM01Y.cpy:19-44]. Session state is included because the task
enumerates it; all transitions trace to COSGN00C lines; the downstream
re-authentication is `(unobserved)` because `COADM01C`/`COMEN01C` are outside
the three in-scope units [app/cbl/COSGN00C.cbl:232, 237] ○.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Signon_Screen
    state Signon_Screen : Signon_Screen\nblank or re-sent sign-on map CC00\n[app/cbl/COSGN00C.cbl:80-83]
    state Wrong_Password : Wrong_Password\n'Wrong Password. Try again', re-focus PASSWD\n[app/cbl/COSGN00C.cbl:241-246]
    state User_Not_Found : User_Not_Found\n'User not found. Try again', re-focus USERID\n[app/cbl/COSGN00C.cbl:247-251]
    state Read_Failure : Read_Failure\n'Unable to verify the User'\n[app/cbl/COSGN00C.cbl:252-256]
    state Admin_Session : Admin_Session\none-way XCTL COADM01C (CDEMO-USER-TYPE='A')\n[app/cbl/COSGN00C.cbl:231-234]
    state User_Session : User_Session\none-way XCTL COMEN01C (CDEMO-USER-TYPE='U')\n[app/cbl/COSGN00C.cbl:236-239]
    state Signed_Off : Signed_Off\nPF3 thank-you, bare RETURN to CC00\n[app/cbl/COSGN00C.cbl:88-90, 162-172]

    Signon_Screen --> Wrong_Password : ENTER with wrong password\n[app/cbl/COSGN00C.cbl:223, 241-246] ●
    Signon_Screen --> User_Not_Found : ENTER with unknown id (READ RESP 13)\n[app/cbl/COSGN00C.cbl:211-219, 247-251] ●
    Signon_Screen --> Read_Failure : ENTER with READ RESP not 0/13\n[app/cbl/COSGN00C.cbl:252-256] ●
    Signon_Screen --> Admin_Session : password + SEC-USR-TYPE='A'\n[app/cbl/COSGN00C.cbl:223-234] ●
    Signon_Screen --> User_Session : password + SEC-USR-TYPE='U'\n[app/cbl/COSGN00C.cbl:223-239] ●
    Wrong_Password --> Signon_Screen : operator re-enters\n[app/cbl/COSGN00C.cbl:246] ◐
    User_Not_Found --> Signon_Screen : operator re-enters\n[app/cbl/COSGN00C.cbl:251] ◐
    Admin_Session --> Signed_Off : sign-off from admin menu\n(unobserved — COADM01C out of scope)\n[app/cbl/COSGN00C.cbl:232 (target)] ○
    Admin_Session --> Signon_Screen : admin menu returns to sign-on\n(unobserved — one-way XCTL, no observed path back)\n[app/cbl/COSGN00C.cbl:232-234] ○
    User_Session --> Signed_Off : sign-off from user menu\n(unobserved — COMEN01C out of scope)\n[app/cbl/COSGN00C.cbl:237 (target)] ○
    User_Session --> Signon_Screen : user menu returns to sign-on\n(unobserved — one-way XCTL)\n[app/cbl/COSGN00C.cbl:236-239] ○

    note right of Signon_Screen
        Session state is NOT persisted in the
        three in-scope units. Only the USRSEC
        credential is read [app/cbl/COSGN00C.cbl:211-219];
        the identity is carried in-memory in
        CARDDEMO-COMMAREA [app/cpy/COCOM01Y.cpy:19-44].
        No lockout / attempt counter exists:
        Wrong_Password and User_Not_Found both
        simply re-send the screen [app/cbl/COSGN00C.cbl:241-256].
    end note
```

**States:** Signon_Screen, Wrong_Password, User_Not_Found, Read_Failure,
Admin_Session, User_Session, Signed_Off — each traced to an in-scope
COSGN00C line. ●

**Transitions:**
- Signon_Screen → Wrong_Password / User_Not_Found / Read_Failure / Admin_Session /
  User_Session — all [app/cbl/COSGN00C.cbl:223-256] ●
- Wrong_Password → Signon_Screen, User_Not_Found → Signon_Screen — re-entry
  [app/cbl/COSGN00C.cbl:246, 251] ◐
- Admin_Session / User_Session → Signed_Off / Signon_Screen — dashed
  `(unobserved)` because the targets `COADM01C`/`COMEN01C` are out of scope
  [app/cbl/COSGN00C.cbl:232, 237] ○

---

## Summary

| # | Entity (persisted) | States | Observed transitions | Unobserved (dashed) |
|---|---|---|---|---|
| 1 | `ACCOUNT-RECORD` / ACCTDATA KSDS | In_Limit, Over_Limit, Cycle_Reset, Expired, Rejected_102 | 4 | 2 (In_Limit ↔ Expired) |
| 2 | `TRAN-CAT-BAL-RECORD` / TCATBALF KSDS | Absent, Positive, Negative | 6 | 0 |
| 3 | `TRAN-RECORD` / TRANSACT KSDS | Daily_Feed, Posted, Rejected, Rebuilt | 3 | 2 (Rejected → Daily_Feed; Rebuilt → Daily_Feed) |
| 4 | Sign-on session (CC00) — not persisted in scope | 7 states | 7 | 4 (admin/user menu returns) |

Card / customer master diagrams deliberately omitted — no in-scope persistence
or mutation observed (○); see the note at the top.
