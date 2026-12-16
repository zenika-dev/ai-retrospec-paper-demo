# Anomalies — system report (Lens 1, anomaly hunt)

## 0. Coverage — **INCOMPLETE: 3 of 15 units**

**Excavation is incomplete. This report covers 3 of the 15 analysis units.**

| Covered (excavated and judged) | Not covered |
|---|---|
| `interest-calculation`, `transaction-posting`, `authentication-and-session` | the **twelve** remaining units |

The twelve remaining units have **not been excavated**. No anomaly hunt has been
run against them, no candidate was judged in them and no class was inspected in
them. **Any area of the system not named above must be read as "not yet
analysed", never as "clean".** The absence of a finding for a unit, a program or
a class outside the three covered units carries no information whatsoever.

Two files that belong to *unexcavated* units were nevertheless read during the
correction pass, because they resolve questions the covered units could not
close on their own — `app/jcl/TRANBKP.jcl` and `app/cbl/CBIMPORT.cbl`. Everything
drawn from them is marked and glyphed as evidence from outside the analysed
scope; see **§7**.

Catalog: `.specify/extensions/retrospec/references/anomaly-checklist.md`
(catalog_version 1), all 12 classes, applied literally, per unit.
Glyphs per `.specify/extensions/retrospec/references/confidence.md`:
`●` CONFIRMED (the anchor proves it) · `◐` INFERRED · `○` GAP.

**81 findings — 8 Critical, 27 High, 32 Medium, 14 Low.**
**6 of them are cross-unit** and are presented once, as first-class findings, in
**§2**; they are the results a per-unit analysis structurally cannot produce.
Ids (`A-INT-NN`, `A-POST-NN`, `A-AUTH-NN`) are stable and are **never**
renumbered — later phases and the traceability gate reference them.

---

## 1. Summary

Ordered by severity, then by unit (`cross-unit` first within each band).
`⇄` marks a cross-unit finding, presented in §2.

| Id | Class | Severity | Unit | Summary |
|---|---|---|---|---|
| A-INT-12 | D6 | **Critical** | interest-calculation | The last account of every run has its interest written but never posted |
| A-INT-26 | D9 | **Critical** | interest-calculation | On abend the transaction file is deleted while the balance updates survive |
| A-POST-01 | D9 | **Critical** | transaction-posting | `OPEN OUTPUT` on the live transaction master wipes it every run |
| A-POST-04 | D2 | **Critical** | transaction-posting | Read-add-`REWRITE` on shared VSAM: no serialisation, no unit of work |
| A-POST-05 | D2 | **Critical** | transaction-posting | No duplicate detection: posting is not idempotent, and the evidence hides it |
| A-POST-06 | D7 | **Critical** | transaction-posting | The account `REWRITE` status is never checked; a failed account update still posts |
| A-AUTH-01 | S1 | **Critical** | authentication-and-session | Passwords stored and compared in clear text |
| A-AUTH-02 | S1 | **Critical** | authentication-and-session | Entire user population seeded with clear-text passwords in a source-controlled JCL member |
| ⇄ A-INT-29 / A-POST-31 | D2 | **High** | cross-unit (interest ↔ posting) | Interest `TRAN-ID`s are byte-identical run to run and become the live master's 16-byte primary key one job later |
| ⇄ A-INT-28 | D4 | **High** | cross-unit (interest ↔ posting) | The monthly divisor is applied to a category bucket nothing ever resets |
| ⇄ A-POST-29 | D8 | **High** | cross-unit (posting ↔ interest) | The credit-limit test never reads the balance it is named to bound |
| ⇄ A-POST-30 | D8 | **High** | cross-unit (posting ↔ interest) | Every successful interest run restores full available credit regardless of the balance (fail-open) |
| ⇄ A-POST-15 | D7 | **High** | cross-unit (posting ↔ interest) | `COMBTRAN` reloads the live master from an unchecked step, and the job ordering it depends on is asserted nowhere |
| A-INT-01 | D1 | **High** | interest-calculation | The `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch can never execute |
| A-INT-02 | D2 | **High** | interest-calculation | `ACCT-CURR-BAL` is read-modified-rewritten on a `DISP=SHR` KSDS with no serialization |
| A-INT-03 | D2 | **High** | interest-calculation | Transaction ids are minted from an operator-supplied date plus a volatile 6-digit counter |
| A-INT-05 | D4 | **High** | interest-calculation | The magic divisor `1200` is the entire accrual period model |
| A-INT-06 | D4 | **High** | interest-calculation | No `ON SIZE ERROR`, no `ROUNDED`, and an accumulator narrower than its target |
| A-INT-09 | D5 | **High** | interest-calculation | The run date is an unvalidated string that never reaches the computation |
| A-INT-13 | D7 | **High** | interest-calculation | A missing rate row silently substitutes `DEFAULT`, whose rates differ; a second miss abends mid-run |
| A-INT-14 | D7 | **High** | interest-calculation | A credit balance silently produces negative interest and a negative transaction |
| A-INT-19 | S2 (+D8) | **High** | interest-calculation | The account status and credit limit are never examined |
| A-POST-02 | D9 | **High** | transaction-posting | The rejects generation is deleted exactly when it is needed |
| A-POST-07 | D8 | **High** | transaction-posting | Validation order: reject reason 102 is overwritten by 103 |
| A-POST-08 | D8 | **High** | transaction-posting | Reason 109 is set but can never be read |
| A-POST-09 | D8 | **High** | transaction-posting | Sign inconsistency: a payment raises the measured exposure |
| A-POST-11 | D4 | **High** | transaction-posting | The limit test's work field is one digit narrower than its operands |
| A-POST-14 | D7 | **High** | transaction-posting | `INVALID KEY`-only handling launders I/O failures into business rejects |
| A-POST-16 | D7 | **High** | transaction-posting | `TRANFILE` can leave the CICS region without its transaction master |
| A-POST-25 | S2 | **High** | transaction-posting | No account-status or card entitlement check on the money path |
| A-AUTH-03 | S1 | **High** | authentication-and-session | Submitted clear-text password is re-transmitted to the terminal on every failed attempt |
| A-AUTH-04 | S2 | **High** | authentication-and-session | Role decision tests only for `'A'`; every other value silently grants regular-user access |
| A-AUTH-05 | S2 | **High** | authentication-and-session | No attempt counter, lockout, back-off or audit of sign-on |
| A-AUTH-09 | D7 | **High** | authentication-and-session | `RECEIVE` captures `RESP`/`RESP2` and never tests them |
| ⇄ A-INT-18 | D8 | Medium | cross-unit (interest ↔ posting) | The interest job silently resets cycle totals, and only for accounts that have balance rows |
| ⇄ A-POST-10 | D8 | Medium | cross-unit (posting ↔ interest) | The credit-limit rule depends on an unenforced cross-job precondition (fail-closed) |
| A-INT-04 | D3 | Medium | interest-calculation | `1400-COMPUTE-FEES` is an empty stub the JCL advertises as implemented |
| A-INT-07 | D4 | Medium | interest-calculation | Interest transactions are stamped with literals that no rate row matches |
| A-INT-10 | D5 | Medium | interest-calculation | The rate table cannot express a rate change over time |
| A-INT-15 | D7 | Medium | interest-calculation | On `INVALID KEY` the rate record is left holding the previous account's rate |
| A-INT-16 | D7 | Medium | interest-calculation | The rate table is replaced wholesale with the delete's return code swallowed |
| A-INT-17 | D7 | Medium | interest-calculation | The card carried on the interest transaction is whichever one the alternate index returns |
| A-INT-20 | D8 | Medium | interest-calculation | A record counter is maintained and never read; every balance is dumped to SYSOUT instead |
| A-INT-21 | D8 | Medium | interest-calculation | 76 bytes of every transaction description are never assigned |
| A-INT-25 | D9 | Medium | interest-calculation | Every abend path exits with all five files still open |
| A-INT-27 | S3 | Medium | interest-calculation | The JCL PARM is consumed without any length or format validation |
| A-INT-30 | D8 | Medium | interest-calculation | The transaction record's trailing 20-byte `FILLER` is never assigned here either |
| A-POST-03 | D9 | Medium | transaction-posting | Every error path exits with all six files open |
| A-POST-12 | D4 | Medium | transaction-posting | No `ON SIZE ERROR` on any money `ADD`: silent wraparound |
| A-POST-17 | D7 | Medium | transaction-posting | `TRANIDX` is not re-runnable but does not fail fatally |
| A-POST-19 | D6 | Medium | transaction-posting | `CBTRN01C` loop tail: the last record is processed twice |
| A-POST-20 | D1 | Medium | transaction-posting | Three files opened, enqueued and closed without a single `READ` |
| A-POST-22 | D3 | Medium | transaction-posting | A program named and commented as a poster that posts nothing |
| A-POST-23 | D5 | Medium | transaction-posting | The expiry check compares two strings whose date format is declared nowhere |
| A-POST-26 | D8 | Medium | transaction-posting | Records are written with bytes no statement ever defines |
| A-POST-28 | adjacent to S1 | Medium | transaction-posting | Full card number echoed unmasked to job output |
| A-AUTH-06 | S2 | Medium | authentication-and-session | Authorisation carried forward as plain commarea data, decided once |
| A-AUTH-07 | S2 | Medium | authentication-and-session | Failure messages distinguish an unknown user from a wrong password |
| A-AUTH-08 | S3 | Medium | authentication-and-session | Credentials upper-cased before comparison; no other validation of either field |
| A-AUTH-10 | D7 | Medium | authentication-and-session | `WHEN OTHER` on the file response collapses every error into one message and discards `RESP2` |
| A-AUTH-11 | D7 | Medium | authentication-and-session | Eight of the ten `EXEC CICS` commands carry no response check at all |
| A-AUTH-12 | D7 | Medium | authentication-and-session | No step of the security-file job is conditioned on the previous step's return code |
| A-AUTH-13 | D1 | Medium | authentication-and-session | The "Please enter Password ..." branch cannot be reached by pressing ENTER on a map this program sent |
| A-AUTH-14 | D4 | Medium | authentication-and-session | Hard 8-character credential ceiling, and an 8-underscore prefill that makes shorter passwords unusable |
| A-AUTH-15 | D8 | Medium | authentication-and-session | The inbound commarea is never read, and the outbound one is built from partly uninitialised storage |
| A-AUTH-17 | D9 | Medium | authentication-and-session | The setup job deletes and redefines the security KSDS with no close/reopen of the online file |
| A-INT-08 | D4 | Low | interest-calculation | Control-position literals: `'DEFAULT'`, abend code `999`, the 6-digit id ceiling |
| A-INT-11 | D5 | Low | interest-calculation | The DB2 timestamp discards the GMT offset and fakes microsecond precision |
| A-INT-22 | D8 | Low | interest-calculation | Dead store: `MOVE 8 TO APPL-RESULT` in every open and close paragraph |
| A-INT-23 | D8 | Low | interest-calculation | The disclosure-group open failure reports the wrong file |
| A-INT-24 | D8 | Low | interest-calculation | Duplicate and mistyped data-names, and an alphanumeric comparison of a numeric key |
| A-POST-13 | D4 | Low | transaction-posting | Hardcoded capacity and retention limits in the JCL |
| A-POST-18 | D7 | Low | transaction-posting | RC=4 on any reject, and nothing acts on it |
| A-POST-21 | D1 | Low | transaction-posting | Guards that cannot be false |
| A-POST-24 | D5 | Low | transaction-posting | Fabricated precision and no time zone in the posting timestamp |
| A-POST-27 | D8 | Low | transaction-posting | Diagnostics that name a different file than the one that failed |
| A-AUTH-16 | D8 | Low | authentication-and-session | Dead stores, dead declarations and one inconsistent error branch |
| A-AUTH-18 | D5 | Low | authentication-and-session | Two-digit year on the screen header |
| A-AUTH-19 | D1 | Low | authentication-and-session | `SEND-PLAIN-TEXT` exits the program from inside a `PERFORM` |
| A-AUTH-20 | S2 | Low | authentication-and-session | Region identity rendered on the unauthenticated sign-on screen |

---

## 2. Cross-unit findings

Six findings are **cross-unit**: neither per-unit judge could see both halves,
because one half is minted, written or assumed in one unit and the other half is
constrained, read or maintained in another. Each is presented **once** here,
with the ids it carries in both fragments and with the anchors from **both**
units. They are not repeated in the per-unit sections of §3-§5; a reader of
either unit must come here.

These are the findings a per-unit fan-out structurally cannot produce, and they
include the highest-value results of this phase.

### ⇄ X1 — A-INT-29 / A-POST-31 — The ids the interest run mints are byte-identical run to run and become the live transaction master's 16-byte primary key one job later
- Severity: **High** · Class: D2 · Units: `interest-calculation` ↔ `transaction-posting`
- Ids: **A-INT-29** (in `interest-calculation`) = **A-POST-31** (in `transaction-posting`) — one finding, two stable ids, both preserved.
- Confidence: `●` for every link of the chain (each is a read span) / `◐` for the
  IDCAMS duplicate-key outcome.
- Why it is cross-unit: the id is minted in `interest-calculation`; the
  uniqueness constraint it violates is declared and enforced in
  `transaction-posting`. A-INT-03 stopped at its unit boundary ("nothing *here*
  can reject a duplicate id") and the posting fragment did not know where the
  `SYSTRAN` records came from.
- What: the interest run's `TRAN-ID`s are a deterministic function of a date
  hardcoded *in the job member* and a counter that starts at 0 every run, so run
  N and run N+1 emit the same 16 bytes for different money — and those bytes are
  the primary key of `TRANSACT.VSAM.KSDS`.
- Evidence, `interest-calculation`: `PARM='2022071800'` is in the JCL, not
  supplied per run [app/jcl/INTCALC.jcl:22]; `05 WS-TRANID-SUFFIX PIC 9(06)
  VALUE 0` in WORKING-STORAGE, no persistence [app/cbl/CBACT04C.cbl:173];
  `STRING PARM-DATE, WS-TRANID-SUFFIX … INTO TRAN-ID`
  [app/cbl/CBACT04C.cbl:476-480]; the records are written to the `TRANSACT` DD
  [app/cbl/CBACT04C.cbl:500] allocated as `AWS.M2.CARDDEMO.SYSTRAN(+1)`
  [app/jcl/INTCALC.jcl:37-41].
- Evidence, `transaction-posting`: the live master is defined `KEYS(16 0)`,
  `RECORDSIZE(350 350)` [app/jcl/TRANFILE.jcl:53-54] over `TRAN-ID PIC X(16)`
  [app/cpy/CVTRA05Y.cpy:5]; `COMBTRAN`'s `SORTIN` concatenates
  `TRANSACT.BKUP(0)` and `SYSTRAN(0)` [app/jcl/COMBTRAN.jcl:23-26] — the same
  generation the interest job wrote as `(+1)`; `SORT FIELDS=(TRAN-ID,A)` with
  `SYMNAMES TRAN-ID,1,16,CH` and **no `SUM FIELDS`**, so equal keys are both
  carried through [app/jcl/COMBTRAN.jcl:27-30];
  `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` with no `REPLACE`
  [app/jcl/COMBTRAN.jcl:41-48], [app/jcl/COMBTRAN.jcl:48]; the receiving DD is
  the live master at `DISP=SHR` [app/jcl/COMBTRAN.jcl:45-46].
- Why `◐` on the outcome: that IDCAMS `REPRO` without `REPLACE` terminates on a
  duplicate key rather than skipping it is the IDCAMS contract, asserted nowhere
  in this repository — the same evidentiary standing A-POST-01 declares for
  `OPEN OUTPUT`. Under either reading the defect stands: terminate = truncated
  history; skip = the month's interest silently dropped.
- Consequence for a rewrite: from the **second** interest run onward, `BKUP(0)`
  already contains a record keyed `2022071800000001` and `SYSTRAN(0)` supplies
  another one for different money. The merge cannot distinguish them, and the
  reload into the live master either aborts part-way — leaving the master
  holding a truncated history with only a return code nobody reads (A-POST-15) —
  or, if a future edit adds `REPLACE`, silently overwrites last month's interest
  with this month's. The uniqueness A-INT-03 said "nothing can reject" *is*
  rejected, one job downstream, by the one store whose key it is. A rewrite must
  mint globally unique ids before it can merge anything, and the merge must be an
  explicit upsert with a stated conflict policy, not a bare `REPRO`.
- Also: this reinstates the excavation candidate at
  `retrospec/units/transaction-posting/analysis.md:772-775`, retired by A-POST-15
  on an "empty master" premise that A-POST-01 contradicts. See X6.

### ⇄ X2 — A-INT-28 — The monthly divisor is applied to a base nothing ever resets
- Severity: **High** · Class: D4 · Units: `interest-calculation` ↔ `transaction-posting`
- Id: **A-INT-28**. Twin references: **A-POST-12** and **A-POST-10**, which record
  the growth side in `transaction-posting`.
- Confidence: `●` (every writer and the open mode) / `◐` (that "never reset
  anywhere" is established by repo-wide grep, not by an anchorable span — stated
  as such, the same standing A-POST-25 declares for its own grep).
- Why it is cross-unit: the invariant is *assumed* by `interest-calculation` and
  would have to be *maintained* by `transaction-posting`, which does not maintain
  it. Neither packet could see both halves.
- What: A-INT-05 reads the `/ 1200` as "one twelfth of an annual rate", which is
  only a correct accrual if `TRAN-CAT-BAL` holds *one month* of activity. It does
  not: the category bucket is cumulative since the last wholesale reload, and the
  interest program cannot reset it because it opens the file read-only.
- Evidence, `interest-calculation`: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL *
  DIS-INT-RATE) / 1200` [app/cbl/CBACT04C.cbl:464-465]; `OPEN INPUT TCATBAL-FILE`
  [app/cbl/CBACT04C.cbl:236] with the only verb against the file being
  `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`
  [app/cbl/CBACT04C.cbl:325-326] — no `WRITE`, no `REWRITE`, no `DELETE`. The
  contrast is in the same paragraph as the accrual's own posting: the program
  *does* reset the account's cycle buckets, `MOVE 0 TO ACCT-CURR-CYC-CREDIT` /
  `MOVE 0 TO ACCT-CURR-CYC-DEBIT` [app/cbl/CBACT04C.cbl:353-354], and does
  nothing equivalent for the category bucket.
- Evidence, `transaction-posting`: the only statements in the repository that
  change `TRAN-CAT-BAL` are two `ADD`s in `CBTRN02C` —
  `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` on the create path
  [app/cbl/CBTRN02C.cbl:508] and on the update path
  [app/cbl/CBTRN02C.cbl:527] — both monotonic in the sign of the day's traffic,
  neither ever a reset. The only other writer of the dataset is the wholesale
  `REPRO INFILE(TCATBAL) OUTFILE(TCATBALV)` from a flat file
  [app/jcl/TCATBALF.jcl:54-61], which replaces the file rather than cycling it.
  `◐` "no other writer exists" is a repo-wide grep over `TRAN-CAT-BAL` across
  `app/cbl/`, not a single span; it is reported at inferred confidence for that
  reason.
- Consequence for a rewrite: month 2 charges a month's rate on two months of
  accumulated category activity, month 3 on three, and so on — the accrual grows
  with the age of the bucket, not with the period. Either the divisor is wrong or
  the bucket is a cycle-to-date figure that something is supposed to clear and
  nothing does; the code answers neither. A rewrite must name the accrual base
  explicitly (period activity vs outstanding balance), and whichever it picks,
  the reset must be owned by a stated job in a stated order — the same unenforced
  cross-job precondition A-POST-10 records for the account's cycle buckets, here
  without even a candidate resetter.

### ⇄ X3 — A-POST-29 — The credit-limit test never reads the balance it is named to bound
- Severity: **High** · Class: D8 · Units: `transaction-posting` ↔ `interest-calculation`
- Id: **A-POST-29**. Related twins: **A-POST-30** (X4, the reset direction) and
  **A-INT-18** (X4).
- Confidence: `●` for the operand set and every writer / `◐` for "the limit is
  *supposed to* bound the outstanding balance" (an intent question the code
  answers nowhere — the same standing A-POST-09 declares for its sign
  convention).
- Why it is cross-unit: the test lives in `transaction-posting`; the field it
  omits is grown there and zeroed in `interest-calculation`, and the only reason
  the omission is not immediately obvious is that the two writers sit in two
  different units.
- What: `1500-B-LOOKUP-ACCT` computes the figure it compares against
  `ACCT-CREDIT-LIMIT` from three operands — `ACCT-CURR-CYC-CREDIT`,
  `ACCT-CURR-CYC-DEBIT` and `DALYTRAN-AMT`. `ACCT-CURR-BAL`, the outstanding
  balance, is **not** an operand. It is declared in the same record, immediately
  above the limit itself, and it is incremented by this paragraph's own sibling
  on every posted transaction. So the test bounds *this cycle's net activity*,
  not the debt: an account carrying a large balance from prior cycles begins
  every cycle with its full credit limit available again.
- Evidence, `transaction-posting`: the whole test —
  `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT +
  DALYTRAN-AMT` then `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`
  [app/cbl/CBTRN02C.cbl:403-407]; the balance the test ignores is incremented two
  paragraphs later by `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`
  [app/cbl/CBTRN02C.cbl:547], in the same `2800-UPDATE-ACCOUNT-REC` that grows
  the two operands [app/cbl/CBTRN02C.cbl:548-552]; `ACCT-CURR-BAL
  PIC S9(10)V99` and `ACCT-CREDIT-LIMIT PIC S9(10)V99` are adjacent fields of the
  record the paragraph has already read [app/cpy/CVACT01Y.cpy:7-8],
  [app/cbl/CBTRN02C.cbl:393-399].
- Evidence, `interest-calculation`: `ACCT-CURR-BAL` is the field the interest run
  *also* grows, `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352] —
  so accrued interest raises the debt and never reaches the limit test — while
  the two operands that *do* reach it are zeroed in the same three statements
  [app/cbl/CBACT04C.cbl:352-354].
- Relation to the findings already filed: A-POST-11 examines this exact `COMPUTE`
  and reports only the receiving field's width; A-POST-10 examines these exact
  operands and reports only who resets them. **Neither states that the operand
  set is wrong**, which is the defect that survives fixing both of them.
- Consequence for a rewrite: the control named "credit limit" does not limit
  credit — it limits per-cycle churn. Two accounts with identical limits, one at
  zero balance and one at the limit, are authorised identically. A rewrite must
  state which quantity the limit bounds (outstanding balance, cycle activity,
  available credit) and compute it from that quantity; a literal port carries a
  limit check that reads everything except the debt.

### ⇄ X4 — A-POST-30 / A-INT-18 — The cycle buckets are an authorisation input that the interest run zeroes as a side effect (fail-open direction)
- Severity: **High** (as **A-POST-30**) · **Medium** (as **A-INT-18**, for the
  reset-placement defect it describes) · Class: D8 · Units: `interest-calculation`
  ↔ `transaction-posting`
- Ids: **A-POST-30** (the authorisation consequence, HIGH) and **A-INT-18** (the
  reset-placement defect, Medium). One construct, two stable ids, **both
  preserved at the severity their fragment set**: A-INT-18 keeps its Medium for
  the reset-placement defect it actually describes; the *authorisation*
  consequence is rated HIGH under A-POST-30.
- Confidence: `●` for the statements and the writer set / `◐` for "these are the
  only reducers" (established by repo-wide grep, not by an anchorable span).
- Why it is cross-unit: the write is in `interest-calculation`, the read is in
  `transaction-posting`, and the authorisation consequence exists only when the
  two are put together. A-INT-18 described the two `MOVE 0`s as "two fields with
  nothing to do with interest" — true only inside its own unit.
- What: the credit-limit decision has exactly one consumer, two growers and two
  reducers, and the reducers are in the other unit. `1050-UPDATE-ACCOUNT` in
  `CBACT04C` adds the month's interest to the debt and zeroes both limit-test
  operands in three consecutive statements. The net effect of a successful
  interest run is therefore: debt up, measured exposure to zero, **full credit
  limit available again** — with no reference to `ACCT-CURR-BAL` anywhere in the
  decision (X3 / A-POST-29). Inside `interest-calculation` the same statements
  are also mis-placed: they sit in the interest posting paragraph, making the
  billing-cycle reset a side effect conditional on unrelated data.
- Evidence, `interest-calculation`: the three statements —
  `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`, `MOVE 0 TO ACCT-CURR-CYC-CREDIT`,
  `MOVE 0 TO ACCT-CURR-CYC-DEBIT` [app/cbl/CBACT04C.cbl:352-354] — followed by
  `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` [app/cbl/CBACT04C.cbl:356]; the
  two zeroed fields are declared at [app/cpy/CVACT01Y.cpy:13-14]; the paragraph
  is `1050-UPDATE-ACCOUNT` [app/cbl/CBACT04C.cbl:350-370], which runs only at an
  account control break [app/cbl/CBACT04C.cbl:194-206].
- Evidence, `transaction-posting`: the only consumer of the two fields is
  `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT +
  DALYTRAN-AMT` / `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`
  [app/cbl/CBTRN02C.cbl:403-407], [app/cbl/CBTRN02C.cbl:403-404]; the only
  growers are [app/cbl/CBTRN02C.cbl:549] and [app/cbl/CBTRN02C.cbl:551].
- `◐` Writer sweep: a repo-wide grep for assignments into either field
  (`TO ACCT-CURR-CYC-CREDIT` / `TO ACCT-CURR-CYC-DEBIT` over `app/`) returns
  exactly four statements in the two batch programs —
  [app/cbl/CBACT04C.cbl:353-354], [app/cbl/CBTRN02C.cbl:549],
  [app/cbl/CBTRN02C.cbl:551] — plus the wholesale restore in the import utility
  [app/cbl/CBIMPORT.cbl:336-337], which copies whatever an export file holds and
  is not part of either unit's money path (**outside the analysed scope — see
  §7**). A grep is not an anchorable span, so "the only reducers" is reported at
  inferred confidence.
- Consequence for a rewrite: this is the **fail-open** direction of X5 /
  A-POST-10, which records only the fail-closed one. It is the same
  "authorisation decision fails open" shape as A-POST-11 and is rated HIGH for
  the same reason: an account may be arbitrarily deep in debt and, the instant the
  monthly interest job succeeds, be authorised for its full limit again. The
  rating is deliberately not MEDIUM like A-POST-10 — A-POST-10's consequence is a
  wrongly *declined* transaction, this one's is a wrongly *approved* one. On the
  `interest-calculation` side (A-INT-18): an account with **no** `TCATBAL` rows
  never has its cycle totals reset; an account with rows but a zero rate
  everywhere has them wiped anyway; and the last account of the run never has them
  reset at all (A-INT-12). A rewrite must recompute available credit from the
  balance (X3 / A-POST-29) rather than from a bucket another job clears as a side
  effect of accruing interest, and the cycle reset must be lifted out as a
  separate, explicit responsibility.

### ⇄ X5 — A-POST-10 — The credit-limit rule depends on an unenforced cross-job precondition (fail-closed direction)
- Severity: **Medium** · Class: D8 · Confidence: `◐` · Units: `transaction-posting`
  ↔ `interest-calculation`
- Id: **A-POST-10**. Twins: **A-POST-30** / **A-INT-18** (X4, the fail-open
  direction), **A-POST-29** (X3, the operand set).
- Why it is cross-unit: both operands of the limit test are only ever *grown* by
  `transaction-posting`; the reset lives in `interest-calculation`, and no
  scheduling constraint pairs the two jobs.
- What: no `MOVE 0`, no `SUBTRACT`, no `INITIALIZE` against either
  `ACCT-CURR-CYC-CREDIT` or `ACCT-CURR-CYC-DEBIT` exists in `CBTRN02C` or
  `CBTRN01C`. `CBACT04C`'s `1050-UPDATE-ACCOUNT` zeroes both immediately before
  its `REWRITE`.
- Evidence, `transaction-posting`: [app/cbl/CBTRN02C.cbl:403-405],
  [app/cbl/CBTRN02C.cbl:548-552], [app/cbl/CBTRN02C.cbl:193-727],
  [app/cbl/CBTRN01C.cbl:154-489], [app/jcl/POSTTRAN.jcl:1-42].
- Evidence, `interest-calculation` (read directly for the cross-unit pass):
  **[app/cbl/CBACT04C.cbl:353-354]**.
- Consequence for a rewrite: if the interest run is skipped, fails, or runs
  against a different account population, the buckets grow monotonically until
  `WS-TEMP-BAL` exceeds `ACCT-CREDIT-LIMIT` permanently and every subsequent
  transaction on the account is declined as `102` — a hard decline with no expiry
  and no diagnostic distinguishing it from a genuine over-limit. "Current cycle"
  means *since the last successful interest run*, not a calendar period. Q-22.
  The MEDIUM rating is the correct one for the fail-closed half taken alone; the
  fail-open half is X4 / A-POST-30 at HIGH.

### ⇄ X6 — A-POST-15 — `COMBTRAN` reloads the live master from the output of a step nobody checked, and the job ordering it depends on is asserted nowhere
- Severity: **High** · Class: D7 (ignored return code) · Units:
  `transaction-posting` ↔ `interest-calculation`
- Id: **A-POST-15**. Confidence: `●` for the absence of `COND=` / `◐` for the
  runtime consequence / `○` for the `POSTTRAN`-vs-`COMBTRAN` ordering itself.
- Why it is cross-unit: `COMBTRAN`'s `SORTIN` is where the two batch units join —
  its second DD is the generation the *other* unit's job writes — and the
  contradiction about job ordering can only be stated with both units in view.
- What: `STEP10 EXEC PGM=IDCAMS` REPROs `TRANSACT.COMBINED(+1)` into
  `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` with **no `COND=`** on the `EXEC` and none
  anywhere in the job; a failing SORT signals with a high return code rather than
  an abend, so `SORTOUT`'s *normal* disposition applies and a partial or empty
  generation is catalogued and then loaded. More broadly, **not one `COND=` and
  not one `RESTART=` exists in any of the unit's five jobs**; the only conditional
  logic is the IDCAMS `IF MAXCC LE 08 THEN SET MAXCC = 0` inside a `SYSIN`
  stream.
- Evidence, `transaction-posting`: [app/jcl/COMBTRAN.jcl:22],
  [app/jcl/COMBTRAN.jcl:33-37], [app/jcl/COMBTRAN.jcl:41-48],
  [app/jcl/COMBTRAN.jcl:1-52], [app/jcl/POSTTRAN.jcl:1-42],
  [app/jcl/DALYREJS.jcl:1-32], [app/jcl/TRANFILE.jcl:1-125],
  [app/jcl/TRANIDX.jcl:1-58], [app/jcl/TRANFILE.jcl:37], [app/jcl/TRANFILE.jcl:40].
- Evidence, the join between the units: `COMBTRAN`'s `SORTIN` is a concatenation
  whose second DD is `AWS.M2.CARDDEMO.SYSTRAN(0)` [app/jcl/COMBTRAN.jcl:25-26] —
  the generation the *other* unit's job writes as `(+1)`:
  `//TRANSACT DD DISP=(NEW,CATLG,DELETE) … DSN=AWS.M2.CARDDEMO.SYSTRAN(+1)` on
  `//STEP15 EXEC PGM=CBACT04C` [app/jcl/INTCALC.jcl:22],
  [app/jcl/INTCALC.jcl:37-41], written by [app/cbl/CBACT04C.cbl:500]. `●` This is
  the **only** dataset shared between `transaction-posting` and
  `interest-calculation`. Because `COMBTRAN` carries **no `COND=` anywhere**
  [app/jcl/COMBTRAN.jcl:1-52], it merges whatever `SYSTRAN` generation the catalog
  happens to hold — last month's if the interest run did not happen this cycle,
  and the *same ids twice* if it did (X1 / A-POST-31 / A-INT-29).
- **Ordering contradiction — the "empty master" premise is withdrawn.** This
  finding previously asserted that "the master is empty when `COMBTRAN` runs,
  which is also the only reason `REPRO` without `REPLACE` does not fail on the
  first duplicate key". That cannot stand beside A-POST-01, which establishes
  that `POSTTRAN` does not merely wipe the master but wipes it **and then writes
  the day's postings into it** — `OPEN OUTPUT TRANSACT-FILE`
  [app/cbl/CBTRN02C.cbl:256] on the DD pointing at the live master
  [app/jcl/POSTTRAN.jcl:28-29], followed by `WRITE FD-TRANFILE-REC`
  [app/cbl/CBTRN02C.cbl:564]. The master is empty only *before* those writes.
  - `●` **Determinable from the datasets.** A third job supplies `BKUP(0)`:
    `TRANBKP` REPROs the live master out to `TRANSACT.BKUP(+1)`
    [app/jcl/TRANBKP.jcl:23-33] and then `DELETE`s and re-`DEFINE`s the master
    cluster [app/jcl/TRANBKP.jcl:37-45], [app/jcl/TRANBKP.jcl:51-67]. Since
    `COMBTRAN` reads `BKUP(0)` [app/jcl/COMBTRAN.jcl:23-24] and nothing else in
    the repository writes that GDG base [app/jcl/DEFGDGB.jcl:25], `TRANBKP`
    **must** precede `COMBTRAN`. Likewise `INTCALC` must precede `COMBTRAN`,
    since it is the only writer of `SYSTRAN` [app/jcl/INTCALC.jcl:37-41].
    (`app/jcl/TRANBKP.jcl` belongs to an **unexcavated** unit — see §7.)
  - `○` **Not determinable from the packet.** Where `POSTTRAN` sits relative to
    `COMBTRAN` is stated in no artefact: there is no scheduler definition, no
    `COND=`/`RESTART=` in any of the unit's jobs [app/jcl/POSTTRAN.jcl:1-42],
    [app/jcl/COMBTRAN.jcl:1-52], and the two internal-reader members chain only
    each other and an unrelated IMS dataset [app/jcl/INTRDRJ1.JCL:15-18],
    [app/jcl/INTRDRJ2.JCL:7-13]. Q-02 remains open — but the consequence is
    marked for **both** orderings, because under neither of them is the old
    premise true:
  - **If `COMBTRAN` runs before `POSTTRAN`:** the merged history is loaded into
    the master and `POSTTRAN`'s `OPEN OUTPUT` then destroys it
    [app/cbl/CBTRN02C.cbl:256], leaving the master holding one day of postings
    and nothing else. The merge is pointless and the history survives only in
    `BKUP`.
  - **If `COMBTRAN` runs after `POSTTRAN`:** the master is **not** empty — it
    holds the day's postings — so `REPRO` without `REPLACE`
    [app/jcl/COMBTRAN.jcl:48] runs against a populated KSDS and the duplicate-key
    exposure the excavation flagged
    (`retrospec/units/transaction-posting/analysis.md:772-775`) is live. It is
    reinstated as X1 / A-POST-31, whose trigger — repeated interest ids across
    runs — does not even require a `DALYTRAN`/`SYSTRAN` id collision.
- **This also closes an open `○` carried by `interest-calculation`**: "does a
  downstream posting job also apply the `SYSTRAN` amounts to `ACCT-CURR-BAL`?" is
  determinable across units and the answer is **no**. `CBTRN02C` reads its input
  from `AWS.M2.CARDDEMO.DALYTRAN.PS` only [app/jcl/POSTTRAN.jcl:30-31] and
  `SYSTRAN` appears in no DD of `POSTTRAN` [app/jcl/POSTTRAN.jcl:23-42]; the only
  consumer of `SYSTRAN(0)` in the repository is this job's `SORTIN`
  [app/jcl/COMBTRAN.jcl:23-26], which passes it to `PGM=SORT`
  [app/jcl/COMBTRAN.jcl:22] and then to an IDCAMS `REPRO`
  [app/jcl/COMBTRAN.jcl:41-48] — a file copy, no program. **No double-count**;
  the accrual reaches `ACCT-CURR-BAL` exactly once [app/cbl/CBACT04C.cbl:352].
- Consequence for a rewrite: a failed sort leaves the live master holding a
  truncated history with no non-zero return code to signal it, and the job
  ordering on which the whole merge depends is load-bearing and asserted nowhere.
  A rewrite must make the ordering explicit and gate every step on its
  predecessor.

---

## 3. Findings — unit `interest-calculation`

30 findings (2 Critical, 11 High, 12 Medium, 5 Low). Three of them —
**A-INT-29**, **A-INT-28** and **A-INT-18** — are cross-unit and are presented in
§2 (X1, X2, X4); the 27 below are the unit-local ones. Stack profile
`["cobol", "jcl", "sql"]`; there is no `EXEC SQL` and no `EXEC CICS` anywhere in
this unit's sources [app/cbl/CBACT04C.cbl:1-652], so the COBOL/JCL instantiation
of each class is the one applied.

### D1 — Unreachable / dead paths

#### A-INT-01 — The `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch can never execute
- Severity: **High** · Class: D1 · Confidence: `●`
- Summary: the driver loop's `ELSE` arm is guarded by a condition the loop header
  has already excluded, so the only EOF-time account flush in the program is dead
  code.
- Evidence: [app/cbl/CBACT04C.cbl:188-221]. `PERFORM UNTIL END-OF-FILE = 'Y'`
  [app/cbl/CBACT04C.cbl:188] evaluates the condition *before* each iteration, so
  on entry to the body `END-OF-FILE` is necessarily `'N'` and the guard
  `IF END-OF-FILE = 'N'` [app/cbl/CBACT04C.cbl:189] is always true; the `ELSE` at
  [app/cbl/CBACT04C.cbl:219-220] is therefore unreachable. The only writer of
  `'Y'` is [app/cbl/CBACT04C.cbl:340] inside `1000-TCATBALF-GET-NEXT`, reached
  after the guard has already been taken, and the inner
  `IF END-OF-FILE = 'N'` [app/cbl/CBACT04C.cbl:191] then short-circuits the rest
  of the body and the loop exits.
- Consequence for a rewrite: the intent of the author is visible and must be
  preserved — the rewritten loop needs an explicit post-loop flush of the pending
  account. Do **not** transliterate the `IF/ELSE` shape; it encodes a flush that
  never happens. Same code site as A-INT-12 (the damage) and A-INT-24 (the
  redundant guard).

### D2 — Non-atomic counters & IDs

#### A-INT-02 — `ACCT-CURR-BAL` is read-modified-rewritten on a `DISP=SHR` KSDS with no serialization
- Severity: **High** · Class: D2 · Confidence: `●` (mechanism) / `◐` (loss window)
- Summary: the account balance is read, incremented in working storage and
  written back, on a file the JCL shares with any concurrent reader or updater.
- Evidence: `READ ACCOUNT-FILE INTO ACCOUNT-RECORD`
  [app/cbl/CBACT04C.cbl:373], then `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`
  [app/cbl/CBACT04C.cbl:352], then `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`
  [app/cbl/CBACT04C.cbl:356]; the file is opened `OPEN I-O ACCOUNT-FILE`
  [app/cbl/CBACT04C.cbl:291] against a DD allocated `DISP=SHR`
  [app/jcl/INTCALC.jcl:33-34]. No `LOCK MODE`, no `START`/`READ … WITH LOCK`, no
  enqueue anywhere in the program [app/cbl/CBACT04C.cbl:28-56].
  `◐` The read happens at the control break [app/cbl/CBACT04C.cbl:203] and the
  rewrite at the *next* break [app/cbl/CBACT04C.cbl:196], so the record is held
  unlocked in memory across the whole of one account's category rows — a window
  of arbitrary length, not a single statement.
- Consequence for a rewrite: this is a lost-update pattern. The target needs an
  explicit transaction/optimistic-version check around the balance update; a
  literal port keeps the race.

#### A-INT-03 — Transaction ids are minted from an operator-supplied date plus a volatile 6-digit counter
- Severity: **High** · Class: D2 · Confidence: `●`
- Summary: `TRAN-ID` uniqueness rests on the operator never repeating the JCL
  PARM and on a `PIC 9(06)` in-memory counter that silently wraps; there is no
  durable sequence and no uniqueness check on write.
- Evidence: `05 WS-TRANID-SUFFIX PIC 9(06) VALUE 0` [app/cbl/CBACT04C.cbl:173];
  `ADD 1 TO WS-TRANID-SUFFIX` with no `ON SIZE ERROR`
  [app/cbl/CBACT04C.cbl:474]; `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY
  SIZE INTO TRAN-ID` [app/cbl/CBACT04C.cbl:476-480] filling `TRAN-ID PIC X(16)`
  exactly (10 + 6). The counter restarts at 0 on every run (`VALUE 0`,
  WORKING-STORAGE, no persistence [app/cbl/CBACT04C.cbl:171-173]), and the output
  file is `ORGANIZATION IS SEQUENTIAL` [app/cbl/CBACT04C.cbl:53-56] written with a
  plain `WRITE` [app/cbl/CBACT04C.cbl:500], so nothing *here* can reject a
  duplicate id.
- Consequence for a rewrite: two runs with the same PARM (a re-run after the
  abend of A-INT-26, or two parallel runs) produce **identical transaction ids
  for different money**; past 999 999 interest rows a single run does so on its
  own. The rewrite must take ids from a durable, collision-proof generator and
  enforce uniqueness at the store.
- **Scope correction:** the "nothing *here* can reject a duplicate id" boundary
  is true of `SYSTRAN` and false of where those records end up — see the
  cross-unit finding **X1 (A-INT-29 / A-POST-31)** in §2.

### D3 — Stub bodies

#### A-INT-04 — `1400-COMPUTE-FEES` is an empty stub the JCL advertises as implemented
- Severity: **Medium** · Class: D3 · Confidence: `●`
- Summary: the paragraph whose name promises fee computation contains only a
  comment and `EXIT.`, while the job header claims the step computes fees.
- Evidence: `1400-COMPUTE-FEES.` / `* To be implemented` / `EXIT.`
  [app/cbl/CBACT04C.cbl:518-520]; the job comment
  `//* Process transaction balance file and compute interest and fees.`
  [app/jcl/INTCALC.jcl:20]. Its single call site sits **inside**
  `IF DIS-INT-RATE NOT = 0` [app/cbl/CBACT04C.cbl:214-217].
- Consequence for a rewrite: fees are not a behaviour to reproduce — they are a
  documented hole. Note the call site: implementing the stub where it stands
  would make fees structurally impossible for the whole `ZEROAPR` group
  [app/data/ASCII/discgrp.txt:35-51] and for every zero-rate (type, category)
  pair [app/data/ASCII/discgrp.txt:5-10] — exactly the cases a fee normally
  covers. The rewrite must decide fee placement deliberately, not inherit it.

### D4 — Hardcoded limits

#### A-INT-05 — The magic divisor `1200` is the entire accrual period model
- Severity: **High** · Class: D4 · Confidence: `●` (literal) / `◐` (meaning)
- Summary: the only statement that computes money divides by a bare `1200`, which
  silently encodes "rate is an annual percentage" **and** "the period is exactly
  one twelfth of a year".
- Evidence: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200`
  [app/cbl/CBACT04C.cbl:464-465]. The literal appears nowhere else and is never
  decomposed. `◐` Read as 100 × 12 purely from the receiving field name
  `WS-MONTHLY-INT` [app/cbl/CBACT04C.cbl:168]; the declaration
  `05 DIS-INT-RATE PIC S9(04)V99.` [app/cpy/CVTRA02Y.cpy:9] carries no unit, no
  comment and no "annual"/"percent" name component, so the semantics of the most
  load-bearing number in the unit are inferred, not proven.
- Consequence for a rewrite: `1200` must become two named, testable constants
  (percent scaling, periods per year) and the period must become data, not a
  literal. Until a human confirms the rate's unit, any reimplementation is
  guessing at the money formula — see `questions.md`. The other half of the
  `1200` assumption — that `TRAN-CAT-BAL` is a one-month figure — is the
  cross-unit finding **X2 (A-INT-28)** in §2.

#### A-INT-06 — No `ON SIZE ERROR`, no `ROUNDED`, and an accumulator narrower than its target
- Severity: **High** · Class: D4 · Confidence: `●` (absences) / `◐` (overflow behaviour)
- Summary: three arithmetic statements on the money path carry neither overflow
  nor rounding control, and the interest accumulator is one digit narrower than
  the balance it feeds.
- Evidence: the `COMPUTE` [app/cbl/CBACT04C.cbl:464-465], the
  `ADD WS-MONTHLY-INT TO WS-TOTAL-INT` [app/cbl/CBACT04C.cbl:467] and the
  `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352] all lack
  `ON SIZE ERROR` and `ROUNDED`. `WS-TOTAL-INT` and `WS-MONTHLY-INT` are
  `PIC S9(09)V99` [app/cbl/CBACT04C.cbl:168-169] while `ACCT-CURR-BAL` is
  `PIC S9(10)V99` [app/cpy/CVACT01Y.cpy:7] and `TRAN-CAT-BAL` is
  `PIC S9(09)V99` [app/cpy/CVTRA01Y.cpy:9]. `◐` The consequence of an unhandled
  size error is compiler-determined, so "silent high-order truncation with no
  diagnostic" is the customary behaviour, not a source fact.
- Consequence for a rewrite: two distinct money defects. (a) the quotient is
  truncated toward zero at two decimals on **every** (account, category, month) —
  always in the customer's favour on a positive accrual, e.g.
  `(100.00 * 25.00) / 1200 = 2.08333…` becomes `2.08`
  [app/data/ASCII/discgrp.txt:2]; (b) an accrual above 999 999 999.99 overflows
  with no diagnostic. The target must state a rounding rule explicitly and fail
  loudly on overflow.

#### A-INT-07 — Interest transactions are stamped with literals that no rate row matches
- Severity: **Medium** · Class: D4 · Confidence: `●` (literals + data) / `◐` (feedback loop)
- Summary: every interest record is written with hardcoded `TRAN-TYPE-CD '01'` /
  `TRAN-CAT-CD '05'`, a pair absent from the rate table under every group
  including `DEFAULT`.
- Evidence: `MOVE '01' TO TRAN-TYPE-CD` / `MOVE '05' TO TRAN-CAT-CD`
  [app/cbl/CBACT04C.cbl:482-483]; the seeded table defines the same 17
  (type, category) pairs per group and none is `01`/`0005`
  [app/data/ASCII/discgrp.txt:1-17], [app/data/ASCII/discgrp.txt:18-34].
- Consequence for a rewrite: `◐` if these system transactions are ever aggregated
  back into `TCATBAL`, the next run's lookup misses, falls back to `DEFAULT`
  [app/cbl/CBACT04C.cbl:436-439], misses again and abends
  [app/cbl/CBACT04C.cbl:443-459]. The type/category of a generated transaction
  must be configuration, and the rate table must cover whatever it emits.

#### A-INT-08 — Control-position literals: `'DEFAULT'`, abend code `999`, the 6-digit id ceiling
- Severity: **Low** · Class: D4 · Confidence: `●`
- Summary: three literals that decide behaviour are inlined with no named
  constant.
- Evidence: `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` — 7 characters into a
  `PIC X(10)`, so the effective key prefix is `'DEFAULT   '`
  [app/cbl/CBACT04C.cbl:437], [app/cbl/CBACT04C.cbl:79], which matches the seeded
  data only by luck of the space padding [app/data/ASCII/discgrp.txt:18];
  `MOVE 999 TO ABCODE` as the single abend code for ten distinct failure paths
  [app/cbl/CBACT04C.cbl:631]; the `PIC 9(06)` suffix ceiling
  [app/cbl/CBACT04C.cbl:173] (damage in A-INT-03).
- Consequence for a rewrite: the fallback group key and the failure codes belong
  in configuration; one undifferentiated abend code makes every operational
  failure look identical in the console log.

### D5 — Date & century handling

#### A-INT-09 — The run date is an unvalidated string that never reaches the computation
- Severity: **High** · Class: D5 · Confidence: `●`
- Summary: the job's "as of" date is a `PIC X(10)` JCL PARM that is never parsed,
  never validated and never used in the accrual — it only prefixes the
  transaction id — so nothing ties an accrual to a period or prevents a second
  full accrual in the same month.
- Evidence: `01 EXTERNAL-PARMS` / `05 PARM-LENGTH PIC S9(04) COMP` /
  `05 PARM-DATE PIC X(10)` [app/cbl/CBACT04C.cbl:176-178]; `PARM-DATE` appears
  exactly once in the PROCEDURE DIVISION, in the `STRING` that builds `TRAN-ID`
  [app/cbl/CBACT04C.cbl:476-479]; `PARM-LENGTH` is never examined
  [app/cbl/CBACT04C.cbl:180-648]. The `COMPUTE` reads no date at all
  [app/cbl/CBACT04C.cbl:464-465]; `ACCT-OPEN-DATE` is never referenced
  [app/cpy/CVACT01Y.cpy:10]; no prior-accrual marker is read or written anywhere
  [app/cbl/CBACT04C.cbl:350-370]. The JCL hardcodes `PARM='2022071800'`
  [app/jcl/INTCALC.jcl:22] — a date in the job member itself, so a re-run re-uses
  it verbatim.
- Consequence for a rewrite: the job is **not idempotent and not period-aware**.
  Running it twice in a month accrues twice; re-running after the abend of
  A-INT-26 re-accrues for every account already posted. The target needs an
  explicit accrual period, an idempotency key, and validation of the run date.
  See also A-INT-27 (the same PARM as unvalidated input).

#### A-INT-10 — The rate table cannot express a rate change over time
- Severity: **Medium** · Class: D5 · Confidence: `●`
- Summary: the disclosure-group record has no effective-date and no expiry field,
  so there is no rate history and no way to recompute a past period.
- Evidence: `01 DIS-GROUP-RECORD` is key (`X(10)` + `X(02)` + `9(04)`) +
  `DIS-INT-RATE PIC S9(04)V99` + `FILLER PIC X(28)` [app/cpy/CVTRA02Y.cpy:4-10];
  the VSAM cluster is defined `KEYS(16 0) RECORDSIZE(50 50)` to match
  [app/jcl/DISCGRP.jcl:40-41]. The reload job replaces the whole cluster
  [app/jcl/DISCGRP.jcl:22-28], [app/jcl/DISCGRP.jcl:54-61] (see A-INT-16).
- Consequence for a rewrite: rate effective-dating is a **new** data-model
  requirement, not a port. A restatement or a back-dated recomputation is
  impossible against this schema.

#### A-INT-11 — The DB2 timestamp discards the GMT offset and fakes microsecond precision
- Severity: **Low** · Class: D5 · Confidence: `●`
- Summary: `FUNCTION CURRENT-DATE` is reassembled by hand; its trailing
  GMT-differential bytes land in a field that is never copied out, and hundredths
  of a second are padded with a literal `'0000'` to look like microseconds.
- Evidence: `MOVE FUNCTION CURRENT-DATE TO COBOL-TS`
  [app/cbl/CBACT04C.cbl:614] into the 21-byte layout ending
  `05 COB-MIL PIC X(02)` / `05 COB-REST PIC X(05)`
  [app/cbl/CBACT04C.cbl:141-149]; `COB-REST` is never moved anywhere
  [app/cbl/CBACT04C.cbl:613-626]. `MOVE COB-MIL TO DB2-MIL` then
  `MOVE '0000' TO DB2-REST` [app/cbl/CBACT04C.cbl:621-622]. Both `TRAN-ORIG-TS`
  and `TRAN-PROC-TS` receive the identical value [app/cbl/CBACT04C.cbl:497-498].
- Consequence for a rewrite: stored timestamps are local-time with no zone,
  resolve to 10 ms, and collapse the origination/processing distinction — so they
  cannot order two transactions written in the same hundredth of a second, and
  cannot be compared across a DST boundary.

### D6 — Loop-tail / last-record loss

#### A-INT-12 — The last account of every run has its interest written but never posted
- Severity: **Critical** · Class: D6 · Confidence: `●`
- **Severity calibration (correction pass), raised from High and kept there.**
  A-POST-06 is CRITICAL for the identical failure shape — a transaction record
  exists and the matching balance update does not — and is *conditional* on a
  `REWRITE` failing [app/cbl/CBTRN02C.cbl:554-559]. This one is *deterministic*:
  the flush fires only on a control break [app/cbl/CBACT04C.cbl:194-196] and the
  EOF branch is dead [app/cbl/CBACT04C.cbl:219-222], so exactly one account per
  run always ends the month diverged. **One line of justification: a failure shape
  that occurs on every run cannot rank below the same shape occurring only when an
  I/O error happens, so both are CRITICAL.**
- Summary: the control break flushes the *previous* account, and the only
  EOF-time flush is the dead branch of A-INT-01 — so for the final account in the
  file the transaction records exist and the balance update does not.
- Evidence: the flush `PERFORM 1050-UPDATE-ACCOUNT` fires only on
  `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM` [app/cbl/CBACT04C.cbl:194-196]; EOF
  exits the loop through [app/cbl/CBACT04C.cbl:191] and
  [app/cbl/CBACT04C.cbl:340] without reaching [app/cbl/CBACT04C.cbl:219-220];
  after the loop the program performs only the five CLOSE paragraphs and `GOBACK`
  [app/cbl/CBACT04C.cbl:224-232] — no flush. Meanwhile the final account's
  interest has been accumulated [app/cbl/CBACT04C.cbl:467] and one
  `WRITE FD-TRANFILE-REC` per non-zero-rate category has already happened
  [app/cbl/CBACT04C.cbl:500]. `1050-UPDATE-ACCOUNT` — and with it
  `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` and the two cycle resets — never runs for
  that account [app/cbl/CBACT04C.cbl:350-356].
- Consequence for a rewrite: **exactly one account per run** ends with a
  transaction file that says interest was charged and a master that says it was
  not — a permanent, silent reconciliation break that recurs every month and
  always on the highest account id present. This is the defect that matters in
  this unit: the rewrite must flush the pending group after EOF and must be
  tested on the last record specifically.

### D7 — Silent fallbacks

#### A-INT-13 — A missing rate row silently substitutes the `DEFAULT` group, which is not a copy of the standard rates — and when that misses too, the job abends mid-run
- Severity: **High** · Class: D7 · Confidence: `●` (control flow + data) / `◐` (unhandled-invalid-key outcome)
- Summary: file status `'23'` (record not found) is an explicitly tolerated
  status; the program retries under group `'DEFAULT'`, whose seeded rates differ
  from the named group on one row, and the retry has no fallback of its own.
- Evidence: the primary `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` handles
  `INVALID KEY` with two `DISPLAY`s and nothing else
  [app/cbl/CBACT04C.cbl:416-420]; `IF DISCGRP-STATUS = '00' OR '23'` treats
  not-found as acceptable [app/cbl/CBACT04C.cbl:422]; the fallback replaces
  **only** the group id, keeping type and category
  [app/cbl/CBACT04C.cbl:436-439]. The seeded data: `A000000000` type `07`
  category `0001` holds `00150{` = 15.00 [app/data/ASCII/discgrp.txt:17] while
  `DEFAULT` holds `00000{` = 0.00 [app/data/ASCII/discgrp.txt:34] — identical on
  the other 16 pairs. Because `IF DIS-INT-RATE NOT = 0`
  [app/cbl/CBACT04C.cbl:214] then suppresses both the accrual and the transaction
  record, the under-charge leaves **no trace at all** beyond two SYSOUT lines.
  `1200-A-GET-DEFAULT-INT-RATE` treats anything but `'00'` — including a second
  `'23'` — as fatal [app/cbl/CBACT04C.cbl:443-459], and its `READ` carries
  **no `INVALID KEY` phrase and no `END-READ`** [app/cbl/CBACT04C.cbl:444] with no
  `USE` declarative in the program [app/cbl/CBACT04C.cbl:1-652]; `◐` the abend is
  therefore the likely outcome, not a proven one (unhandled invalid-key is
  implementation-defined).
- Consequence for a rewrite: two behaviours to decide explicitly. An account whose
  `ACCT-GROUP-ID` is not in the table is silently repriced to a *different* rate
  card; and an account already in group `DEFAULT`, or any (type, category) absent
  from `DEFAULT`, kills the job **after** earlier accounts have been permanently
  `REWRITE`n [app/cbl/CBACT04C.cbl:356]. The fallback has no fallback.

#### A-INT-14 — A credit balance silently produces negative interest and a negative transaction
- Severity: **High** · Class: D7 · Confidence: `●`
- Summary: nothing tests the sign of the category balance; a negative balance
  flows through the same formula and posts a negative amount.
- Evidence: `TRAN-CAT-BAL PIC S9(09)V99` is signed [app/cpy/CVTRA01Y.cpy:9]; the
  `COMPUTE` has no sign guard and no conditional [app/cbl/CBACT04C.cbl:464-465];
  the result feeds `ADD WS-MONTHLY-INT TO WS-TOTAL-INT`
  [app/cbl/CBACT04C.cbl:467], then `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`
  [app/cbl/CBACT04C.cbl:352], and is written as `MOVE WS-MONTHLY-INT TO TRAN-AMT`
  [app/cbl/CBACT04C.cbl:490] under the hardcoded type `'01'` / category `'05'`
  [app/cbl/CBACT04C.cbl:482-483]. Worked case: `-500.00 * 15.00 / 1200 = -6.25`.
- Consequence for a rewrite: the system pays interest on credit balances, or does
  not, by accident of arithmetic — the intent is expressed nowhere. A rewrite must
  state the rule; a literal port silently keeps paying customers interest on
  overpayments.

#### A-INT-15 — On `INVALID KEY` the rate record is left holding the previous account's rate
- Severity: **Medium** · Class: D7 · Confidence: `●`
- Summary: `READ … INTO` does not refresh the receiving record when the key is
  invalid, and nothing resets `DIS-INT-RATE`; correctness depends entirely on the
  `'23'` path always overwriting or abending.
- Evidence: [app/cbl/CBACT04C.cbl:416-420] (no `MOVE 0`/`INITIALIZE` in the
  `INVALID KEY` branch), [app/cbl/CBACT04C.cbl:436-439] (the only thing that saves
  it), `DIS-GROUP-RECORD` declared with no `VALUE` clauses
  [app/cpy/CVTRA02Y.cpy:4-10].
- Consequence for a rewrite: an invariant held by coincidence of control flow, not
  by construction. Any future edit that makes `'23'` tolerable without a retry —
  e.g. "just skip the category" — instantly starts charging the previous account's
  rate. Reset the rate explicitly.

#### A-INT-16 — The rate table is replaced wholesale with the delete's return code swallowed
- Severity: **Medium** · Class: D7 (JCL instantiation: ignored return code) · Confidence: `●`
- Summary: the most audit-sensitive reference data in the unit is rebuilt by
  DELETE + DEFINE + REPRO from a flat file, with `SET MAXCC = 0` discarding the
  delete's outcome, and no versioning or audit trail.
- Evidence: `DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS CLUSTER` followed by
  `SET MAXCC = 0` [app/jcl/DISCGRP.jcl:22-28]; `DEFINE CLUSTER … ERASE …`
  [app/jcl/DISCGRP.jcl:33-49]; `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` from
  `AWS.M2.CARDDEMO.DISCGRP.PS` [app/jcl/DISCGRP.jcl:54-61]. There is no
  conditional step execution (`COND`/`IF`) anywhere in the job
  [app/jcl/DISCGRP.jcl:1-65], so STEP10 and STEP15 run regardless.
- Consequence for a rewrite: rates can be changed by replacing a flat file, with
  no record of who, when, or what the previous values were (compounded by
  A-INT-10's lack of effective dating). Rate changes need to be versioned,
  auditable and reversible in the target.

#### A-INT-17 — The card carried on the interest transaction is whichever one the alternate index returns
- Severity: **Medium** · Class: D7 · Confidence: `●` (declaration) / `◐` (multi-card impact)
- Summary: the cross-reference is read by an alternate key declared without
  `WITH DUPLICATES`, so a multi-card account silently attributes all of its
  interest to a single arbitrary card.
- Evidence: `ALTERNATE RECORD KEY IS FD-XREF-ACCT-ID` with no `WITH DUPLICATES`
  [app/cbl/CBACT04C.cbl:37-38]; `READ XREF-FILE INTO CARD-XREF-RECORD KEY IS
  FD-XREF-ACCT-ID` [app/cbl/CBACT04C.cbl:394-395]; the value lands on the
  transaction via `MOVE XREF-CARD-NUM TO TRAN-CARD-NUM`
  [app/cbl/CBACT04C.cbl:495].
- Consequence for a rewrite: one-card-per-account is an unstated invariant baked
  into a file definition. The target's data model must either enforce it or decide
  how interest is attributed across cards.

### D8 — Dead or contradictory logic · S2 — Authorization gaps

#### A-INT-19 — The account status and credit limit are never examined
- Severity: **High** · Class: **S2** (primary — "entitlement fields present in the
  record the money path already holds but never tested", the instantiation
  A-POST-25 uses for the identical construct) · also D8 (status field set
  elsewhere, read nowhere here) · Confidence: `●` (the absence, in this program) /
  `◐` (the "nowhere" half, established by grep — zero hits for either name over
  [app/cbl/CBACT04C.cbl:1-652])
- **Classification and severity correction (correction pass), raised from
  Medium/D8-only.** The first pass filed this under D8 and separately declared S2
  `none found`, while the sibling packet filed the same construct as S2/HIGH
  (A-POST-25). Two judges using incompatible widths for one class is what "applied
  LITERALLY" is meant to prevent, so S2 is now instantiated identically in both
  batch fragments and this finding carries the class and the sibling's severity.
  Nothing in the original evidence is withdrawn.
- Summary: interest accrues on every account that has category balances,
  regardless of whether the account is active, and regardless of whether the
  accrual pushes it past its credit limit.
- Evidence: `ACCT-ACTIVE-STATUS PIC X(01)` [app/cpy/CVACT01Y.cpy:6] and
  `ACCT-CREDIT-LIMIT PIC S9(10)V99` [app/cpy/CVACT01Y.cpy:8] are present in the
  record read at [app/cbl/CBACT04C.cbl:373] and appear in no condition anywhere in
  the program [app/cbl/CBACT04C.cbl:180-648]; the only test before accrual is
  `IF DIS-INT-RATE NOT = 0` [app/cbl/CBACT04C.cbl:214].
- Consequence for a rewrite: whether closed/inactive accounts should accrue is a
  business rule the code answers by omission. The target must make the eligibility
  test explicit.

#### A-INT-20 — A record counter is maintained and never read; every balance is dumped to SYSOUT instead
- Severity: **Medium** · Class: D8 · Confidence: `●`
- Summary: the job that moves money emits no control totals, while printing one
  line per input record including its balance.
- Evidence: `05 WS-RECORD-COUNT PIC 9(09) VALUE 0` [app/cbl/CBACT04C.cbl:172] and
  `ADD 1 TO WS-RECORD-COUNT` [app/cbl/CBACT04C.cbl:192] — the name appears
  nowhere else in the program [app/cbl/CBACT04C.cbl:180-648];
  `DISPLAY TRAN-CAT-BAL-RECORD` [app/cbl/CBACT04C.cbl:193] prints every record;
  the only other `DISPLAY`s are the start/end banners
  [app/cbl/CBACT04C.cbl:181], [app/cbl/CBACT04C.cbl:230] and error messages.
- Consequence for a rewrite: there is no way to reconcile a run (records read,
  accounts posted, total interest accrued) and no way to detect A-INT-12's missing
  account from the job log. Control totals are a required addition, and the
  per-record dump of balances is an unnecessary data exposure in SYSOUT.

#### A-INT-21 — 76 bytes of every transaction description are never assigned
- Severity: **Medium** · Class: D8 (closest fit; the catalog has no "uninitialised output" class) · Confidence: `●`
- Summary: `STRING` writes 24 characters into a `PIC X(100)` description and
  leaves the rest untouched; the record is written to the file with whatever the
  runtime left in working storage.
- Evidence: `STRING 'Int. for a/c ', ACCT-ID DELIMITED BY SIZE INTO TRAN-DESC`
  [app/cbl/CBACT04C.cbl:485-489] — 13 + 11 characters [app/cpy/CVACT01Y.cpy:5]
  into `TRAN-DESC PIC X(100)` [app/cpy/CVTRA05Y.cpy:9]; COBOL `STRING` leaves the
  remainder unchanged. `TRAN-RECORD` is a WORKING-STORAGE copybook with no `VALUE`
  clause on any field [app/cbl/CBACT04C.cbl:117], [app/cpy/CVTRA05Y.cpy:4-18]; the
  program contains no `INITIALIZE` and its only `MOVE SPACES` are the three
  merchant fields [app/cbl/CBACT04C.cbl:473-500],
  [app/cbl/CBACT04C.cbl:492-494]. The record is then written whole
  [app/cbl/CBACT04C.cbl:500].
- Consequence for a rewrite: positions 25-100 of a customer-visible description
  field carry residual storage on every interest record ever produced. Any
  consumer that renders `TRAN-DESC` renders garbage, and any diff of two runs is
  noise. `TRAN-DESC` is not the only undefined region of the record — the 20-byte
  tail is **A-INT-30**.

#### A-INT-30 — The transaction record's trailing 20-byte `FILLER` is never assigned here either
- Severity: **Medium** · Class: D8 (same "closest fit" as A-INT-21 and A-POST-26;
  the catalog has no "uninitialised output" class) · Confidence: `●` (the
  field-by-field build and the absence of `INITIALIZE`) / `◐` (that the bytes
  therefore carry residual storage rather than a runtime-supplied value)
- **Cross-reference.** A-POST-26(a) confirms the identical defect for the *other*
  producer of `CVTRA05Y` records. The same layout was "confirmed uninitialised" in
  one fragment and unstated in the other; it is now stated in both, with the same
  class and the same severity.
- Summary: `1300-B-WRITE-TX` builds `TRAN-RECORD` field by field and never touches
  the trailing `05 FILLER PIC X(20)`; the record is a WORKING-STORAGE copy with no
  `VALUE` and the program contains no `INITIALIZE`, so bytes 331-350 of every
  interest transaction are whatever was in storage.
- Evidence: `05 FILLER PIC X(20)` is the last field of the 350-byte layout —
  16+2+4+10+100+11+9+50+50+10+16+26+26 = 330 bytes precede it
  [app/cpy/CVTRA05Y.cpy:4-18], [app/cpy/CVTRA05Y.cpy:18]; the record is
  `COPY CVTRA05Y` in WORKING-STORAGE with no `VALUE` on any field
  [app/cbl/CBACT04C.cbl:117]; the build assigns `TRAN-ID`, `TRAN-TYPE-CD`,
  `TRAN-CAT-CD`, `TRAN-SOURCE`, `TRAN-DESC`, `TRAN-AMT`, `TRAN-MERCHANT-ID`, the
  three merchant text fields, `TRAN-CARD-NUM`, `TRAN-ORIG-TS` and `TRAN-PROC-TS`
  and stops [app/cbl/CBACT04C.cbl:473-498]; the record is then written whole
  [app/cbl/CBACT04C.cbl:500]. `◐` The program contains **no** `INITIALIZE` verb at
  all — a grep over [app/cbl/CBACT04C.cbl:1-652] returns zero hits; that is a
  whole-file grep, not an anchorable span, hence the inferred glyph. (Contrast the
  sibling, which at least issues `INITIALIZE` on the category-balance record —
  [app/cbl/CBTRN02C.cbl:504] — though `INITIALIZE` without `REPLACING` does not
  touch `FILLER` either, which is A-POST-26(b).)
- Consequence for a rewrite: the interest run and the posting run write the same
  350-byte layout into the same master, and both leave the same 20 bytes
  undefined. Records are not byte-reproducible, a whole-record hash or a
  file-level diff is meaningless, and any future use of those bytes inherits
  cross-record leakage. A rewrite must define every byte it persists — and the fix
  has to be applied to both producers, not one.

#### A-INT-22 — Dead store: `MOVE 8 TO APPL-RESULT` in every open and close paragraph
- Severity: **Low** · Class: D8 · Confidence: `●`
- Summary: a sentinel value is assigned and unconditionally overwritten two
  statements later; `8` is never tested anywhere.
- Evidence: the pattern appears in all ten open/close paragraphs —
  [app/cbl/CBACT04C.cbl:235], [app/cbl/CBACT04C.cbl:253],
  [app/cbl/CBACT04C.cbl:271], [app/cbl/CBACT04C.cbl:290],
  [app/cbl/CBACT04C.cbl:308], [app/cbl/CBACT04C.cbl:523],
  [app/cbl/CBACT04C.cbl:542], [app/cbl/CBACT04C.cbl:560],
  [app/cbl/CBACT04C.cbl:578], [app/cbl/CBACT04C.cbl:596] — each immediately
  followed by an `IF … MOVE 0 … ELSE MOVE 12 …` that covers both cases. The only
  condition-names on the field are `88 APPL-AOK VALUE 0` and
  `88 APPL-EOF VALUE 16` [app/cbl/CBACT04C.cbl:133-135]; `12` and `8` are tested
  nowhere.
- Consequence for a rewrite: noise that suggests a three-valued protocol which
  does not exist. Drop it; do not reconstruct an `APPL-RESULT` state machine.

#### A-INT-23 — The disclosure-group open failure reports the wrong file
- Severity: **Low** · Class: D8 · Confidence: `●`
- Summary: a copy/paste leftover names a file this program does not even allocate.
- Evidence: `DISPLAY 'ERROR OPENING DALY REJECTS FILE'`
  [app/cbl/CBACT04C.cbl:281] inside `0200-DISCGRP-OPEN`, which opens
  `DISCGRP-FILE` [app/cbl/CBACT04C.cbl:272]; no "daily rejects" DD exists in the
  job [app/jcl/INTCALC.jcl:22-41].
- Consequence for a rewrite: the message will send an operator to the wrong
  dataset during a night-batch failure. Messages must name the resource that
  actually failed.

#### A-INT-24 — Duplicate and mistyped data-names, and an alphanumeric comparison of a numeric key
- Severity: **Low** · Class: D8 · Confidence: `●` (declarations) / `◐` (latent risk)
- Summary: three latent declaration defects around the control break and the FDs.
- Evidence: (a) `FD-ACCT-DATA` is declared twice — `PIC X(289)` under
  `FD-ACCTFILE-REC` [app/cbl/CBACT04C.cbl:87] and `PIC X(334)` under
  `FD-TRANFILE-REC` [app/cbl/CBACT04C.cbl:92]; neither is ever referenced, so the
  ambiguity is latent rather than a compile error. (b) the doubled-prefix typo
  `FD-FD-TRAN-CAT-DATA` [app/cbl/CBACT04C.cbl:67], preserved verbatim.
  (c) `WS-LAST-ACCT-NUM PIC X(11) VALUE SPACES` [app/cbl/CBACT04C.cbl:167] is
  compared against `TRANCAT-ACCT-ID PIC 9(11)` [app/cpy/CVTRA01Y.cpy:6] at
  [app/cbl/CBACT04C.cbl:194] — an alphanumeric comparison of a numeric-display
  item; `◐` correct for unsigned zoned decimal, a silent trap the day the field
  becomes `COMP-3` or signed. (d) the redundant guard `IF END-OF-FILE = 'N'`
  [app/cbl/CBACT04C.cbl:189] duplicating the loop condition
  [app/cbl/CBACT04C.cbl:188] — the "double condition that makes one branch
  impossible" of A-INT-01, recorded here for class completeness, **not** as an
  additional defect site.
- Consequence for a rewrite: types must be modelled explicitly (the account id is
  numeric, the sentinel is not), and the duplicated FD name must not be carried
  into a generated model.

### D9 — Resource leaks / unclosed handles

#### A-INT-25 — Every abend path exits with all five files still open
- Severity: **Medium** · Class: D9 · Confidence: `●` (control flow) / `◐` (KSDS state)
- Summary: `9999-ABEND-PROGRAM` calls `CEE3ABD` directly; no CLOSE is performed on
  any of the ten failure paths that reach it.
- Evidence: the five opens [app/cbl/CBACT04C.cbl:236],
  [app/cbl/CBACT04C.cbl:254], [app/cbl/CBACT04C.cbl:272],
  [app/cbl/CBACT04C.cbl:291], [app/cbl/CBACT04C.cbl:309] are matched by five
  closes reached **only** on the normal path after the loop
  [app/cbl/CBACT04C.cbl:224-228]; `9999-ABEND-PROGRAM` contains
  `DISPLAY` + `MOVE` + `CALL 'CEE3ABD' USING ABCODE, TIMING` and nothing else
  [app/cbl/CBACT04C.cbl:628-632]; it is performed from ten distinct error branches
  (e.g. [app/cbl/CBACT04C.cbl:248], [app/cbl/CBACT04C.cbl:345],
  [app/cbl/CBACT04C.cbl:368], [app/cbl/CBACT04C.cbl:389],
  [app/cbl/CBACT04C.cbl:434], [app/cbl/CBACT04C.cbl:458],
  [app/cbl/CBACT04C.cbl:513]). `◐` `ACCOUNT-FILE` is the one opened `I-O`
  [app/cbl/CBACT04C.cbl:291], so it is the KSDS left flagged open-for-update and
  needing operator recovery.
- Consequence for a rewrite: error exits must release resources deterministically
  (RAII / try-finally / context manager). The current shape leaves cleanup to the
  language runtime on every failure.

#### A-INT-26 — On abend the transaction file is deleted while the balance updates survive
- Severity: **Critical** · Class: D9 (DD disposition on abnormal end) · Confidence: `●`
- Summary: the abnormal-termination disposition discards the whole output
  generation, including records already written, while every `REWRITE` already
  applied to the account master is permanent — money moved, audit trail gone.
- Evidence: `//TRANSACT DD DISP=(NEW,CATLG,DELETE)` — the third subparameter is
  the abnormal-end disposition [app/jcl/INTCALC.jcl:37] — on
  `DSN=AWS.M2.CARDDEMO.SYSTRAN(+1)` [app/jcl/INTCALC.jcl:41], written by
  [app/cbl/CBACT04C.cbl:500]; `//ACCTFILE DD DISP=SHR` on a pre-existing KSDS
  [app/jcl/INTCALC.jcl:33-34] updated in place by
  `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` + `REWRITE`
  [app/cbl/CBACT04C.cbl:352-356]; every failure path reaches
  [app/cbl/CBACT04C.cbl:628-632]. There is no `COMMIT`/`ROLLBACK`, no checkpoint,
  no restart marker and no "already accrued" flag anywhere in the program
  [app/cbl/CBACT04C.cbl:180-648] or the job [app/jcl/INTCALC.jcl:22-41].
- Consequence for a rewrite: a mid-run failure — which A-INT-13 makes reachable
  from ordinary reference data — leaves accounts whose balance has been increased
  with **no surviving transaction record at all**, and the only recovery (re-run)
  re-accrues interest for every account already posted (A-INT-09). This is
  strictly worse than a partially updated master whose postings are at least
  documented. The rewrite needs a real unit of work and a restartable, idempotent
  accrual.

### S3 — Injection & unvalidated input

#### A-INT-27 — The JCL PARM is consumed without any length or format validation
- Severity: **Medium** · Class: S3 (COBOL/JCL instantiation: unvalidated external
  input concatenated into a persistent key; no SQL or command construction exists
  in this unit) · Confidence: `●` (absence of validation) / `◐` (short-PARM behaviour)
- Summary: the program declares the PARM length field and never examines it, never
  checks that `PARM-DATE` is a date, and copies it verbatim into the identifier of
  every transaction it writes.
- Evidence: `05 PARM-LENGTH PIC S9(04) COMP` / `05 PARM-DATE PIC X(10)`
  [app/cbl/CBACT04C.cbl:176-178]; `PROCEDURE DIVISION USING EXTERNAL-PARMS`
  [app/cbl/CBACT04C.cbl:180]; `PARM-LENGTH` never appears again
  [app/cbl/CBACT04C.cbl:180-648]; `STRING PARM-DATE, WS-TRANID-SUFFIX … INTO
  TRAN-ID` [app/cbl/CBACT04C.cbl:476-479]. `◐` With a PARM shorter than 10 bytes,
  `PARM-DATE` reads storage beyond what the caller passed — an out-of-bounds read
  whose content then becomes a persisted transaction id.
- Consequence for a rewrite: the run parameter is a trusted-by-default external
  input on the path to durable keys. Validate length and format at the boundary
  and fail the run, rather than embedding unvalidated bytes in the ledger.

### `none found` in this unit, and one open `○`

- **S1 — `none found`.** `●` Every line of `app/cbl/CBACT04C.cbl`
  [app/cbl/CBACT04C.cbl:1-652], `app/jcl/INTCALC.jcl` [app/jcl/INTCALC.jcl:1-44]
  and `app/jcl/DISCGRP.jcl` [app/jcl/DISCGRP.jcl:1-65] was read; the only literals
  are file statuses, `'DEFAULT'`, `'System'`, `'01'`, `'05'`, `'0000'`, the abend
  code `999` and dataset names. No password, key, userid or credential is present,
  compared or stored. The JCL carries `NOTIFY=&SYSUID` only
  [app/jcl/INTCALC.jcl:2].
- **S2 — not `none found`; the verdict is A-INT-19.** `●` The unit is a batch job
  invoked as `//STEP15 EXEC PGM=CBACT04C` [app/jcl/INTCALC.jcl:22] with no user
  context — it reads no userid, has no `LINKAGE` field other than `PARM-LENGTH` /
  `PARM-DATE` [app/cbl/CBACT04C.cbl:175-178], and performs no role test anywhere
  [app/cbl/CBACT04C.cbl:180-232]; access control for the *job* is dataset-level
  (RACF), which is not expressed in any file of this unit. Under the S2
  instantiation shared with `transaction-posting` the unit does have an S2
  finding: A-INT-19.
- **`○` GAP (not a finding).** Whether the RACF profiles on
  `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` and `…DISCGRP.VSAM.KSDS`
  [app/jcl/INTCALC.jcl:33-36] restrict who may run `DISCGRP.jcl` — the job that
  can rewrite every interest rate wholesale (A-INT-16) — cannot be determined from
  the source and needs a human.

---

## 4. Findings — unit `transaction-posting`

31 findings (4 Critical, 12 High, 10 Medium, 5 Low). Five of them —
**A-POST-31**, **A-POST-29**, **A-POST-30**, **A-POST-10** and **A-POST-15** —
are cross-unit and are presented in §2 (X1, X3, X4, X5, X6); the 26 below are the
unit-local ones.

### D9 — Resource leaks / unclosed handles

#### A-POST-01 — `OPEN OUTPUT` on the live transaction master wipes it every run
- Severity: **CRITICAL** · Class: D9 (resource/handle lifecycle — the closest
  catalog class; the defect is the *mode* a handle is opened in) · Confidence: `◐`
- What: `0100-TRANFILE-OPEN` codes `OPEN OUTPUT TRANSACT-FILE` on a file declared
  `ORGANIZATION IS INDEXED` whose DD points at the live master
  `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` with `DISP=SHR`. The only verb ever issued
  against the file is `WRITE`; it is never read.
- Evidence: [app/cbl/CBTRN02C.cbl:254-270], [app/cbl/CBTRN02C.cbl:256],
  [app/cbl/CBTRN02C.cbl:34-38], [app/jcl/POSTTRAN.jcl:28-29],
  [app/cbl/CBTRN02C.cbl:564].
- Why `◐`: the anchor proves the verb and its status check `●`; that `OPEN OUTPUT`
  on a KSDS is a *load* open that replaces the cluster is the IBM VSAM/COBOL
  contract, asserted nowhere in this repository. This premise is the single thing
  a reviewer should confirm first — A-POST-05, the `COMBTRAN` ordering constraint
  in A-POST-15 and Q-02/Q-14 all rest on it and on nothing else.
- Consequence for a rewrite: the posting run's real contract is *replace the
  transaction history with today's postings*, not *append*. The existence of
  `COMBTRAN`, which re-merges `TRANSACT.BKUP(0)` + `SYSTRAN(0)` back into the
  master [app/jcl/COMBTRAN.jcl:22-48], reads as the compensating step. A rewrite
  must decide explicitly: append-only ledger (and delete COMBTRAN's reload), or
  keep the wipe-and-remerge dance. Silence here loses history.

#### A-POST-02 — The rejects generation is deleted exactly when it is needed
- Severity: **HIGH** · Class: D9 · Confidence: `●`
- What: `DALYREJS` is allocated `DISP=(NEW,CATLG,DELETE)`; the third subparameter
  is the *abnormal-termination* disposition. Any abend in `CBTRN02C` — including
  one raised by a *later* transaction — scratches the whole generation, losing
  every reject already written in that run.
- Evidence: [app/jcl/POSTTRAN.jcl:34], [app/cbl/CBTRN02C.cbl:446-465],
  [app/cbl/CBTRN02C.cbl:707-711].
- Consequence: the audit trail of rejected money is the one artefact that does not
  survive the failure case. A rewrite must persist rejects incrementally and
  durably, independently of the run's outcome. Note also the retention ceiling in
  A-POST-13.

#### A-POST-03 — Every error path exits with all six files open
- Severity: **MEDIUM** · Class: D9 · Confidence: `◐`
- What: there is no `CLOSE` on any error path. Every failure funnels into
  `9999-ABEND-PROGRAM` → `CALL 'CEE3ABD' USING ABCODE, TIMING` with `TIMING = 0`,
  the LE convention for "abend immediately, no normal termination processing". The
  `CLOSE` paragraphs run only on the normal path, after the loop.
- Evidence: opens [app/cbl/CBTRN02C.cbl:238], [app/cbl/CBTRN02C.cbl:256],
  [app/cbl/CBTRN02C.cbl:275], [app/cbl/CBTRN02C.cbl:293],
  [app/cbl/CBTRN02C.cbl:311], [app/cbl/CBTRN02C.cbl:329]; abend
  [app/cbl/CBTRN02C.cbl:707-711]; normal-path closes
  [app/cbl/CBTRN02C.cbl:221-226]. Same shape in `CBTRN01C`:
  [app/cbl/CBTRN01C.cbl:254], [app/cbl/CBTRN01C.cbl:273],
  [app/cbl/CBTRN01C.cbl:291], [app/cbl/CBTRN01C.cbl:309],
  [app/cbl/CBTRN01C.cbl:327], [app/cbl/CBTRN01C.cbl:345],
  [app/cbl/CBTRN01C.cbl:469-473].
- Why `◐`: LE task termination will generally close the files; what the anchor
  cannot prove is that the two `I-O` money files (`ACCTFILE`, `TCATBALF`) have
  their buffers flushed and their indexes consistent after an immediate abend.
- Consequence: a rewrite needs an explicit teardown on the failure path, not a
  reliance on process death.

### D2 — Non-atomic counters & IDs

#### A-POST-04 — Read-add-`REWRITE` on shared VSAM, no serialisation, no unit of work
- Severity: **CRITICAL** · Class: D2 · Confidence: `◐` (the code `●`, the
  concurrency exposure `◐`)
- What: the account balance and the category balance are both mutated by the
  textbook non-atomic sequence — `READ ... INTO`, `ADD ... TO`, `REWRITE` —
  against clusters allocated `DISP=SHR`, with `SHAREOPTIONS(2 3)` on the master,
  no `ENQ`, no CICS/DB2 verb, and no syncpoint or rollback anywhere in the
  program. Three files (`ACCTDATA`, `TCATBALF`, `TRANSACT`) are updated per
  transaction with no unit of work spanning them.
- Evidence: account read [app/cbl/CBTRN02C.cbl:393-399], mutation + rewrite
  [app/cbl/CBTRN02C.cbl:545-559]; category read [app/cbl/CBTRN02C.cbl:473-479],
  mutation + rewrite [app/cbl/CBTRN02C.cbl:526-542]; ordering of the three
  persists [app/cbl/CBTRN02C.cbl:440-442]; allocations
  [app/jcl/POSTTRAN.jcl:39-42], [app/jcl/TRANFILE.jcl:55]. Contrast:
  `TRANFILE.jcl` explicitly closes the same files in the CICS region before
  touching them [app/jcl/TRANFILE.jcl:22-28]; `POSTTRAN` does not
  [app/jcl/POSTTRAN.jcl:1-42].
- Consequence: (a) a lost update if any online transaction rewrites the same
  account record between this program's `READ` and its `REWRITE`; (b) if the
  master `WRITE` fails after both balance updates have been persisted, the program
  abends with money moved and no transaction record behind it
  [app/cbl/CBTRN02C.cbl:562-578]. A rewrite must put the three mutations in one
  transaction, or make the posting idempotent and replayable (A-POST-05).

#### A-POST-05 — No duplicate detection: posting is not idempotent, and the evidence hides it
- Severity: **CRITICAL** · Class: D2 (ID uniqueness never enforced before the
  write) · Confidence: `◐`
- What: `DALYTRAN-ID` is never looked up against the transaction master before
  posting. The master is opened `OUTPUT`, not `I-O`, so it cannot even be read.
  Re-running `POSTTRAN` on the same daily file re-executes every
  `ADD DALYTRAN-AMT TO ACCT-CURR-BAL` and every `ADD DALYTRAN-AMT TO
  TRAN-CAT-BAL` against the same `DISP=SHR` clusters — while the master still
  *looks* right, because the same run wiped and reloaded it (A-POST-01).
- Evidence: [app/cbl/CBTRN02C.cbl:256], [app/cbl/CBTRN02C.cbl:564],
  [app/cbl/CBTRN02C.cbl:547], [app/cbl/CBTRN02C.cbl:508],
  [app/cbl/CBTRN02C.cbl:527], [app/jcl/POSTTRAN.jcl:30-31],
  [app/jcl/POSTTRAN.jcl:39-42]. Within a single run, two input records sharing an
  id collide on the KSDS key and abend the program *after* both have hit the
  balances [app/cbl/CBTRN02C.cbl:566-578]. `CBTRN01C` performs no duplicate check
  either [app/cbl/CBTRN01C.cbl:203], [app/cbl/CBTRN01C.cbl:229],
  [app/cbl/CBTRN01C.cbl:243].
- Consequence: double-posting doubles the money and the artefact an operator would
  inspect to detect it is precisely the one that conceals it. There is also no
  safe restart after a mid-file abend: 1..n-1 are already applied, `DALYTRAN.PS`
  has no position marker [app/jcl/POSTTRAN.jcl:30-31], no `CHKPT`/`RESTART` exists
  [app/jcl/POSTTRAN.jcl:1-42]. A rewrite needs a posted-transaction key check or a
  natural idempotency key.

### D7 — Silent fallbacks

#### A-POST-06 — The account `REWRITE` status is never checked; a failed account update still posts
- Severity: **CRITICAL** · Class: D7 (ignored return code) · Confidence: `●`
- What: `2800-UPDATE-ACCOUNT-REC` is the only money-moving paragraph without the
  `APPL-RESULT` / FILE STATUS gate that every other I/O paragraph carries. Its
  only error handling is `INVALID KEY`, which sets reason `109` — *after* the
  `IF WS-VALIDATION-FAIL-REASON = 0` test has already chosen the posting branch.
  Control returns to `2000-POST-TRANSACTION`, which proceeds to
  `2900-WRITE-TRANSACTION-FILE` regardless.
- Evidence: [app/cbl/CBTRN02C.cbl:545-560], [app/cbl/CBTRN02C.cbl:554-559],
  [app/cbl/CBTRN02C.cbl:211-216], [app/cbl/CBTRN02C.cbl:441-442]; contrast the
  gated sibling [app/cbl/CBTRN02C.cbl:512-524].
- Consequence: a `REWRITE` failing with anything other than an invalid key (a
  `'9x'` logic error, a locked record) is completely unnoticed; and even the
  invalid-key case still produces a transaction-master record and an
  already-updated category balance. The failure leaves no trace — not in
  `DALYREJS`, not in `WS-REJECT-COUNT`, not in the return code, and the next
  record resets the reason to 0 [app/cbl/CBTRN02C.cbl:208]. Account balance and
  transaction history silently diverge.
- **Severity calibration (correction pass), unchanged at CRITICAL.** A-INT-12
  describes the same failure shape and was rated High while this one, which is
  merely *conditional* on a `REWRITE` failing [app/cbl/CBTRN02C.cbl:554-559], was
  CRITICAL. A-INT-12 is *deterministic* (its flush fires only on a control break
  [app/cbl/CBACT04C.cbl:194-196] and the EOF branch is dead
  [app/cbl/CBACT04C.cbl:219-222], so one account per run always diverges). **One
  line of justification: a failure shape that occurs on every run cannot rank
  below the same shape occurring only when an I/O error happens — so both are
  CRITICAL, and A-INT-12 was raised rather than this one lowered.**

#### A-POST-14 — `INVALID KEY`-only handling launders I/O failures into business rejects
- Severity: **HIGH** · Class: D7 · Confidence: `●`
- What: the XREF and ACCOUNT reads in `1500-A`/`1500-B` test neither
  `XREFFILE-STATUS` nor `ACCTFILE-STATUS`; their sole error branch is
  `INVALID KEY`, which assigns business reasons `100` ("invalid card number") and
  `101` ("account record not found").
- Evidence: [app/cbl/CBTRN02C.cbl:380-392], [app/cbl/CBTRN02C.cbl:393-399],
  [app/cbl/CBTRN02C.cbl:384-387], [app/cbl/CBTRN02C.cbl:396-399].
- Consequence: a broken index, an unavailable cluster or a hardware error rejects
  an entire day's file as "unknown cards", ends with RC=4 rather than abending
  (A-POST-18), and the operator sees a business anomaly rather than an
  infrastructure one. A rewrite must separate "not found" from "could not read".

#### A-POST-16 — `TRANFILE` can leave the CICS region without its transaction master
- Severity: **HIGH** · Class: D7 · Confidence: `●` for the missing condition, `◐`
  for the flush behaviour
- What: `CLCIFIL` issues `CEMT SET FIL(TRANSACT ) CLO` and `CEMT SET FIL(CXACAIX )
  CLO` against region `CICSAWSA` at the start of the job; `OPCIFIL` reopens them
  at the end and carries **no `COND=EVEN`** (the job has no `COND=` at all), so
  standard step sequencing flushes it if any of `STEP05`-`STEP30` abends.
- Evidence: [app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:116-122],
  [app/jcl/TRANFILE.jcl:1-125], [app/jcl/TRANFILE.jcl:32-112].
- Consequence: the online region runs without its transaction master and without
  the `CXACAIX` alternate index until an operator issues `CEMT SET FIL(...) OPE`
  by hand. Nothing in the unit automates recovery — operational half of Q-21.

#### A-POST-17 — `TRANIDX` is not re-runnable but does not fail fatally
- Severity: **MEDIUM** · Class: D7 · Confidence: `●` for the code, `◐` for the
  re-run behaviour
- What: `TRANFILE` guards its defines with a `DELETE` plus
  `IF MAXCC LE 08 THEN SET MAXCC = 0` after each; the duplicated `TRANIDX` goes
  straight to `DEFINE ALTERNATEINDEX` and `DEFINE PATH` with no `DELETE` and no
  `MAXCC` reset anywhere in the job, and — per A-POST-15 — no step is conditioned,
  so `STEP30 BLDINDEX` runs regardless against whatever AIX the earlier run left.
- Evidence: [app/jcl/TRANIDX.jcl:22-34], [app/jcl/TRANIDX.jcl:39-44],
  [app/jcl/TRANIDX.jcl:49-54], [app/jcl/TRANIDX.jcl:1-58],
  [app/jcl/TRANFILE.jcl:32-41]. The duplication itself:
  [app/jcl/TRANIDX.jcl:22-54] vs [app/jcl/TRANFILE.jcl:79-112] — two places to
  change one alternate-index definition, with no shared PROC. `TRANIDX` also does
  not close the CICS files first, unlike `TRANFILE` [app/jcl/TRANIDX.jcl:1-58] vs
  [app/jcl/TRANFILE.jcl:22-28].
- Consequence: a re-run produces two non-zero IDCAMS steps and a third that
  proceeds anyway — noisy but not fatal, the worst kind of signal. A rewrite must
  make index (re)build idempotent.

#### A-POST-18 — RC=4 on any reject, and nothing acts on it
- Severity: **LOW** · Class: D7 · Confidence: `●`
- What: `CBTRN02C` sets `RETURN-CODE` 4 if `WS-REJECT-COUNT > 0`; `POSTTRAN` has a
  single step and no `COND`, so the code is emitted and ignored. A run where every
  record was rejected (see A-POST-14) is indistinguishable, job-side, from one
  with a single reject.
- Evidence: [app/cbl/CBTRN02C.cbl:229-231], [app/jcl/POSTTRAN.jcl:23-42].
- Consequence: a rewrite needs a threshold/abort policy on reject volume, not a
  flat RC=4.

### D8 — Dead or contradictory logic

#### A-POST-07 — Validation order: reject reason 102 is overwritten by 103
- Severity: **HIGH** · Class: D8 · Confidence: `●`
- What: inside `1500-B-LOOKUP-ACCT`'s `NOT INVALID KEY` branch, check 2b (expiry)
  runs *unconditionally* after check 2a (credit limit). Both write the same field
  `WS-VALIDATION-FAIL-REASON`, so a transaction that is BOTH over limit and past
  expiration is reported as `103` only.
- Evidence: [app/cbl/CBTRN02C.cbl:407-420], specifically the two writes
  [app/cbl/CBTRN02C.cbl:410] and [app/cbl/CBTRN02C.cbl:417]; the short-circuit
  that *is* implemented, one level up [app/cbl/CBTRN02C.cbl:370-378].
- Consequence: the over-limit condition disappears from the reject file, so the
  reject population understates limit breaches and a resubmission fixed only for
  expiry will be rejected again. A rewrite must return the full set of failed
  rules, not the last one to write.

#### A-POST-08 — Reason 109 is set but can never be read
- Severity: **HIGH** · Class: D8 (flag set but never read; the reject path for it
  is unreachable — D1 cross-reference) · Confidence: `●`
- What: `109` / `'ACCOUNT RECORD NOT FOUND'` is assigned in
  `2800-UPDATE-ACCOUNT-REC`, downstream of the branch that already dispatched to
  `2000-POST-TRANSACTION`. `2500-WRITE-REJECT-REC` is therefore never reachable
  for it, `WS-REJECT-COUNT` is never incremented for it, and the next record
  resets the field. Its description literal is also a duplicate of reason `101`'s,
  so the two are indistinguishable in the reject file even if 109 ever got there.
- Evidence: [app/cbl/CBTRN02C.cbl:556-558], [app/cbl/CBTRN02C.cbl:211-216],
  [app/cbl/CBTRN02C.cbl:208], [app/cbl/CBTRN02C.cbl:397-399].
- Consequence: dead error reporting. A rewrite must not carry code 109 forward as
  if it were an observed reject reason — nothing in production can ever have
  emitted it.

#### A-POST-09 — Sign inconsistency: a payment raises the measured exposure
- Severity: **HIGH** · Class: D8 (contradictory logic between an accumulator and
  its consumer) · Confidence: `●` for the statements, `○` for the intent
- What: `2800-UPDATE-ACCOUNT-REC` routes a negative amount into
  `ACCT-CURR-CYC-DEBIT` with `ADD`, so the bucket accumulates **negative** values;
  the credit-limit test then **subtracts** that bucket. A −300.00 payment moves the
  bucket to −500.00 and the next limit test computes
  `1000.00 − (−500.00) + amt` — the payment *increased* measured exposure by
  300.00. A zero-amount transaction is routed to the credit bucket.
- Evidence: [app/cbl/CBTRN02C.cbl:547-552], [app/cbl/CBTRN02C.cbl:403-405],
  [app/cbl/CBTRN02C.cbl:551], [app/cbl/CBTRN02C.cbl:404],
  [app/cpy/CVACT01Y.cpy:13-14].
- Consequence: customers who pay down their balance get *less* available credit,
  cumulatively. Whether the bucket is meant to hold a positive magnitude (making
  the `−` right and the `ADD` wrong) or a signed value (making the `−` wrong)
  cannot be settled from the code — Q-05. A rewrite must state the sign convention
  of every accumulator explicitly.

#### A-POST-26 — Records are written with bytes no statement ever defines
- Severity: **MEDIUM** · Class: D8 (closest catalog class — logic that writes a
  record it does not fully define; the catalog has no "uninitialised data" class)
  · Confidence: `●`
- What: (a) `TRAN-RECORD`'s trailing `FILLER PIC X(20)` (bytes 331-350 of every
  posted transaction) is never set by `2000-POST-TRANSACTION` and the record comes
  from `COPY CVTRA05Y` in WORKING-STORAGE with no `VALUE`; (b)
  `2700-A-CREATE-TCATBAL-REC` uses `INITIALIZE` **without `REPLACING`**, which by
  definition does not touch `FILLER`, so the new record's `FILLER PIC X(22)` keeps
  whatever the previous `READ ... INTO` left there — residual data from another
  account's balance record is written into the new one.
- Evidence: [app/cpy/CVTRA05Y.cpy:18], [app/cbl/CBTRN02C.cbl:425-438],
  [app/cbl/CBTRN02C.cbl:107]; [app/cbl/CBTRN02C.cbl:503-510],
  [app/cbl/CBTRN02C.cbl:504], [app/cbl/CBTRN02C.cbl:474],
  [app/cpy/CVTRA01Y.cpy:10].
- Consequence: the persisted files are not byte-reproducible and carry
  cross-record leakage; any migration that treats those bytes as meaningful (or
  hashes whole records) will produce garbage or spurious differences. A rewrite
  must define every byte it writes. The twin defect in the other producer of the
  same layout is A-INT-30.

#### A-POST-27 — Diagnostics that name a different file than the one that failed
- Severity: **LOW** · Class: D8 · Confidence: `●`
- What: `CBTRN01C`'s `9000-DALYTRAN-CLOSE` tests `DALYTRAN-STATUS` but, on
  failure, displays `'ERROR CLOSING CUSTOMER FILE'` and dumps `CUSTFILE-STATUS` —
  wrong message *and* wrong status field. `CBTRN02C`'s `9300-DALYREJS-CLOSE` tests
  `DALYREJS-STATUS` and dumps `XREFFILE-STATUS`. In the JCL, `DALYREJS.jcl`'s step
  comment reads `DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS` while
  the step defines a rejects GDG.
- Evidence: [app/cbl/CBTRN01C.cbl:361-377], [app/cbl/CBTRN01C.cbl:372-373],
  [app/cbl/CBTRN02C.cbl:637-653], [app/cbl/CBTRN02C.cbl:649],
  [app/jcl/DALYREJS.jcl:18-28].
- Consequence: the first thing an operator reads during an incident points at the
  wrong dataset. Cheap to fix, expensive at 3 a.m.

### D4 — Hardcoded limits

#### A-POST-11 — The limit test's work field is one digit narrower than its operands
- Severity: **HIGH** · Class: D4 · Confidence: `●`
- What: `WS-TEMP-BAL PIC S9(09)V99` receives a `COMPUTE` over
  `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` and `DALYTRAN-AMT`, of which the
  first two are `PIC S9(10)V99`. There is no `ROUNDED` and no `ON SIZE ERROR`.
- Evidence: [app/cbl/CBTRN02C.cbl:187], [app/cbl/CBTRN02C.cbl:403-405],
  [app/cpy/CVACT01Y.cpy:13-14], [app/cpy/CVACT01Y.cpy:8].
- Consequence: a projected exposure of 1 000 000 000.00 or more is truncated on
  the left, silently, and the comparison `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`
  then sees an apparently tiny figure — an over-limit transaction is **accepted**.
  The authorisation decision fails open.
- **Scope note.** This finding inspects the same `COMPUTE` as A-POST-29 but only
  for field width. It says nothing about the operand set, which is wrong
  independently of the width — see **X3 / A-POST-29**. The two broader instances
  of the same "authorisation fails open" shape are A-POST-29 and **A-POST-30**,
  both rated HIGH to match this one.

#### A-POST-12 — No `ON SIZE ERROR` on any money `ADD`: silent wraparound
- Severity: **MEDIUM** · Class: D4 · Confidence: `●`
- What: none of the money accumulations carries `ON SIZE ERROR`. The account
  fields are `PIC S9(10)V99` (ceiling 9 999 999 999.99) and the category balance
  `PIC S9(09)V99` (ceiling 999 999 999.99), while a single `DALYTRAN-AMT` can be
  up to 999 999 999.99.
- Evidence: [app/cbl/CBTRN02C.cbl:547-551], [app/cbl/CBTRN02C.cbl:508],
  [app/cbl/CBTRN02C.cbl:527], [app/cpy/CVACT01Y.cpy:7],
  [app/cpy/CVACT01Y.cpy:13-14], [app/cpy/CVTRA01Y.cpy:9],
  [app/cpy/CVTRA06Y.cpy:10].
- Consequence: a *single* maximal transaction against a balance already at or
  above 9 000 000 000.00 discards the high-order digit; the category balance wraps
  one order of magnitude earlier and, per A-POST-10, nothing in this unit ever
  shrinks the cycle buckets, so cumulative wrap is reachable without any single
  large amount. A rewrite needs range checks on input and checked arithmetic.

#### A-POST-13 — Hardcoded capacity and retention limits in the JCL
- Severity: **LOW** · Class: D4 · Confidence: `●`
- What / evidence:
  - rejects GDG `LIMIT(5) SCRATCH` — only the five most recent reject generations
    survive, older ones are physically scratched [app/jcl/DALYREJS.jcl:24-28];
  - transaction master `CYLINDERS(1 5)` — primary 1 cylinder, secondary 5, with
    the usual 16-extent ceiling [app/jcl/TRANFILE.jcl:49-50];
  - alternate index `CYLINDERS(5,1)` [app/jcl/TRANIDX.jcl:32];
  - rejects `LRECL=430` hardcoded in the JCL and matching `FD-REJS-RECORD`
    (350 + 80) only by convention [app/jcl/POSTTRAN.jcl:36],
    [app/cbl/CBTRN02C.cbl:81-84];
  - `RECORDSIZE(350 350)` / `KEYS(16 0)` restate the copybook layout in a second
    place [app/jcl/TRANFILE.jcl:53-54], [app/cpy/CVTRA05Y.cpy:5].
- Consequence: what overflows when exceeded — reject history older than five runs
  is unrecoverable; a master that outgrows its extents fails the run; changing any
  record layout requires a coordinated JCL edit in two jobs. A rewrite must
  externalise these as configuration and state the retention policy.

### D6 — Loop-tail / last-record loss

#### A-POST-19 — `CBTRN01C` loop tail: the last record is processed twice
- Severity: **MEDIUM** · Class: D6 · Confidence: `●`
- What: in `CBTRN01C`'s driving loop only the `DISPLAY` is protected by
  `IF END-OF-DAILY-TRANS-FILE = 'N'`; the three statements that set the lookup key
  and `PERFORM 2000-LOOKUP-XREF` (and possibly `3000-READ-ACCOUNT`) sit OUTSIDE
  that guard. `READ ... INTO` on `AT END` leaves `DALYTRAN-RECORD` unchanged, so
  the EOF iteration re-runs the lookups against the **stale last record**. On an
  empty input file the same statements run against a never-initialised record
  area.
- Evidence: [app/cbl/CBTRN01C.cbl:164-186], [app/cbl/CBTRN01C.cbl:167-172],
  [app/cbl/CBTRN01C.cbl:203-217], [app/cpy/CVTRA06Y.cpy:4-18],
  [app/cbl/CBTRN01C.cbl:99]. The equivalent block in `CBTRN02C` is correctly
  inside the guard [app/cbl/CBTRN02C.cbl:202-219] — the two programs differ
  exactly here, which is what makes this a defect and not a style.
- Consequence: today the damage is bounded because `CBTRN01C` persists nothing
  (A-POST-22) — one duplicated diagnostic per run, or one spurious "CARD NUMBER
  ... COULD NOT BE VERIFIED" naming garbage on an empty file. Ported as-is into a
  rewrite that *does* act on the record, it double-processes the last transaction
  of every batch. `CBTRN02C`'s tail was checked and is correct: the counters are
  displayed after the loop and no aggregation group is left pending
  [app/cbl/CBTRN02C.cbl:221-232].

### D1 — Unreachable / dead paths

#### A-POST-20 — Three files opened, enqueued and closed without a single `READ`
- Severity: **MEDIUM** · Class: D1 · Confidence: `●`
- What: `CBTRN01C` opens `CUSTOMER-FILE`, `CARD-FILE` and `TRANSACT-FILE` (the
  live transaction master) `INPUT` and closes them; the only `READ` verbs in the
  whole program target `DALYTRAN-FILE`, `XREF-FILE` and `ACCOUNT-FILE`.
- Evidence: opens [app/cbl/CBTRN01C.cbl:271-287], [app/cbl/CBTRN01C.cbl:307-323],
  [app/cbl/CBTRN01C.cbl:343-359]; the complete set of reads
  [app/cbl/CBTRN01C.cbl:203], [app/cbl/CBTRN01C.cbl:229],
  [app/cbl/CBTRN01C.cbl:243]; closes [app/cbl/CBTRN01C.cbl:379-395],
  [app/cbl/CBTRN01C.cbl:415-431], [app/cbl/CBTRN01C.cbl:451-467].
- Consequence: dead allocations and dataset enqueues on the customer, card and
  transaction-master files for the life of the job — contention against the online
  region for nothing. A rewrite drops them; whoever ports the job must not copy the
  DD statements forward.

#### A-POST-21 — Guards that cannot be false
- Severity: **LOW** · Class: D1 · Confidence: `●`
- What: both programs write `PERFORM UNTIL <eof-flag> = 'Y'` and then, as the
  first statement inside, `IF <eof-flag> = 'N'` — a condition the loop entry
  already guarantees (the flag is two-valued: `VALUE 'N'`, set to `'Y'` only at
  EOF). `1500-VALIDATE-TRAN`'s `ELSE CONTINUE` is likewise inert.
- Evidence: [app/cbl/CBTRN02C.cbl:202-203], [app/cbl/CBTRN02C.cbl:146],
  [app/cbl/CBTRN02C.cbl:361], [app/cbl/CBTRN01C.cbl:164-165],
  [app/cbl/CBTRN01C.cbl:146], [app/cbl/CBTRN01C.cbl:217],
  [app/cbl/CBTRN02C.cbl:374-375].
- Consequence: noise only — but it is the outer guard whose *inner* twin
  (A-POST-19) was mis-scoped, so a rewrite should flatten the structure rather than
  transliterate it.

### D3 — Stub bodies

#### A-POST-22 — A program named and commented as a poster that posts nothing
- Severity: **MEDIUM** · Class: D3 · Confidence: `●`
- What: `CBTRN01C` carries the header `Function    : Post the records from daily
  transaction file.` — the same line as the real poster — yet its PROCEDURE
  DIVISION contains no `WRITE`, no `REWRITE` and no `DELETE`; its entire
  per-record effect is a set of `DISPLAY`s, and it sets no return code. The
  posting job runs only `CBTRN02C`. In the real poster, the validation entry point
  is itself marked incomplete: `* ADD MORE VALIDATIONS HERE`, with exactly two
  checks implemented.
- Evidence: [app/cbl/CBTRN01C.cbl:1-6], [app/cbl/CBTRN01C.cbl:154-197],
  [app/cbl/CBTRN01C.cbl:168], [app/cbl/CBTRN01C.cbl:178],
  [app/cbl/CBTRN01C.cbl:181-183], [app/jcl/POSTTRAN.jcl:23],
  [app/cbl/CBTRN02C.cbl:370-378], [app/cbl/CBTRN02C.cbl:377].
- Consequence: anyone reading the inventory by name will assume two posting
  programs. Whether `CBTRN01C` is a retired first version, a dry-run utility or
  dead code is not decidable from the source — Q-01. A rewrite must resolve that
  before deciding what to port; the *validation* stub, by contrast, must be
  completed (see A-POST-25).

### D5 — Date & century handling

#### A-POST-23 — The expiry check compares two strings whose date format is declared nowhere
- Severity: **MEDIUM** · Class: D5 · Confidence: `◐` (format `○`)
- What: `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` is an alphanumeric
  comparison of a `PIC X(10)` field against the first 10 bytes of a `PIC X(26)`
  timestamp. It yields a correct chronological ordering only if both are
  `YYYY-MM-DD`; nothing in either declaration, or any comment, states the format,
  and no conversion or validation is performed. (The source typo
  `ACCT-EXPIRAION-DATE` is preserved.)
- Evidence: [app/cbl/CBTRN02C.cbl:414-420], [app/cpy/CVACT01Y.cpy:11],
  [app/cpy/CVTRA06Y.cpy:16].
- Consequence: any other layout (`MM/DD/YYYY`, `DD-MM-YY`) makes the expiry rule
  silently wrong in both directions — expired accounts accepted, live ones
  rejected. Q-03. A rewrite must type these as dates, not text.

#### A-POST-24 — Fabricated precision and no time zone in the posting timestamp
- Severity: **LOW** · Class: D5 · Confidence: `●` for the construction, `◐` for
  the `CURRENT-DATE` layout
- What: `Z-GET-DB2-FORMAT-TIMESTAMP` reassembles `FUNCTION CURRENT-DATE` into a
  26-byte DB2-shaped stamp, moving the *hundredths* field into `DB2-MIL` and
  forcing `DB2-REST` to the literal `'0000'`; `COB-REST`, which carries the
  remaining bytes of `CURRENT-DATE` (including the offset from GMT), is discarded.
  `TRAN-PROC-TS` is the machine clock at posting time, not a business date.
- Evidence: [app/cbl/CBTRN02C.cbl:692-705], [app/cbl/CBTRN02C.cbl:701],
  [app/cbl/CBTRN02C.cbl:157], [app/cbl/CBTRN02C.cbl:173],
  [app/cbl/CBTRN02C.cbl:158], [app/cbl/CBTRN02C.cbl:149],
  [app/cbl/CBTRN02C.cbl:437-438].
- Consequence: the stamp advertises microsecond precision and delivers 10 ms; the
  alternate index built over exactly that field is `NONUNIQUEKEY` for that reason
  [app/jcl/TRANIDX.jcl:25-29], so many records of a run share a key value and no
  stable ordering of postings exists. No time zone means the history cannot be
  reconciled across regions. A rewrite must record an explicit instant plus a
  business date.

### S2 — Authorization gaps

#### A-POST-25 — No account-status or card entitlement check on the money path
- Severity: **HIGH** · Class: S2 · Confidence: `●` for the absence, `◐` for the
  "checked nowhere else" claim
- What: `ACCT-ACTIVE-STATUS` is present in the very record `CBTRN02C` has just
  read and is never referenced in any statement of its PROCEDURE DIVISION;
  `ACCT-CASH-CREDIT-LIMIT` is likewise never applied, so cash advances are bounded
  by the ordinary limit; and the card file is not even opened by `CBTRN02C`, so
  card status and card expiry are never tested at all (`CBTRN01C`, which posts
  nothing, at least allocates `CARDFILE`). The only gates on posting are the
  credit-limit test and the account-expiry test.
- Evidence: [app/cpy/CVACT01Y.cpy:6], [app/cbl/CBTRN02C.cbl:121],
  [app/cbl/CBTRN02C.cbl:193-727], [app/cpy/CVACT01Y.cpy:9],
  [app/cbl/CBTRN02C.cbl:29-61], [app/cbl/CBTRN01C.cbl:46-50],
  [app/cbl/CBTRN02C.cbl:370-378]. Input entitlement data is equally untested:
  `DALYTRAN-AMT` is never range- or sign-checked and `DALYTRAN-TYPE-CD` /
  `DALYTRAN-CAT-CD` are never validated against any code table before being moved
  through and used as part of the balance key [app/cbl/CBTRN02C.cbl:426-427],
  [app/cbl/CBTRN02C.cbl:470-471].
- Why `◐` on the second half: a repo-wide grep for `ACCT-ACTIVE-STATUS` shows it
  only ever displayed, moved to a screen field or exported — no program enforces it
  as a gate — but a grep is not an anchorable span, so the claim "no sibling
  applies this check either" stays `◐`.
- Consequence: transactions post to closed, frozen or expired-card accounts, and
  an unknown transaction type silently creates a new category-balance bucket. In a
  rewrite this is the authorisation surface: account status, card status and code
  validity must gate the posting, and the decision must be recorded per rejected
  transaction.

### Adjacent to S1 — cardholder data on an output path

#### A-POST-28 — Full card number echoed unmasked to job output
- Severity: **MEDIUM** · Class: **adjacent to S1** — the catalog's security classes
  cover credentials in source (S1), authorization (S2) and injection (S3);
  plaintext cardholder data in SYSOUT belongs to none of them literally, so it is
  filed here rather than dropped. Confidence: `●`
- What: `CBTRN01C` writes the whole 350-byte daily-transaction record — which
  includes `DALYTRAN-CARD-NUM PIC X(16)` — to SYSOUT for every record, and prints
  the card number again in two further messages.
- Evidence: [app/cbl/CBTRN01C.cbl:168], [app/cbl/CBTRN01C.cbl:181-183],
  [app/cbl/CBTRN01C.cbl:236], [app/cpy/CVTRA06Y.cpy:15].
- Consequence: PANs land in job logs and spool archives, which are retained and
  read by operations staff. If `CBTRN01C` is retired (Q-01) this disappears with
  it; if it is kept, the DISPLAYs must be masked.

### `none found` in this unit

- **S1 — `none found`.** No credential anywhere in the unit's 9 packet files: a
  case-insensitive grep for password / passwd / pwd / secret / api-key / token over
  them returns nothing, and the JCL carries no `PASSWD=`. One *adjacent* finding is
  filed for visibility: A-POST-28.
- **S3 — `none found`.** The unit contains no `EXEC SQL`, no `EXEC CICS`, no
  dynamic `CALL`, no `GO TO` and no `EVALUATE`; the sole `CALL` is the literal
  `CALL 'CEE3ABD'` [app/cbl/CBTRN02C.cbl:711], [app/cbl/CBTRN01C.cbl:473]. The only
  "commands" are static IDCAMS `SYSIN` streams [app/jcl/TRANFILE.jcl:34-41],
  [app/jcl/TRANIDX.jcl:24-34] and the fixed SDSF console lines
  [app/jcl/TRANFILE.jcl:25-28]; no field from `DALYTRAN-RECORD` reaches any of
  them. *Missing input validation* on `DALYTRAN-AMT` / `DALYTRAN-TYPE-CD` /
  `DALYTRAN-CAT-CD` is real but is reported under D3/S2 (A-POST-22, A-POST-25), not
  as injection.

---

## 5. Findings — unit `authentication-and-session`

20 findings (2 Critical, 4 High, 10 Medium, 4 Low). None of them is cross-unit:
this unit shares no dataset and no program with the two batch units, and the
question of what happens *after* sign-on is carried as an explicit `○` scope
limit, not as a finding.

**This unit is ONLINE** — a CICS pseudo-conversational BMS transaction (`CC00`),
not batch. Every `none found` below is a claim made by reading the 9 packet files
and is scoped to them; it is never a statement about the wider codebase.

### S1 — Plaintext secrets

#### A-AUTH-01 — Passwords stored and compared in clear text
- Severity: **CRITICAL** · Class: S1 plaintext secrets · Confidence: `●`
- Location: [app/cpy/CSUSR01Y.cpy:17-23], [app/cbl/COSGN00C.cbl:211-219],
  [app/cbl/COSGN00C.cbl:223]
- What: the security record holds the password as `05 SEC-USR-PWD PIC X(08)`
  beside the user id, in the clear [app/cpy/CSUSR01Y.cpy:21]. The whole 80-byte
  record is read into working storage [app/cbl/COSGN00C.cbl:211-219] and the
  credential decision is one COBOL equality on the raw bytes,
  `IF SEC-USR-PWD = WS-USER-PWD` [app/cbl/COSGN00C.cbl:223]. There is no hash, no
  salt, no one-way transform, and no external security manager call anywhere in
  the program [app/cbl/COSGN00C.cbl:72-257].
- Consequence for the rewrite: anyone able to read the USRSEC dataset holds every
  password; the comparison is also a non-constant-time byte compare. The rewrite
  must store a salted one-way hash and must not carry the existing values across —
  they have to be reset, not migrated.

#### A-AUTH-02 — Entire user population seeded with clear-text passwords in a source-controlled JCL member
- Severity: **CRITICAL** · Class: S1 plaintext secrets · Confidence: `●`
- Location: [app/jcl/DUSRSECJ.jcl:34-45], [app/jcl/DUSRSECJ.jcl:80-88]
- What: `STEP01` feeds `IEBGENER` from in-stream data containing ten complete
  security records, password included, for five `ADMIN00n` accounts and five
  `USER000n` accounts [app/jcl/DUSRSECJ.jcl:35-44]; `STEP03` REPROs that file into
  the VSAM KSDS the online sign-on reads [app/jcl/DUSRSECJ.jcl:80-88]. The
  credentials are therefore in the source tree, in job output, and in the
  intermediate PS dataset `AWS.M2.CARDDEMO.USRSEC.PS` [app/jcl/DUSRSECJ.jcl:25] as
  well as in the KSDS. The grep seed did not flag these lines (positional data, no
  `password=` token); they were found by reading.
- Consequence for the rewrite: seeding must move out of the job stream to a
  provisioning step that sets credentials out of band; any account whose password
  appears in this member is compromised for the life of the repository history.
  Q-01 asks whether this list is demo data or the real population — until
  answered, treat it as real.

#### A-AUTH-03 — Submitted clear-text password is re-transmitted to the terminal on every failed attempt
- Severity: **HIGH** · Class: S1 plaintext secrets (nearest class: a credential
  leaving the process in clear on an output path) · Confidence: `●` for the
  storage overlay and the `SEND`, `◐` for what the device does with it
- Location: [app/cpy-bms/COSGN00.CPY:85], [app/cpy-bms/COSGN00.CPY:78],
  [app/cpy-bms/COSGN00.CPY:146], [app/cbl/COSGN00C.cbl:151-157],
  [app/bms/COSGN00.bms:175-180]
- What: the symbolic map declares `01 COSGN0AO REDEFINES COSGN0AI`
  [app/cpy-bms/COSGN00.CPY:85] and the per-field prologue is 7 bytes on both views
  (`L`+`F`+`FILLER X(4)` against `FILLER X(3)`+`C`+`P`+`H`+`V`), so `PASSWDO`
  [app/cpy-bms/COSGN00.CPY:146] occupies exactly the bytes the `RECEIVE` fills as
  `PASSWDI` [app/cpy-bms/COSGN00.CPY:78]. `SEND-SIGNON-SCREEN` issues
  `SEND MAP … FROM(COSGN0AO) ERASE CURSOR` with **no `MAPONLY` and no `DATAONLY`**
  [app/cbl/COSGN00C.cbl:151-157], and nothing clears the area on a re-entry —
  `MOVE LOW-VALUES TO COSGN0AO` runs only when `EIBCALEN = 0`
  [app/cbl/COSGN00C.cbl:80-81]. The five resend sites reached **after** the
  `RECEIVE` [app/cbl/COSGN00C.cbl:122], [app/cbl/COSGN00C.cbl:127],
  [app/cbl/COSGN00C.cbl:245], [app/cbl/COSGN00C.cbl:251],
  [app/cbl/COSGN00C.cbl:256] therefore write the just-submitted password back into
  the outbound data stream. The field is `DRK` (non-display)
  [app/bms/COSGN00.bms:175], so it is not *visible*; "not displayed" and "not
  transmitted" are different properties and only the first holds. No statement in
  the program expresses this intent — it is a side effect of the copybook
  redefine. This **corrects** an earlier `●` claim that the password never leaves
  the program.
- Consequence for the rewrite: the password must be explicitly cleared from the
  output area before any error resend (or the resend must use `DATAONLY` over a
  scrubbed area). A rewrite that reproduces the map layout literally will reproduce
  the leak. The user id travels the same way [app/cpy-bms/COSGN00.CPY:140], which
  is also how a retry arrives pre-filled — that part is probably wanted and must be
  re-decided explicitly (Q-25, Q-26).

### S2 — Authorization gaps

#### A-AUTH-04 — Role decision tests only for `'A'`; every other value silently grants regular-user access
- Severity: **HIGH** · Class: S2 authorization gaps · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:227-240], [app/cpy/COCOM01Y.cpy:26-28]
- What: after a successful compare the raw record byte is copied forward,
  `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` [app/cbl/COSGN00C.cbl:227], and the
  branch is `IF CDEMO-USRTYP-ADMIN … ELSE … END-IF`
  [app/cbl/COSGN00C.cbl:230-240]. Only `'A'` is tested [app/cpy/COCOM01Y.cpy:27].
  The declared companion condition-name `88 CDEMO-USRTYP-USER VALUE 'U'`
  [app/cpy/COCOM01Y.cpy:28] is never tested anywhere in the unit, so a record whose
  type byte is a space, low-values, or an unknown code is not rejected — it falls
  into the `ELSE` and is handed `COMEN01C` with a valid session
  [app/cbl/COSGN00C.cbl:236-239]. There is no validation of `SEC-USR-TYPE` at any
  point.
- Consequence for the rewrite: role must be validated against a closed set, with
  an explicit deny for anything unrecognised. A blank or corrupted type byte in the
  user file is currently an authenticated regular user, not an error. Q-11 and Q-12
  ask for the real role domain and the intended behaviour on an unexpected value.

#### A-AUTH-05 — No attempt counter, lockout, back-off or audit of sign-on
- Severity: **HIGH** · Class: S2 authorization gaps (missing control on the
  authentication action) · Confidence: `●`, **scoped to this program and this
  record layout**
- Location: [app/cbl/COSGN00C.cbl:72-257], [app/cpy/CSUSR01Y.cpy:17-23],
  [app/cbl/COSGN00C.cbl:98-102]
- What: the program was read end to end. It contains no counter field
  [app/cbl/COSGN00C.cbl:35-46], no `EXEC CICS WRITEQ`, no `EXEC CICS DELAY`, no
  journal write and no update of the security record — the only file command is a
  `READ` with no `UPDATE` option [app/cbl/COSGN00C.cbl:211-219], and the full
  command inventory is ten `EXEC CICS` verbs, none of which writes anything
  [app/cbl/COSGN00C.cbl:98-239]. The record layout has no attempt-count, no lockout
  flag and no last-sign-on field; the tail is an unused
  `05 SEC-USR-FILLER PIC X(23)` [app/cpy/CSUSR01Y.cpy:23]. Each failure simply
  re-sends the map and re-arms `CC00` [app/cbl/COSGN00C.cbl:98-102], so failed
  attempts leave no trace and are not slowed.
  **Scope**: this says nothing about region-level or external logging outside the 9
  files — that is `○` and is Q-06.
- Consequence for the rewrite: attempt throttling, lockout and an audit record of
  both successful and failed sign-ons have to be designed in; there is no existing
  behaviour to preserve, and the 23-byte filler is the only spare room in the
  current record. Q-05 and Q-06 carry the policy questions.

#### A-AUTH-06 — Authorisation carried forward as plain commarea data, decided once
- Severity: **MEDIUM** · Class: S2 authorization gaps · Confidence: `●` for the
  mechanism, `○` for what downstream programs do with it
- Location: [app/cpy/COCOM01Y.cpy:19-31], [app/cbl/COSGN00C.cbl:224-239]
- What: the entire session identity is five fields of a plain commarea —
  `CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE`,
  `CDEMO-PGM-CONTEXT` [app/cpy/COCOM01Y.cpy:20-31] — set once at sign-on
  [app/cbl/COSGN00C.cbl:224-228] and passed by value on `XCTL`
  [app/cbl/COSGN00C.cbl:231-239]. There is no session identifier, no timestamp, no
  expiry, no signature or checksum over the block, and the role is a single
  unsigned byte. Whether any later screen re-validates the identity, or whether
  another program can `LINK`/`XCTL` into or past `COSGN00C`, **cannot be determined
  from the 9 files in this packet** (`○`, Q-13, Q-14).
- Consequence for the rewrite: the session must become a server-side construct with
  an identifier, an expiry and a re-checked role, rather than a mutable data block
  handed from program to program. Note the mitigating fact recorded under
  A-AUTH-15: `COSGN00C` itself never reads the inbound commarea, so no identity can
  be injected *into* the sign-on program.

#### A-AUTH-07 — Failure messages distinguish an unknown user from a wrong password
- Severity: **MEDIUM** · Class: S2 authorization gaps (pre-authentication
  information disclosure) · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:242-243], [app/cbl/COSGN00C.cbl:249]
- What: a record-not-found response yields `'User not found. Try again ...'`
  [app/cbl/COSGN00C.cbl:249] while a found record with a non-matching password
  yields `'Wrong Password. Try again ...'` [app/cbl/COSGN00C.cbl:242-243]. The two
  outcomes are distinguishable from the screen alone, so the sign-on screen answers
  the question "does this user id exist?" to an unauthenticated caller. Combined
  with A-AUTH-05 (no throttling) the answer is available repeatedly.
- Consequence for the rewrite: use one indistinguishable failure message unless the
  business explicitly wants the current behaviour (Q-04). Both messages must be
  preserved in the spec as observable current behaviour.

#### A-AUTH-20 — Region identity rendered on the unauthenticated sign-on screen
- Severity: **LOW** · Class: S2 authorization gaps (pre-authentication information
  disclosure; nearest class) · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:198-204], [app/bms/COSGN00.bms:80-93]
- What: `POPULATE-HEADER-INFO` writes the CICS `APPLID` and `SYSID` straight into
  the map output fields [app/cbl/COSGN00C.cbl:198-204], which the map renders at
  row 3 [app/bms/COSGN00.bms:80-93]. `POPULATE-HEADER-INFO` runs on every send,
  including the very first screen [app/cbl/COSGN00C.cbl:147],
  [app/cbl/COSGN00C.cbl:83], so the region and system identifiers, along with the
  transaction and program names [app/cbl/COSGN00C.cbl:183-184], are disclosed
  before anyone has signed on.
- Consequence for the rewrite: decide deliberately what the pre-authentication
  screen reveals (Q-16); today it is region topology.

### S3 — Injection & unvalidated input

#### A-AUTH-08 — Credentials upper-cased before comparison; no other validation of either field
- Severity: **MEDIUM** · Class: S3 injection & unvalidated input (the "missing
  length/format validation before use in a decision" half; there is no SQL or
  command construction in this unit) · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:132-136], [app/cbl/COSGN00C.cbl:117-130],
  [app/cbl/COSGN00C.cbl:223], [app/cbl/COSGN00C.cbl:211-219]
- What: both fields are folded with `MOVE FUNCTION UPPER-CASE(…) TO …`
  [app/cbl/COSGN00C.cbl:132-136] before the user id is used as the VSAM key
  [app/cbl/COSGN00C.cbl:215] and the password is compared
  [app/cbl/COSGN00C.cbl:223]. The only validation applied to either field is a
  `SPACES OR LOW-VALUES` presence test [app/cbl/COSGN00C.cbl:117-130] — no
  character-set check, no format check, no rejection of embedded blanks or control
  bytes. Consequences: passwords are effectively case-insensitive, so the effective
  alphabet is reduced, and any stored password containing a lower-case letter is
  **permanently unmatchable**; the same folding silently makes user ids
  case-insensitive. Raw screen input also reaches `CDEMO-USER-ID` before any
  verification [app/cbl/COSGN00C.cbl:132-134] — the session identity field is
  populated from unvalidated input and is only later made meaningful by a
  successful read.
- Consequence for the rewrite: decide case sensitivity explicitly (Q-07) and
  validate both fields against an allowed character set before they are used as a
  key or in a comparison; do not populate the identity field before the credential
  check succeeds.

### D7 — Silent fallbacks

#### A-AUTH-09 — `RECEIVE` captures `RESP`/`RESP2` and never tests them
- Severity: **HIGH** · Class: D7 silent fallbacks · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:110-117], [app/cbl/COSGN00C.cbl:43-44]
- What: `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP(WS-RESP-CD)
  RESP2(WS-REAS-CD)` [app/cbl/COSGN00C.cbl:110-115] is followed immediately by an
  `EVALUATE TRUE` on **field content**, not on the response
  [app/cbl/COSGN00C.cbl:117]. `WS-RESP-CD` is not read again until the unrelated
  `EVALUATE WS-RESP-CD` after the file read [app/cbl/COSGN00C.cbl:221], where it
  holds the READ's response, not the RECEIVE's. Specifying `RESP` suppresses the
  abend, so a `MAPFAIL`, an `INVREQ` or any other non-zero condition is swallowed
  and the program proceeds to evaluate whatever the map area happens to contain.
- Consequence for the rewrite: the input-acquisition failure mode is currently
  indistinguishable from "user typed nothing". Every terminal-input error must be
  classified and reported explicitly.

#### A-AUTH-10 — `WHEN OTHER` on the file response collapses every error into one message and discards `RESP2`
- Severity: **MEDIUM** · Class: D7 silent fallbacks · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:252-257], [app/cbl/COSGN00C.cbl:211-219],
  [app/cbl/COSGN00C.cbl:44]
- What: the response of the security-file `READ` is evaluated as `WHEN 0` /
  `WHEN 13` / `WHEN OTHER` [app/cbl/COSGN00C.cbl:221-257]. Everything that is not
  "ok" and not "not found" — file not open, file disabled, I/O error, length error,
  not authorised — becomes the single message `'Unable to verify the User ...'`
  [app/cbl/COSGN00C.cbl:254]. `WS-REAS-CD` is populated by `RESP2`
  [app/cbl/COSGN00C.cbl:218] and is **never read anywhere in the program**, so the
  one piece of diagnostic detail CICS returns is captured and thrown away. The
  literals `0` and `13` are used instead of `DFHRESP(NORMAL)` / `DFHRESP(NOTFND)`.
- Consequence for the rewrite: an operational outage of the user file is presented
  to the operator as an ordinary credential problem and leaves no diagnostic
  anywhere. Distinguish availability failures from credential failures and surface
  `RESP2`. Q-20 asks what should happen when the file cannot be reached.

#### A-AUTH-11 — Eight of the ten `EXEC CICS` commands carry no response check at all
- Severity: **MEDIUM** · Class: D7 silent fallbacks (ignored return codes) ·
  Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:98-102], [app/cbl/COSGN00C.cbl:151-157],
  [app/cbl/COSGN00C.cbl:164-172], [app/cbl/COSGN00C.cbl:198-204],
  [app/cbl/COSGN00C.cbl:231-239]
- What: the unit issues ten `EXEC CICS` commands; only the `READ`
  [app/cbl/COSGN00C.cbl:211-219] is genuinely handled. Without `RESP` are: both
  `RETURN`s [app/cbl/COSGN00C.cbl:98-102], [app/cbl/COSGN00C.cbl:171-172], the
  `SEND MAP` [app/cbl/COSGN00C.cbl:151-157], the `SEND TEXT`
  [app/cbl/COSGN00C.cbl:164-169], both `ASSIGN`s [app/cbl/COSGN00C.cbl:198-204]
  and — most consequentially — **both `XCTL`s** [app/cbl/COSGN00C.cbl:231-234],
  [app/cbl/COSGN00C.cbl:236-239]. A `PGMIDERR` on either `XCTL` (target not
  installed or disabled) abends the transaction at the exact moment authentication
  has just succeeded, with no handled path and no message. The ninth command is
  A-AUTH-09.
- Consequence for the rewrite: every inter-program transfer and every terminal
  write needs a handled failure path; today the success path of sign-on ends in an
  unguarded transfer.

#### A-AUTH-12 — No step of the security-file job is conditioned on the previous step's return code
- Severity: **MEDIUM** · Class: D7 silent fallbacks (ignored return codes, JCL
  instantiation) · Confidence: `●`
- Location: [app/jcl/DUSRSECJ.jcl:23-88], [app/jcl/DUSRSECJ.jcl:58-74],
  [app/jcl/DUSRSECJ.jcl:80-88]
- What: `DUSRSECJ` runs `PREDEL` (IEFBR14 delete), `STEP01` (IEBGENER build of the
  PS file), `STEP02` (IDCAMS delete/define of the KSDS) and `STEP03` (IDCAMS REPRO
  into it) with **no `COND=`, no `IF/THEN/ELSE` and no `RC` test** anywhere
  [app/jcl/DUSRSECJ.jcl:23-88]. `STEP02` additionally forces `SET MAXCC = 0` after
  the `DELETE` [app/jcl/DUSRSECJ.jcl:62-63], which is the normal idiom for a first
  run but also masks a genuine delete failure. `STEP03` therefore REPROs even if
  the `DEFINE` failed, and `STEP01` rebuilds the PS file even if the pre-delete
  failed.
- Consequence for the rewrite: the provisioning pipeline can leave the security
  file half-built while reporting success. Every step must be gated on its
  predecessor, and the job must fail loudly rather than continue.

### D1 — Unreachable / dead paths

#### A-AUTH-13 — The "Please enter Password ..." branch cannot be reached by pressing ENTER on a map this program sent
- Severity: **MEDIUM** · Class: D1 unreachable / dead paths · Confidence: `◐`
- Location: [app/bms/COSGN00.bms:175-180], [app/cbl/COSGN00C.cbl:123-127]
- What: the `PASSWD` field is defined `ATTRB=(DRK,FSET,UNPROT)` with
  `INITIAL='________'` [app/bms/COSGN00.bms:175-180]. `FSET` pre-sets the
  modified-data tag and `INITIAL` gives the field eight underscores of content, so
  a map sent by `SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:151-157] comes back on
  `RECEIVE` with `PASSWDI = '________'` even when the operator typed nothing. The
  guard `WHEN PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES`
  [app/cbl/COSGN00C.cbl:123-127] is therefore not taken on that path; the
  underscores are upper-cased into `WS-USER-PWD` [app/cbl/COSGN00C.cbl:135-136] and
  compared as if they were a password [app/cbl/COSGN00C.cbl:223], so the operator
  gets `'Wrong Password'` or `'User not found'` instead of the intended prompt. `◐`
  rather than `●` because the branch remains reachable if the operator explicitly
  clears the field (erase-EOF), which returns it empty with the MDT on. Contrast
  `USERID` [app/bms/COSGN00.bms:156-160], which carries `FSET` but **no** `INITIAL`,
  so its equivalent guard [app/cbl/COSGN00C.cbl:118-122] does work.
- Consequence for the rewrite: the asymmetry between the two presence checks is not
  intentional design; specify one explicit "password required" behaviour and do not
  prefill the field. Q-09 and Q-10 carry this to the expert.

#### A-AUTH-19 — `SEND-PLAIN-TEXT` exits the program from inside a `PERFORM`
- Severity: **LOW** · Class: D1 unreachable / dead paths · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:162-172], [app/cbl/COSGN00C.cbl:88-102]
- What: the F3 path performs `SEND-PLAIN-TEXT` [app/cbl/COSGN00C.cbl:88-90], whose
  body ends with a bare `EXEC CICS RETURN` [app/cbl/COSGN00C.cbl:171-172]. Control
  therefore never comes back to `MAIN-PARA`, and the remainder of that paragraph —
  including the `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)`
  [app/cbl/COSGN00C.cbl:98-102] that re-arms the pseudo-conversation — is
  unreachable on that path. This is the intended "exit the application" behaviour
  (the transaction ends and `CC00` is not re-armed), but it is expressed as an
  abandoned `PERFORM` stack rather than as a structured exit, and the `PERFORM`ed
  paragraph is the only one in the program that can terminate the task.
- Consequence for the rewrite: make the exit path explicit; a mechanical
  translation that turns `PERFORM` into a function call will return to the caller
  and re-arm the transaction, changing behaviour.

### D4 — Hardcoded limits

#### A-AUTH-14 — Hard 8-character credential ceiling, and an 8-underscore prefill that makes shorter passwords unusable
- Severity: **MEDIUM** · Class: D4 hardcoded limits · Confidence: `●` for the
  limits, `◐` for the short-password consequence
- Location: [app/bms/COSGN00.bms:156-160], [app/bms/COSGN00.bms:175-180],
  [app/cbl/COSGN00C.cbl:45-46], [app/cpy/CSUSR01Y.cpy:18-21],
  [app/jcl/DUSRSECJ.jcl:64-66]
- What: the 8-character limit on both user id and password is hardcoded
  independently in four places — the BMS fields `LENGTH=8`
  [app/bms/COSGN00.bms:159], [app/bms/COSGN00.bms:178] (with the on-screen literal
  `'(8 Char)'` [app/bms/COSGN00.bms:169], [app/bms/COSGN00.bms:189]), the
  working-storage fields `WS-USER-ID`/`WS-USER-PWD PIC X(08)`
  [app/cbl/COSGN00C.cbl:45-46], the record fields `SEC-USR-ID`/`SEC-USR-PWD
  PIC X(08)` [app/cpy/CSUSR01Y.cpy:18-21], and the VSAM definition `KEYS(8,0)` /
  `RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:64-66]. Changing the limit means
  changing all four plus reloading the cluster. Combined with A-AUTH-13, a stored
  password **shorter** than 8 characters cannot be authenticated from a fresh map:
  the field arrives holding `'________'` and typing three characters leaves
  `'ABC_____'`, which fails the full 8-byte equality [app/cbl/COSGN00C.cbl:223].
  This is latent only because every seeded password is exactly 8 characters
  [app/jcl/DUSRSECJ.jcl:35-44]. Capacity is also bounded by `TRACKS(45,15)`
  [app/jcl/DUSRSECJ.jcl:69].
- Consequence for the rewrite: the credential length must become a single
  configured policy, not four literals, and a rewrite that keeps the 8-byte fields
  inherits a password-strength ceiling. Q-08 asks whether 8 characters is a
  business rule or an artefact of the 3270 layout.

### D8 — Dead or contradictory logic

#### A-AUTH-15 — The inbound commarea is never read, and the outbound one is built from partly uninitialised storage
- Severity: **MEDIUM** · Class: D8 dead or contradictory logic · Confidence: `●`
  for the code facts, `◐` for the downstream consequence
- Location: [app/cbl/COSGN00C.cbl:64-67], [app/cbl/COSGN00C.cbl:80-102],
  [app/cbl/COSGN00C.cbl:224-228], [app/cpy/COCOM01Y.cpy:32-44]
- What: the linkage section declares
  `05 LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`
  [app/cbl/COSGN00C.cbl:66-67] and **`LK-COMMAREA` and `DFHCOMMAREA` are never
  referenced anywhere in the procedure division** — only `EIBCALEN` is, as a
  first-entry flag [app/cbl/COSGN00C.cbl:80]. The commarea the program returns or
  passes on is the working-storage `CARDDEMO-COMMAREA`
  [app/cbl/COSGN00C.cbl:100-101], [app/cbl/COSGN00C.cbl:233],
  [app/cbl/COSGN00C.cbl:238], of which only the general-info group is ever assigned
  [app/cbl/COSGN00C.cbl:224-228]; the customer, account, card and more-info groups
  [app/cpy/COCOM01Y.cpy:32-44] are never initialised and carry no `VALUE` clause,
  yet three of them are numeric `DISPLAY` fields — `CDEMO-CUST-ID PIC 9(09)`,
  `CDEMO-ACCT-ID PIC 9(11)`, `CDEMO-CARD-NUM PIC 9(16)`. A downstream program
  performing arithmetic or a numeric test on them can take a data exception (`◐` —
  the consumers are outside this packet). The same holds for the commarea returned
  on every error path [app/cbl/COSGN00C.cbl:98-102]. **Mitigating side**: because
  the inbound commarea is ignored, a forged commarea cannot carry an identity into
  the sign-on program — only its length is observed.
- Consequence for the rewrite: the session structure must be explicitly initialised
  before it is handed on, and the unused linkage declaration should not be carried
  forward as if it were an interface.

#### A-AUTH-16 — Dead stores, dead declarations and one inconsistent error branch
- Severity: **LOW** · Class: D8 dead or contradictory logic · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:92], [app/cbl/COSGN00C.cbl:138],
  [app/cbl/COSGN00C.cbl:248], [app/cbl/COSGN00C.cbl:253],
  [app/cbl/COSGN00C.cbl:77-81], [app/cbl/COSGN00C.cbl:241-246],
  [app/cpy/COCOM01Y.cpy:29-31], [app/cpy/CSUSR01Y.cpy:19-23],
  [app/cpy/COTTL01Y.cpy:20-24]
- What, one group of small facts that all point the same way:
  - `WS-ERR-FLG` is written in six places [app/cbl/COSGN00C.cbl:75],
    [app/cbl/COSGN00C.cbl:92], [app/cbl/COSGN00C.cbl:119],
    [app/cbl/COSGN00C.cbl:124], [app/cbl/COSGN00C.cbl:248],
    [app/cbl/COSGN00C.cbl:253] but read in exactly **one**
    [app/cbl/COSGN00C.cbl:138]. The writes at [app/cbl/COSGN00C.cbl:92]
    (invalid-key path, which returns immediately) and at
    [app/cbl/COSGN00C.cbl:248] and [app/cbl/COSGN00C.cbl:253] (inside
    `READ-USER-SEC-FILE`, which is performed *after* the only test) are dead
    stores — they can never influence anything.
  - The wrong-password branch [app/cbl/COSGN00C.cbl:241-246] is the **only** error
    branch that does not set the flag, the mirror inconsistency of the same defect.
    Inert today; load-bearing the moment anyone reads the flag later.
  - `MOVE SPACES TO … ERRMSGO OF COSGN0AO` [app/cbl/COSGN00C.cbl:77-78] is
    overwritten three statements later by `MOVE LOW-VALUES TO COSGN0AO`
    [app/cbl/COSGN00C.cbl:81] on the first-entry path.
  - `CDEMO-PGM-CONTEXT` has level-88s `CDEMO-PGM-ENTER`/`CDEMO-PGM-REENTER`
    [app/cpy/COCOM01Y.cpy:29-31] that are never tested; the field is set with
    `MOVE ZEROS` rather than `SET … TO TRUE` [app/cbl/COSGN00C.cbl:228], and first
    entry is detected by `EIBCALEN` instead [app/cbl/COSGN00C.cbl:80].
  - `SEC-USR-FNAME`, `SEC-USR-LNAME` and `SEC-USR-FILLER`
    [app/cpy/CSUSR01Y.cpy:19-23] are read into storage and never referenced (Q-23).
  - `CCDA-THANK-YOU` [app/cpy/COTTL01Y.cpy:23-24] is declared and never used while
    the program uses the near-duplicate `CCDA-MSG-THANK-YOU`
    [app/cpy/CSMSG01Y.cpy:18-19], [app/cbl/COSGN00C.cbl:89]; `CCDA-TITLE02` carries
    a commented-out alternative value directly above the live one
    [app/cpy/COTTL01Y.cpy:20-22].
- Consequence for the rewrite: none of these changes behaviour today, but each one
  is a trap for a translator that assumes a written flag is read. Drop them
  deliberately rather than transliterate them.

### D9 — Resource leaks / unclosed handles

#### A-AUTH-17 — The setup job deletes and redefines the security KSDS with no close/reopen of the online file
- Severity: **MEDIUM** · Class: D9 resource leaks / unclosed handles (nearest
  class: the lifecycle of a shared dataset handle held open across a destructive
  redefine) · Confidence: `◐`
- Location: [app/jcl/DUSRSECJ.jcl:58-88], [app/cbl/COSGN00C.cbl:39],
  [app/cbl/COSGN00C.cbl:211-219]
- What: `STEP02` deletes and redefines `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` and
  `STEP03` REPROs into it [app/jcl/DUSRSECJ.jcl:58-88]. The online program reads
  the same file by its CICS name `'USRSEC  '` [app/cbl/COSGN00C.cbl:39],
  [app/cbl/COSGN00C.cbl:212], which the region holds allocated and open. **No step
  of the job closes the CICS file beforehand or reopens it afterwards**, and no
  step serialises against the region — there is no `CEMT SET FILE(USRSEC) CLOSED`
  equivalent and no enqueue anywhere in the job. `◐` because the effect depends on
  the region's file definition and on whether an operator closes the file manually,
  which the 9 files cannot show (Q-19).
- Consequence for the rewrite: user provisioning and the online authentication path
  currently share one dataset with no coordination protocol. Whatever replaces the
  file needs an explicit concurrency contract between the provisioning path and the
  sign-on path.

### D5 — Date & century handling

#### A-AUTH-18 — Two-digit year on the screen header
- Severity: **LOW** · Class: D5 date & century handling · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:186-190], [app/cpy/CSDAT01Y.cpy:30-35],
  [app/bms/COSGN00.bms:47-51]
- What: `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`
  [app/cbl/COSGN00C.cbl:179] fills a 4-digit `WS-CURDATE-YEAR PIC 9(04)`
  [app/cpy/CSDAT01Y.cpy:20], and the header then truncates it by reference
  modification: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY`
  [app/cbl/COSGN00C.cbl:188] into the `mm/dd/yy` group [app/cpy/CSDAT01Y.cpy:30-35],
  sent to `CURDATEO` [app/cbl/COSGN00C.cbl:190] whose map field is 8 bytes with
  `INITIAL='mm/dd/yy'` [app/bms/COSGN00.bms:47-51]. **Display only** — no date
  arithmetic, no comparison and no storage of the truncated value occurs anywhere
  in the unit, so there is no century-window defect behind it; the 4-digit source
  remains available in `WS-CURDATE-YEAR`.
- Consequence for the rewrite: a presentation choice to confirm (Q-22), not a
  computation to fix. Keep the 4-digit value internally.

### `none found` in this unit, and the scope limits carried honestly

- **D2 — `none found`.** `●` `COSGN00C` performs exactly one file operation, a
  keyed `EXEC CICS READ` with no `UPDATE` option [app/cbl/COSGN00C.cbl:211-219];
  there is no `REWRITE`, `WRITE` or `DELETE`, no counter field in working storage
  [app/cbl/COSGN00C.cbl:35-46], and no generated id — `CDEMO-USER-ID` is copied
  from screen input, not allocated [app/cbl/COSGN00C.cbl:132-134].
- **D3 — `none found`.** `●` The program has six paragraphs
  [app/cbl/COSGN00C.cbl:73], [app/cbl/COSGN00C.cbl:108],
  [app/cbl/COSGN00C.cbl:145], [app/cbl/COSGN00C.cbl:162],
  [app/cbl/COSGN00C.cbl:177], [app/cbl/COSGN00C.cbl:209]; each was read end to end
  and each performs the work its name promises. Nothing named for verification,
  audit or notification exists at all — which is reported as absence of a control
  under S2 (A-AUTH-05), not as a stub.
- **D6 — `none found`.** `●` There is no iteration of any kind in the unit: no
  `PERFORM UNTIL`, no `PERFORM VARYING`, no `PERFORM n TIMES`, no
  `STARTBR`/`READNEXT`/`ENDBR`, no `AT END`, no `SEARCH`, no `GO TO`. All eleven
  `PERFORM` statements are simple paragraph calls [app/cbl/COSGN00C.cbl:83],
  [app/cbl/COSGN00C.cbl:87], [app/cbl/COSGN00C.cbl:90],
  [app/cbl/COSGN00C.cbl:94], [app/cbl/COSGN00C.cbl:122],
  [app/cbl/COSGN00C.cbl:127], [app/cbl/COSGN00C.cbl:139],
  [app/cbl/COSGN00C.cbl:147], [app/cbl/COSGN00C.cbl:245],
  [app/cbl/COSGN00C.cbl:251], [app/cbl/COSGN00C.cbl:256]. With no loop and no
  aggregation there is no control break and no tail to lose. The JCL runs three
  unconditional steps with no iteration [app/jcl/DUSRSECJ.jcl:23-88].
- **`○` Scope limits (not findings).** Whether any later screen re-validates
  identity, and whether another program can `LINK`/`XCTL` into or past `COSGN00C`,
  **cannot be established from these 9 files** — the packet contains no caller of
  `COSGN00C` and neither `COADM01C` nor `COMEN01C` [app/cbl/COSGN00C.cbl:231-239]
  is in scope (Q-13, Q-14). S3's SQL instantiation is not applicable: the unit
  contains no SQL, no `EXEC SQL`, and no dynamically built command string.

---

## 6. Per-class coverage — whole phase

Catalog `anomaly-checklist.md` (catalog_version 1). **Every class carries a
verdict**: finding ids, or an explicit `none found` made by reading. A class is
`scanned` when the deterministic scanner could seed candidates for it, and
`manual` (D1, D6, D8, S2) when it cannot — "the flush never runs" and "this action
has no check" are defined by absence, and no grep finds them. The `manual` classes
therefore carry **zero candidates by construction**; their findings came entirely
from reading.

Candidate columns count only the **91 unit candidates** carrying one of the three
excavated unit names (the ledger holds 1 355 candidates in total, the rest
belonging to unexcavated units or to `_unassigned`).

| Class | Title | Mode | Instantiation(s) used across the three units | Cand. | Judged | Deferred | **VERDICT** |
|---|---|---|---|---|---|---|---|
| **D1** | Unreachable / dead paths | `manual` (0 candidates by construction) | `IF`/`ELSE` guarded by a condition the `PERFORM UNTIL` already decided; files opened with no `READ` verb; BMS `FSET`+`INITIAL` pre-set MDT making a validation branch unenterable; `EXEC CICS RETURN` inside a `PERFORM` | 0 | — | 0 | **A-INT-01, A-POST-20, A-POST-21, A-AUTH-13, A-AUTH-19** (5, all found by reading) |
| **D2** | Non-atomic counters & IDs | `scanned` + graph | read-add-`REWRITE` on a VSAM KSDS under `DISP=SHR`; id minted from an in-memory `PIC 9(06)` counter + JCL PARM; key uniqueness never asserted before `WRITE` | 0 | 0 | 0 | **A-INT-02, A-INT-03, A-INT-29 / A-POST-31, A-POST-04, A-POST-05** (6 ids) · `none found` in `authentication-and-session` (`●`, one keyed `READ`, no counter, no generated id) |
| **D3** | Stub bodies | `scanned` | paragraph whose body is a comment + `EXIT.`; program whose name and header comment promise work and whose body persists nothing; `* ADD MORE VALIDATIONS HERE` | 0 | 0 | 0 | **A-INT-04, A-POST-22** · `none found` in `authentication-and-session` (`●`, six paragraphs read end to end) |
| **D4** | Hardcoded limits | `scanned` | bare numeric literals on the money path; `PIC` widths bounding an amount or a counter; `OCCURS n`; BMS `LENGTH=`; IDCAMS `LIMIT`/`CYLINDERS`/`LRECL`/`KEYS`/`RECORDSIZE` | 57 | 57 | 0 | **A-INT-05, A-INT-06, A-INT-07, A-INT-08, A-INT-28, A-POST-11, A-POST-12, A-POST-13, A-AUTH-14** (9) — **0 confirmed as the scanner stated them**; all 57 candidates dismissed as record-layout declarations, every finding found by reading |
| **D5** | Date & century handling | `scanned` | date-as-`X(10)`-string from a JCL PARM; `FUNCTION CURRENT-DATE` reassembly; missing effective-dating; dates compared as `PIC X` strings; fabricated timestamp precision; reference modification on a 4-digit year | 12 | 12 | 0 | **A-INT-09, A-INT-10, A-INT-11, A-POST-23, A-POST-24, A-AUTH-18** (6); 8 candidates dismissed (the pattern fired on the substring `YYYY`), 4 confirmed and folded into A-AUTH-18 |
| **D6** | Loop-tail / last-record loss | `manual` (0 candidates by construction) | control break without an EOF flush; what executes on the EOF iteration of a `PERFORM UNTIL` + `READ … AT END`; browse tail | 0 | — | 0 | **A-INT-12 (Critical), A-POST-19** · `none found` in `authentication-and-session` (`●`, the unit contains no iteration of any kind) |
| **D7** | Silent fallbacks | `scanned` | `INVALID KEY` that only `DISPLAY`s; tolerated file status `'23'`; `WHEN OTHER`; FILE STATUS never tested; `EXEC CICS` without `RESP`; JCL step with no `COND=`; `SET MAXCC = 0` | 3 | 3 | 0 | **A-INT-13, A-INT-14, A-INT-15, A-INT-16, A-INT-17, A-POST-06 (Critical), A-POST-14, A-POST-15, A-POST-16, A-POST-17, A-POST-18, A-AUTH-09, A-AUTH-10, A-AUTH-11, A-AUTH-12** (15); 1 candidate confirmed into A-AUTH-10, 2 dismissed |
| **D8** | Dead or contradictory logic | `manual` (0 candidates by construction) | dead stores; counters/status fields set but never read; duplicate data-names; a second write to a verdict field overwriting the first; diagnostics naming another file; unused level-88s; records written with bytes no statement defines | 0 | — | 0 | **A-INT-18, A-INT-20, A-INT-21, A-INT-22, A-INT-23, A-INT-24, A-INT-30, A-POST-07, A-POST-08, A-POST-09, A-POST-10, A-POST-26, A-POST-27, A-POST-29, A-POST-30, A-AUTH-15, A-AUTH-16** (17) + A-INT-19 filed here secondarily |
| **D9** | Resource leaks / unclosed handles | `scanned` + graph | `OPEN` with no matching `CLOSE` on the abend path; destructive `OPEN` mode; DD disposition on abnormal end; a shared dataset handle held open across a destructive redefine | 17 | 17 | 0 | **A-INT-25, A-INT-26 (Critical), A-POST-01 (Critical), A-POST-02, A-POST-03, A-AUTH-17** (6); 12 candidates confirmed as corroborating evidence, 5 dismissed |
| **S1** | Plaintext secrets | `scanned` | passwords/keys in COBOL source, copybooks or JCL; credentials stored or compared unencrypted; a credential leaving the process in clear on an output path | 2 | 2 | 0 | **A-AUTH-01 (Critical), A-AUTH-02 (Critical), A-AUTH-03** · `none found` in `interest-calculation` (`●`) and in `transaction-posting` (`●`) · filed adjacent for visibility: **A-POST-28** (plaintext PAN in job output) |
| **S2** | Authorization gaps | `manual` (0 candidates by construction) | entitlement fields present in the record the money path already holds but never tested; role byte in a commarea; screens reachable without the check; pre-authentication information disclosure | 0 | — | 0 | **A-INT-19, A-POST-25, A-AUTH-04, A-AUTH-05, A-AUTH-06, A-AUTH-07, A-AUTH-20** (7). One instantiation is used by both batch fragments after a correction pass, so A-INT-19 and A-POST-25 carry the same class and the same severity |
| **S3** | Injection & unvalidated input | `scanned` | external PARM concatenated into a persistent key without length/format validation; missing length/format validation before use in a decision (no SQL, no `EXEC SQL` and no dynamic command construction exists in any of the three units) | 0 | 0 | 0 | **A-INT-27, A-AUTH-08** · `none found` in `transaction-posting` (`●`) |

**Totals: 91 unit candidates judged, 0 deferred.** 12 classes, all with a verdict.
Classes with a phase-level `none found`: **0** — every class in the catalog
produced at least one finding somewhere in the three units. Unit-level
`none found` claims, each made by reading and argued above: **6** (S1 in
`interest-calculation`; S1 and S3 in `transaction-posting`; D2, D3 and D6 in
`authentication-and-session`).

### What the numbers say about the method

Of the 91 unit candidates judged, **73 were dismissed outright** and **18
survived only as corroborating evidence** folded into existing findings (12 D9
`OPEN`s → A-POST-01 / A-POST-03 / A-POST-20; 4 D5 lines → A-AUTH-18; 1 D7 line →
A-AUTH-10; 1 S1 line → A-AUTH-01). **Not one of the 81 findings was confirmed as
the scanner stated it**; the remaining 74 were found by reading alone. The four
`manual` classes — which carry **zero** candidates by construction — produced
**31 of the 81 findings**, including **11 of the 35 Critical/High ones** and the
one deterministic Critical of the batch side (A-INT-12). The scanned classes
contributed the bulk of the candidate volume and almost none of the confirmed
defects. That is a result about the method, not padding: an anomaly hunt driven
only by the candidate list would have missed every finding in this report.

---

## 7. Evidence from outside the excavated scope

Two files that belong to **unexcavated** units were read during the correction
pass because they answer questions the three covered units cannot close from
inside. Anything drawn from them is `◐`/`○` and is marked as out-of-scope
evidence wherever it is used; neither file has been excavated, and no anomaly in
its own unit is represented here.

| File | Why it was read | What it establishes | Used in |
|---|---|---|---|
| `app/jcl/TRANBKP.jcl` | it is the only writer of the `TRANSACT.BKUP` GDG that `COMBTRAN` reads | `◐` it REPROs the live master out to `TRANSACT.BKUP(+1)` [app/jcl/TRANBKP.jcl:23-33] and then `DELETE`s and re-`DEFINE`s the master cluster [app/jcl/TRANBKP.jcl:37-45], [app/jcl/TRANBKP.jcl:51-67]; since nothing else in the repository writes that GDG base [app/jcl/DEFGDGB.jcl:25], `TRANBKP` **must** precede `COMBTRAN` — which resolves one half of the job-ordering question. The other half (`POSTTRAN` vs `COMBTRAN`) stays `○`. | **X6 / A-POST-15** |
| `app/cbl/CBIMPORT.cbl` | a repo-wide writer sweep for the two credit-limit operands returned it | `◐` it is a **fourth writer** of the cycle counters, restoring them wholesale from whatever an export file holds [app/cbl/CBIMPORT.cbl:336-337]; it is not part of either money path, but it means "the only reducers are in `interest-calculation`" is true of the money paths only. | **X4 / A-POST-30 / A-INT-18** |

Both files sit in units that have not been analysed. Their own anomalies — and
the anomalies of the other ten unexcavated units — are **not represented in this
report**.
