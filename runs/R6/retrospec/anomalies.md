# Anomalies — LENS 1 (interpret)

In-scope units: `interest-calculation`, `transaction-posting`,
`authentication-and-session`. Stack profile: cobol, jcl, sql. All anchors were
re-read from source this pass; excavation-left `▲ anomaly-candidate:` markers in
`retrospec/units/<unit>/analysis.md` were folded in. One earlier interpret claim
was refuted on re-read and corrected this pass: the loop-end `ELSE` in
`CBACT04C` is *live* (it does flush the last account, as the excavation said at
`retrospec/units/interest-calculation/analysis.md:89-90`); A-005 now reports the
genuine defect behind the same branch (empty input → `REWRITE` on a never-`READ`
account record). The D2 and D9 graph queries were run via `parse.sh lens`; the graph
carries only sparse `reads`/`writes` edges (1 in-scope read edge, on
`COSGN00C cbl -> WS-USRSEC-FILE`), so each is corroborated by direct source read,
not asserted from the graph alone. All findings (corroborating or overriding
excavation markers) were re-verified against source this pass.

---

## A-001 - Plaintext, unhashed, single shared credential

- Severity: HIGH
- Class: S1 plaintext secrets
- Location: [app/cbl/COSGN00C.cbl:135-136], [app/cbl/COSGN00C.cbl:223], [app/jcl/DUSRSECJ.jcl:35-44]
- What: the entered password is only upper-cased (`MOVE FUNCTION
  UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD`, `WS-USER-PWD PIC X(08)`) and
  used in a direct string equality test `IF SEC-USR-PWD = WS-USER-PWD`. No digest,
  no salt, no key. `SEC-USR-PWD` is a clear-text `PIC X(08)`.
- Why: the credential is stored in the `USRSEC` KSDS in the open and matched byte
  for byte, and **all ten seeded users (5 admin + 5 user) share the one password
  `PASSWORD`** (`ADMIN001...PASSWORDA` … `USER0005...PASSWORDU`). Any compromised
  seed row authenticates every user; the admin role is one match away.
- Remediation hint: store a keyed digest (or at minimum a per-user unique secret),
  constant-time compare, never the raw string.
- Confidence: ● (lines read directly) — the "all users share one password" span is
  ● over [app/jcl/DUSRSECJ.jcl:35-44].

## A-002 - Admin programs reachable without a role re-check (UI-level-only gating)

- Severity: HIGH
- Class: S2 authorization gap
- Location: [app/cbl/COADM01C.cbl:121-148], [app/cbl/COSGN00C.cbl:230-239], [app/cbl/COMEN01C.cbl:136-142]
- What: role is enforced **only** at the sign-on dispatch — `IF CDEMO-USRTYP-ADMIN`
  routes `A` to `COADM01C` and `U` to `COMEN01C`. The one downstream enforcement is
  in the *user* menu: `IF CDEMO-USRTYP-USER AND CDEMO-MENU-OPT-USRTYPE(WS-OPTION) =
  'A'` hides admin options (COMEN01C:136). The admin menu itself, `COADM01C`,
  performs **no** `CDEMO-USER-TYPE` / `CDEMO-USRTYP-*` / `SEC-USR-TYPE` check in
  `PROCESS-ENTER-KEY`; it `XCTL`s whatever admin option name the operator types.
  (Verified: no role reference anywhere in `COADM01C.cbl`; `COACTUPC.cbl` only
  *sets* `CDEMO-USRTYP-USER` for back-navigation at :947.)
- Why: the role is a commarea value, not a re-validated attribute — it is trusted
  in the admin programs. Enforcement therefore lives on the caller/UI side only
  (sign-on + user menu). A non-admin path that lands directly on `COADM01C`
  (or an admin *option* whose pgm name is not the expected one) reaches
  user-management / account-and-card change programs with no permission test at the
  target. Combined with A-001 (every seed user shares a working password), this is
  the app's dominant security gap.
- Remediation hint: add a `CDEMO-USRTYP-ADMIN` gate at the top of every admin
  program (defence in depth), not only at the dispatcher.
- Confidence: ◐ — the absence of a check in the target programs was read directly
  (● lines), but "reachable without re-check" presumes CICS direct-transaction
  invocation, a framework fact outside the source.

## A-003 - Malformed `OR '23'` predicate makes the abend branch unreachable

- Severity: MEDIUM
- Class: D8 dead / contradictory logic
- Location: [app/cbl/CBACT04C.cbl:422], [app/cbl/CBACT04C.cbl:428-435], [app/cbl/CBTRN02C.cbl:481], [app/cbl/CBTRN02C.cbl:486-493]
- What: the disclosure-group status gate reads literally `IF DISCGRP-STATUS = '00'
  OR '23'`. The `OR '23'` is a bare non-zero literal, not a `DISCGRP-STATUS = '23'`
  test; under COBOL condition rules the bare non-zero constant makes the condition
  evaluate as always true, so `APPL-AOK` is always set and the `ELSE` → abend path
  (`DISPLAY 'ERROR READING DISCLOSURE GROUP FILE'` → `9999-ABEND-PROGRAM`) is
  effectively unreachable. The **same defect pattern** occurs in the
  transaction-posting unit: `2700-UPDATE-TCATBAL` in `CBTRN02C` reads
  `IF TCATBALF-STATUS = '00' OR '23'` [app/cbl/CBTRN02C.cbl:481] — again a bare
  non-zero literal after the `OR` — and the `ELSE` → abend branch at
  [app/cbl/CBTRN02C.cbl:488-493] (`DISPLAY 'ERROR READING TRANSACTION BALANCE
  FILE'` → `9910-DISPLAY-IO-STATUS` → `9999-ABEND-PROGRAM`) is likewise
  effectively unreachable on a genuine TCATBAL read failure.
- Why: a genuine file error (status other than 00/23) is never surfaced; control
  silently falls through to the (correct) `IF DISCGRP-STATUS = '23'` re-key at
  :436 and then into the `'DEFAULT'` fallback at :443-459, which is the only path
  that actually abends. A hard read failure is therefore absorbed into the
  default-group fallback rather than reported. In `CBTRN02C` the equivalent
  consequence is that an I/O failure on the `READ TCATBAL-FILE`
  [app/cbl/CBTRN02C.cbl:474-479] — where the `INVALID KEY` path already `MOVE 'Y'
  TO WS-CREATE-TRANCAT-REC` — sets `APPL-RESULT = 0` (the always-true branch at
  [app/cbl/CBTRN02C.cbl:481-484]) and `CONTINUE`s straight into the create/update
  paths at [app/cbl/CBTRN02C.cbl:495-499], so a failed TCATBAL read is absorbed
  into the record create/update flow rather than abended and reported.
- Remediation hint: `IF DISCGRP-STATUS = '00' OR DISCGRP-STATUS = '23'`.
- Confidence: ◐ — line 422 read verbatim (● the tokens are exactly `= '00'  OR
  '23'`), but the "always true / abend unreachable" consequence is a COBOL
  semantics inference.

## A-004 - `1400-COMPUTE-FEES` is an unimplemented stub

- Severity: MEDIUM
- Class: D3 stub bodies
- Location: [app/cbl/CBACT04C.cbl:518-520], [app/cbl/CBACT04C.cbl:216]
- What: `1400-COMPUTE-FEES` body is only `* To be implemented` then `EXIT.`; it is
  invoked for every non-zero-rate category (`PERFORM 1400-COMPUTE-FEES`, :216) and
  computes and writes nothing.
- Why: the program's stated function ("interest and fees") and the JCL intent
  imply fee accrual, yet no fee is ever computed or posted. A name that promises
  work whose body is a no-op, reached on the live path, is a silent scope gap, not
  a harmless comment.
- Confidence: ● (the stub is read directly; the reach at :216 is ●).

## A-005 - Empty input: `REWRITE` on an account record that was never `READ`

- Severity: HIGH
- Class: D6 loop-tail / last-record loss
- Location: [app/cbl/CBACT04C.cbl:188-222], [app/cbl/CBACT04C.cbl:219-220], [app/cbl/CBACT04C.cbl:356]
- What: the loop-end branch at :219-220 is **live, not dead** — on the first
  iteration that hits EOF, the loop-top test `IF END-OF-FILE = 'N'` (:189) is
  still true, the post-read test at :191 is false, and the `ELSE` at :219-220
  runs `PERFORM 1050-UPDATE-ACCOUNT`, flushing the last account's accumulated
  `WS-TOTAL-INT` (the earlier claim that this branch was unreachable — and that
  the final account's interest was never flushed — is refuted: `END-OF-FILE`
  starts `'N'` [app/cbl/CBACT04C.cbl:137], is flipped to `'Y'` at
  [app/cbl/CBACT04C.cbl:340] *inside* that iteration's `1000-TCATBALF-GET-NEXT`,
  so the body's inner `IF` at :191 misses and the `ELSE` fires before the
  `END-PERFORM` at :222 re-checks the `UNTIL`). The genuine defect is that the
  *same* `ELSE` also fires when the input is **empty**: if the very first
  `READ` in `1000-TCATBALF-GET-NEXT` returns `10`/EOF (:330-340), the loop-top
  `IF` at :189 is still true (the flip happens inside that iteration), the
  inner `IF` at :191 is false, and the loop-end `ELSE` at :219-220 calls
  `1050-UPDATE-ACCOUNT` **unconditionally** — with no guard that any row was
  ever read and no guard on account identity.
- Why: `1050-UPDATE-ACCOUNT` does `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`, zeroes
  the two cycle fields [app/cbl/CBACT04C.cbl:352-354], and then
  `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`
  [app/cbl/CBACT04C.cbl:356]. On an empty input none of that is armed:
   `1100-GET-ACCT-DATA` (the `READ ACCOUNT-FILE`
   [app/cbl/CBACT04C.cbl:373]) was never executed — it runs only inside the
   per-row branch [app/cbl/CBACT04C.cbl:203] — the key-arming
   `MOVE TRANCAT-ACCT-ID TO FD-ACCT-ID` [app/cbl/CBACT04C.cbl:202] never ran, and
   `WS-TOTAL-INT` is still its declared zero (`05 WS-TOTAL-INT PIC S9(09)V99`,
   [app/cbl/CBACT04C.cbl:169]). The `REWRITE`
   [app/cbl/CBACT04C.cbl:356] is therefore issued with a
   `FD-ACCTFILE-REC`/`ACCOUNT-RECORD` pair that was never `READ` for this run;
   per the VSAM REWRITE contract the record must have been the
   most-recently-read one for that file, which it was not. The
   `IF ACCTFILE-STATUS = '00'` check that follows
   [app/cbl/CBACT04C.cbl:357-369] catches the resulting non-`00` status, sets
   `APPL-RESULT = 12`, and routes to `9999-ABEND-PROGRAM` — so the visible
   consequence on an empty-input run is a spurious abend where the correct
   behaviour was a silent no-op. (There is no `INVALID KEY` clause on this
   `REWRITE`; only the generic status check at
   [app/cbl/CBACT04C.cbl:357-369], which is what converts the defect into the
   abend.)
- Remediation hint: gate the loop-end flush on `WS-RECORD-COUNT > 0` (or a
  dedicated "saw at least one row" flag) before calling `1050-UPDATE-ACCOUNT`.
- Confidence: ● on every cited line (the `REWRITE` at :356, the status check at
  :357-369, the initial `END-OF-FILE = 'N'` at :137, the `'Y'` flip at :340, and
  the per-row-only `READ` at :372-374 are all read directly); ◐ on the "never-READ
  → non-`00` status → abend" consequence, which presumes the VSAM REWRITE
  recent-read contract (framework semantics, not a source line).

## A-006 - Validation reason code is masked and rejects set after state mutation

- Severity: MEDIUM
- Class: D8 dead / contradictory logic
- Location: [app/cbl/CBTRN02C.cbl:403-420], [app/cbl/CBTRN02C.cbl:440-442], [app/cbl/CBTRN02C.cbl:547-559]
- What: `1500-B` runs two **independent** sequential `IF/ELSE`s — the credit-limit
  check (`102`) and the expiration check (`103`) — without `ELSE`; a transaction
  failing both leaves reason = `103` (last write wins), silently swallowing the
  over-limit cause. Separately, reason `109` (`ACCOUNT RECORD NOT FOUND`) is
  set on the `REWRITE` invalid-key path *after* `2700-UPDATE-TCATBAL` has already
  written/rewrote the TCATBAL record and `2800` has already `ADD`ed
  `ACCT-CURR-BAL`; the flag is never consulted again once inside the posting path.
- Why: the rejects file then records a misleading cause (103 for a dual failure,
  or a 109 that is set on a line of code that does nothing with it), so operators
  cannot tell *why* a posted or rejected row happened — and in the 109 case the
  state it "rejects" is already mutated.
- Confidence: ◐ (lines read directly, ●; "masking"/"unreachable" is interpretation
  of the intended branch structure).

## A-007 - Non-atomic multi-file posting, no rollback, run-to-run ID collision

- Severity: MEDIUM
- Class: D2 non-atomic counters & IDs
- Location: [app/cbl/CBTRN02C.cbl:440-442], [app/cbl/CBTRN02C.cbl:527-528], [app/cbl/CBTRN02C.cbl:554], [app/cbl/CBACT04C.cbl:173], [app/cbl/CBACT04C.cbl:474-480]
- What: posting is three sequential mutations with no lock and no compensating
  write — `2700-UPDATE-TCATBAL` (WRITE/REWRITE), then `2800-UPDATE-ACCOUNT-REC`
  (REWRITE), then `2900-WRITE-TRANSACTION-FILE`. A read-increment-write of shared
  `TRAN-CAT-BAL` / `ACCT-CURR-BAL` with no serialization; if `2800` or `2900`
  abends, the TCATBAL record is already committed and un-rolled-back. In the
  interest program, `WS-TRANID-SUFFIX` resets to 0 every run and
  `TRAN-ID = PARM-DATE ∥ suffix`, so a re-run with the same JCL `PARM` date
  reproduces identical `TRAN-ID`s.
- Why: under failure the three files diverge (category ledger advanced, account
  not); under concurrency two postings on the same account/category interleave on
  the read-modify-write; and a re-runnable batch has no idempotency, so it
  double-accrues / duplicate IDs.
- Remediation hint: order/commit atomically or add compensating entries + a
  lock; make `TRAN-ID` include a run-unique component and guard against re-accrual.
- Confidence: ◐ (each mutation and the suffix read directly, ●; concurrency/failure
  impact inferred).

## A-008 - Two-digit year display truncation

- Severity: LOW
- Class: D5 date & century handling
- Location: [app/cbl/COSGN00C.cbl:186-190], [app/cpy/CSDAT01Y.cpy:30-35]
- What: the header date is built as 2-digit year: `MOVE WS-CURDATE-YEAR(3:2) TO
  WS-CURDATE-YY` (`WS-CURDATE-YY PIC 9(02)`) → `CURDATEO` shown as `MM/DD/YY`.
- Why: purely a display truncation (2026 → 26) from the 4-digit `CURRENT-DATE`
  source; no year *arithmetic* is performed on it in these three units, so there
  is no century-window pivot defect here — recorded only so the D5 scanned
  candidates in-scope have a disposition.
- Confidence: ● (lines read directly); impact is cosmetic, which is why LOW.

## A-009 - `WS-TEMP-BAL` sign inversion inflates used-credit limit test

- Severity: HIGH
- Class: D8 sign / inverted accumulation
- Location: [app/cbl/CBTRN02C.cbl:403-405], [app/cbl/CBTRN02C.cbl:548-552], [app/cbl/CBTRN02C.cbl:407-413], [app/cbl/CBTRN02C.cbl:187], [app/cpy/CVACT01Y.cpy:13-14]
- What: `1500-B` computes `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:403-405] and rejects when `ACCT-CREDIT-LIMIT < WS-TEMP-BAL` [app/cbl/CBTRN02C.cbl:407-413] (→ `102 OVERLIMIT`). But `2800-UPDATE-ACCOUNT-REC` accumulates debit amounts as **negative** values into `CYC-DEBIT` (`IF DALYTRAN-AMT >= 0 → ADD to CYC-CREDIT`, `ELSE ADD DALYTRAN-AMT [negative] to CYC-DEBIT`, [app/cbl/CBTRN02C.cbl:548-552]). `ACCT-CURR-CYC-CREDIT`/`ACCT-CURR-CYC-DEBIT` (the `ACCOUNT-RECORD` components pulled in by `COPY CVACT01Y`) are both signed `S9(10)V99` [app/cpy/CVACT01Y.cpy:13-14], and `WS-TEMP-BAL` is signed `S9(09)V99` [app/cbl/CBTRN02C.cbl:187]; so after debit (negative-amount) transactions `CYC-DEBIT` is a *negative* accumulator, and the subtraction at [app/cbl/CBTRN02C.cbl:404] is therefore `CYC-CREDIT - (negative) = CYC-CREDIT + |CYC-DEBIT|`, **adding** the magnitude of all prior debits into the used-credit figure.
- Why: any account that has accumulated even a small amount of debit (negative-balance) transactions in the cycle sees `WS-TEMP-BAL` inflated by `|sum(CYC-DEBIT)|`, so the limit test rejects at `102 OVERLIMIT` far more readily than the actual credit used warrants. The correct expression would be `CYC-CREDIT + CYC-DEBIT + AMT` (or, equivalently, subtract the *absolute value* of `CYC-DEBIT`).
- Remediation hint: change the `- ACCT-CURR-CYC-DEBIT` sub-operand [app/cbl/CBTRN02C.cbl:404] to `+ ACCT-CURR-CYC-DEBIT` (CYC-DEBIT already carries the sign that makes `+` additive when CYC-DEBIT is negative).
- Confidence: ● — all cited lines read directly; the sign-inversion conclusion is direct arithmetic on the explicitly typed `S(09)V99` fields.

## A-010 - `CBTRN01C`: un-verifiable-card branch skips without reject record or return code

- Severity: MEDIUM
- Class: D7 silent fallback
- Location: [app/cbl/CBTRN01C.cbl:180-184], [app/cbl/CBTRN02C.cbl:214-216], [app/cbl/CBTRN02C.cbl:229-231]
- What: in `CBTRN01C` the `ELSE` branch for `WS-XREF-READ-STATUS ≠ 0` [app/cbl/CBTRN01C.cbl:180-184] only `DISPLAY`s `"CARD NUMBER ... COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-<id>"` and falls through silently — no reject record is written, no `REJECT-COUNT` is incremented, no `RETURN-CODE` is set, and the loop simply continues to the next record. Contrast `CBTRN02C`: every validation failure writes a reject record via `2500-WRITE-REJECT-REC` [app/cbl/CBTRN02C.cbl:214-216] and the program sets `RETURN-CODE = 4` if `WS-REJECT-COUNT > 0` [app/cbl/CBTRN02C.cbl:229-231], so the operator's job exit code reflects what was rejected. `CBTRN01C` has no equivalent `RETURN-CODE` path at all (the whole program ends with a bare `GOBACK` [app/cbl/CBTRN01C.cbl:197]).
- Why: an operator running `CBTRN01C` will see a return code of 0 (or whatever the JCL step returns by default) regardless of how many transactions were skipped, and the reject-file (if one is expected in the workflow) will not have a row for them; the only surviving evidence is the `SYSOUT` `DISPLAY` line, which is typically discarded after the job completes. The asymmetry between `CBTRN01C` and `CBTRN02C` means the same business condition (unverifiable card) is reported as a hard reject in one program and silently skipped in the other.
- Remediation hint: add a reject-record write and increment a reject counter (and set `RETURN-CODE` at the end of `MAIN-PARA`) in the `:180-184` branch, mirroring the `CBTRN02C` pattern.
- Confidence: ● — both branch paths and the absence of any reject/return-code mechanism in `CBTRN01C` read directly; the asymmetry with `CBTRN02C` is read directly as well.

## A-011 - `COSGN00C`: `EXEC CICS RETURN` at line 98 unreachable on sign-on success path

- Severity: MEDIUM
- Class: D8 dead / contradictory logic
- Location: [app/cbl/COSGN00C.cbl:98-102], [app/cbl/COSGN00C.cbl:231-239], [app/cbl/COSGN00C.cbl:171-172]
- What: on successful sign-on, `READ-USER-SEC-FILE` populates the commarea and then dispatches to the menu via a one-way `XCTL` — admin → `COADM01C` [app/cbl/COSGN00C.cbl:230-234], user → `COMEN01C` [app/cbl/COSGN00C.cbl:235-239]. `XCTL` transfers control to the called program and does **not** return; execution of `MAIN-PARA` therefore resumes at no time after a successful sign-on. The `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)` at [app/cbl/COSGN00C.cbl:98-102], which is the structural terminal statement of `MAIN-PARA`, is thus **dead on the success path**. Its only structural live reach is the sign-on failure paths — blank user-id/password [app/cbl/COSGN00C.cbl:83], [app/cbl/COSGN00C.cbl:94], [app/cbl/COSGN00C.cbl:122], [app/cbl/COSGN00C.cbl:127], wrong password [app/cbl/COSGN00C.cbl:245], user-not-found [app/cbl/COSGN00C.cbl:251] — each of which `PERFORM`s `SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:145-157] (that paragraph contains no CICS `RETURN`; the file's only two `RETURN`s are [app/cbl/COSGN00C.cbl:98] and [app/cbl/COSGN00C.cbl:171]) and then falls through to [app/cbl/COSGN00C.cbl:98-102] as the **sole** `RETURN` of that invocation.
- Why: the success dispatch works correctly *because* `XCTL` never returns, not despite it — but the structural shape (a `RETURN` with commarea after a dispatch path that cannot fall through) is the "dead-logic" category: the `COMMAREA` clause at [app/cbl/COSGN00C.cbl:100] is never sent on the success path even though the commarea is passed via `XCTL`'s own `COMMAREA` argument. **Anchored verification round (critic disposition for A-011): the file carries exactly two `EXEC CICS RETURN` — the terminal [app/cbl/COSGN00C.cbl:98-102] and `SEND-PLAIN-TEXT`'s [app/cbl/COSGN00C.cbl:171-172]; `SEND-PLAIN-TEXT` is invoked **only** from the PF3 branch at [app/cbl/COSGN00C.cbl:88-90].** Every sign-on failure path — blank user-id/password at [app/cbl/COSGN00C.cbl:122]-[app/cbl/COSGN00C.cbl:127], wrong password [app/cbl/COSGN00C.cbl:245], user-not-found [app/cbl/COSGN00C.cbl:251], other [app/cbl/COSGN00C.cbl:256] — `PERFORM`s [app/cbl/COSGN00C.cbl:145-157] (`SEND-SIGNON-SCREEN`, which contains **no** `RETURN`) and then falls into the unconditional [app/cbl/COSGN00C.cbl:98-102] as the **sole** `RETURN` of that invocation: there is no first `RETURN` in any failure path, so the critic's "second `RETURN` in the same invocation → `RESP(27)` / abended first-time user" **does not hold**, and the "harmless" characterization stands: the failure-path `RETURN` is a single valid terminal `RETURN` that re-prompts the user (a normal CICS terminal `RETURN`, not an abend). The net effect is that the commarea carried by the [app/cbl/COSGN00C.cbl:98-102] `RETURN` is only visible to the terminal on failure paths, which is not what an operator reading the code would expect.
- Remediation hint: place the `EXEC CICS RETURN TRANSID/COMMAREA` only after the non-XCTL branches, or restructure to `EXEC CICS XCTL ... IF (RESP ≠ 0) EXEC CICS RETURN ... END-EXEC`.
- Confidence: ● on the failure-path "harmless" / sole-RETURN consequence (all cited lines read directly: the two `RETURN`s at [app/cbl/COSGN00C.cbl:98-102] and [app/cbl/COSGN00C.cbl:171-172], the `SEND-PLAIN-TEXT`-only PF3 invocation at [app/cbl/COSGN00C.cbl:88-90], and the `SEND-SIGNON-SCREEN` paragraph [app/cbl/COSGN00C.cbl:145-157] which contains no `RETURN` — so the failure path executes exactly one terminal `RETURN`, directly read, no `RESP(27)`/abend); ◐ on "unreachable on success" / no-abended-state, which presumes CICS `XCTL` is non-returning and CICS answers a second `RETURN` with `RESP(27)` — framework facts outside the source.

## A-012 - Account-grouping in the main loop depends on KSDS key order (guaranteed, but implicit)

- Severity: LOW
- Class: D6 loop ordering
- Location: [app/cbl/CBACT04C.cbl:194], [app/cbl/CBACT04C.cbl:29-30], [app/cbl/CBACT04C.cbl:64], [app/cbl/CBACT04C.cbl:353-354]
- What: the only mechanism that signals a new account is `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM` (:194). The TCATBAL file is declared `ORGANIZATION IS INDEXED, ACCESS MODE IS SEQUENTIAL` [:29-30] with a leading key field `FD-TRANCAT-ACCT-ID PIC 9(11)` [:63-64]; a VSAM KSDS sequential read returns records in key order, so the account grouping is **guaranteed** by the file's key definition — not by `INTCALC.jcl` (which only `DISP=SHR` on the KSDS, [app/jcl/INTCALC.jcl:27-28]). The program carries no fallback, no backward-key check, and no explicit sort request; it relies entirely on the INDEXED/SEQUENTIAL contract.
- Why: if the TCATBAL file were ever replaced by a PS/QSDS, or an out-of-order sequential read were injected, the boundary logic would silently fragment per-account sums and `1050-UPDATE-ACCOUNT` would reset `ACCT-CURR-CYC-CREDIT`/`CYC-DEBIT` to zero mid-group [:353-354], corrupting all subsequent account totals with no error. The excavation marked this ◐; this finding confirms the ordering is in fact guaranteed by the KSDS key-order contract — the ◐ is resolved.
- Remediation hint: add `IF TRANCAT-ACCT-ID < WS-LAST-ACCT-NUM → DISPLAY 'UNSORTED INPUT' → abend` after the boundary test, to fail loudly if the file contract is ever broken.
- Confidence: ◐ — `ORGANIZATION IS INDEXED`, `ACCESS MODE IS SEQUENTIAL`, and the account-ID-leading key are read directly (● each); the "guaranteed by KSDS key-order" conclusion is a VSAM/COBOL file-organization inference (a sequential `READ` on a KSDS returns records in key order), i.e. a framework fact outside the source — so the guarantee itself is ◐, whereas the declarations it rests on are ●. Either way the ordering is **not** supplied by `INTCALC.jcl` (it is `DISP=SHR`-only, read directly ●).

## A-013 - `DALYREJS.jcl`: step comment says DELETE but step is `DEFINE GENERATIONDATAGROUP`

- Severity: LOW
- Class: D8 misleading comment
- Location: [app/jcl/DALYREJS.jcl:19], [app/jcl/DALYREJS.jcl:24-28]
- What: the step comment at :19 reads `DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS`, but the IDCAMS command at :24-28 is `DEFINE GENERATIONDATAGROUP(NAME(…) LIMIT(5) SCRATCH)`. The step defines (or re-creates) a GDG with a 5-generation limit and `SCRATCH` (which auto-deletes expired generations on new allocation); it does not `DELETE` a VSAM cluster.
- Why: an operator or developer reading the JCL comment expects a cleanup step that removes a master file; the actual effect is to (re-)create the GDG structure, which is a different and potentially surprising operation (it does not destroy the individual VSAM clusters the GDG references unless they are explicitly expired). The comment is both inaccurate and misleading about the side-effect being produced.
- Remediation hint: correct the comment to `DEFINE (or refresh) the GENERATIONDATAGROUP for the DALYREJS reject file, LIMIT 5 generations, SCRATCH when full`.
- Confidence: ● — both the comment text and the `DEFINE GENERATIONDATAGROUP` command are read directly; the discrepancy is a direct text-vs-command comparison.

## A-014 - `CBACT04C` DISCGRP open-failure message mislabels the file as "DALY REJECTS FILE"

- Severity: LOW
- Class: D8 misleading error message
- Location: [app/cbl/CBACT04C.cbl:281]
- What: the `0200-DISCGRP-OPEN` routine's failure branch `DISPLAY`s `"ERROR OPENING DALY REJECTS FILE"` — a copy/paste artefact from the daily-rejects job. The file that actually failed to open is the `DISCGRP` KSDS (disclosure-group rate table), not the `DALYREJS` rejects file.
- Why: an operator debugging a DISCGRP open failure would be directed (by the error message) toward the wrong file or subsystem, wasting diagnostic time and potentially leading to an incorrect fix (e.g., checking the rejects GDG instead of the DISCGRP KSDS).
- Remediation hint: change the message to `"ERROR OPENING DISCLOSURE GROUP FILE"`.
- Confidence: ● — line 281 read directly; the literal string is `ERROR OPENING DALY REJECTS FILE`; the DISCGRP KSDS is the file opened at :272.

---

## Per-class coverage

Scanned in-scope candidates judged: D4 = 57, D5 = 12, D7 = 3, D9 = 17, S1 = 2
(91 total; D2, D3, D6, D8, S2, S3 carry 0 scanned in-scope candidates). Manually
hunted for D1, D6, S2, and D3-as-manual. Graph lens run for D2 and the D9 graph
half (see note below).

| Class | Mode | Candidates in-scope | Candidates judged | Manually found | VERDICT |
|---|---|---|---|---|---|
| D1 | manual | 0 | 0 | hunted | **none found** — no demonstrably impossible branch; no discriminating variable whose writer is impossible. CBTRN01C dead file opens (CUSTOMER/CARD/TRANSACT, [app/cbl/CBTRN01C.cbl:271-358] opened, never read) noted as unused resources, not dead *paths*. See A-012 for the anchored disposition of the excavation ◐ on account-grouping order (it is in fact guaranteed by the KSDS key-order contract, not by the JCL): not a D1 defect, but the implicit dependency is recorded so it is not silently re-opened. |
| D2 | scanned + graph | 0 | 0 (graph: 1 sparse in-scope read edge, no counter field) | hunted — 2 | **A-007** (non-atomic posting + TRAN-ID suffix collision). |
| D3 | scanned | 0 | 0 | hunted — 1 | **A-004** (`1400-COMPUTE-FEES` stub). |
| D4 | scanned | 57 | 57 | — | **none found** — all 57 are field-size `PIC 9(…)/X(…)` declarations plus the one CICS commarea bound `OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` [app/cbl/COSGN00C.cbl:67]; none is a hardcoded business limit that overflows, dismissed 57 (see note). |
| D5 | scanned | 12 | 12 | — | **A-008** (2-digit-year display). Remaining 11 dismissed (character timestamp staging `COB-YYYY/DB2-YYYY PIC X(04)`, `COB-YYYY→DB2-YYYY` character copies; no year arithmetic or 19/20 pivot) — see note. |
| D6 | manual | 0 | 0 | hunted — 2 | **A-005** (empty input → `REWRITE` on a never-`READ` account record; the loop-end `ELSE` at [app/cbl/CBACT04C.cbl:219-220] is *live*, refuting the earlier "final account never flushed" claim — the genuine defect is the same `ELSE` firing with `WS-TOTAL-INT` zero and no key armed) and **A-012** (account grouping implicitly depends on KSDS key order — the declarations `ORGANIZATION IS INDEXED`/sequential + account-ID-led key [app/cbl/CBACT04C.cbl:29-30, 64] are read ●; the "sequential read ⇒ key order" guarantee is ◐ as a VSAM contract). Recorded so the implicit dependency has an anchored disposition; not supplied by `INTCALC.jcl` (read ●). |
| D7 | scanned | 3 | 3 | hunted — 1 | **A-010** (the `CBTRN01C` un-verifiable-card branch [app/cbl/CBTRN01C.cbl:180-184] only `DISPLAY`s and skips — no reject record, no return code, in contrast to `CBTRN02C`'s reject-write + `RETURN-CODE = 4` path [app/cbl/CBTRN02C.cbl:214-216, 229-231]). The 3 scanned in-scope `WHEN OTHER`s ([app/cbl/COSGN00C.cbl:91], [app/cbl/COSGN00C.cbl:128], [app/cbl/COSGN00C.cbl:252]) are deliberate invalid-key / catch-all *handlers* that set a message and re-send, dismissed; the `RESP2 (WS-REAS-CD)` captured at [app/cbl/COSGN00C.cbl:211-219] is never inspected (only `WS-RESP-CD` at [app/cbl/COSGN00C.cbl:221]) — noted, not a finding. (The malformed `OR '23'` is D8 / A-003.) |
| D8 | manual | 0 | 0 | hunted — 6 | **A-009** (`WS-TEMP-BAL` sign inversion — debit accumulator subtracted at [app/cbl/CBTRN02C.cbl:403-405] inflates used credit → false `102 OVERLIMIT` rejections), **A-011** (`COSGN00C` `EXEC CICS RETURN` [app/cbl/COSGN00C.cbl:98-102] dead on the sign-on-success `XCTL` path [app/cbl/COSGN00C.cbl:231-239] + the PF3 double-`RETURN` [app/cbl/COSGN00C.cbl:171-172]), **A-003** (malformed `OR '23'` → abend unreachable — twice: `DISCGRP-STATUS` [app/cbl/CBACT04C.cbl:422] and `TCATBALF-STATUS` [app/cbl/CBTRN02C.cbl:481]), **A-006** (reason-code masking / post-mutation 109), **A-013** (`DALYREJS.jcl` comment says `DELETE` but the step `DEFINE GENERATIONDATAGROUP`s [app/jcl/DALYREJS.jcl:19, 24-28]), **A-014** (`CBACT04C` DISCGRP open-failure message mislabels the file as "DALY REJECTS FILE" [app/cbl/CBACT04C.cbl:281]). The `RESP2 (WS-REAS-CD)` captured at [app/cbl/COSGN00C.cbl:211-219] is never inspected (only `WS-RESP-CD` at [app/cbl/COSGN00C.cbl:221]) — note (see also the D7 row), not a standalone finding. The `WS-TIMESTAMP` dead structure noted in analysis.md [app/cpy/CSDAT01Y.cpy:42-55] corroborated (○ — may serve other units via the shared copybook; not charged as a finding). |
| D9 | scanned + graph | 17 | 17 | — | **none found** — all 17 are `OPEN` statements; each has a matching `CLOSE` in the 9000-series (CBACT04C [app/cbl/CBACT04C.cbl:224-228], CBTRN01C [app/cbl/CBTRN01C.cbl:188-193], CBTRN02C 9000→9500). The abend path releases handles via `CALL 'CEE3ABD'`; no leak on the normal path. CBTRN01C's never-used CUSTOMER/CARD/TRANSACT opens are dead resources (see D1), not open-without-close leaks. |
| S1 | scanned | 2 | 2 | +1 (seed JCL) | **A-001** (plaintext compare [app/cbl/COSGN00C.cbl:223] + single shared seed password [app/jcl/DUSRSECJ.jcl:35-44]). Both candidate lines confirmed; BMS `INITIAL='Password :'` label dismissed as a field caption, not a secret. |
| S2 | manual | 0 | 0 | hunted — 1 | **A-002** (admin programs enforce no role check; gating is UI-level-only). |
| S3 | scanned | 0 | 0 | hunted | **none found in-scope** — no command/SQL built by string concatenation from unvalidated input; `STRING ... INTO TRAN-DESC` / `TRAN-ID` [app/cbl/CBACT04C.cbl:476-490] are data values, not injected commands. (The single corpus S3 candidate is out of scope in `_unassigned`.) |

**12/12 classes have a verdict.**

## Dismissals (stated, not silent)

- **D4 — 57 dismissed.** The scanner's "hardcoded limit" pattern matched `PIC
  9(…)/X(…)` field definitions (record/field widths) across `CBACT04C`, `CBTRN01C`,
  `CBTRN02C`, `COCOM01Y`, `CSDAT01Y`, `CVTRA0*Y`, and the CICS `DFHCOMMAREA`
  `OCCURS 1 TO 32767 … DEPENDING ON EIBCALEN` [app/cbl/COSGN00C.cbl:67]. None of
  these bounds a loop, batch, amount, or pagination and none overflows in a defect
  sense; they are data-layout definitions. Dismissed all 57.
- **D5 — 11 of 12 dismissed.** The only confirmed is A-008. The rest are the
  character-date staging fields (`COB-YYYY … COB-REST`, `DB2-YYYY … DB2-REST`,
  [app/cbl/CBACT04C.cbl:142-165], [app/cbl/CBTRN02C.cbl:151-174]) and the
  `MOVE COB-YYYY TO DB2-YYYY` character copies (:615, :694) and the BMS
  `INITIAL='mm/dd/yy'` caption [app/bms/COSGN00.bms:51]; these do `MOVE` from
  `CURRENT-DATE` and copy characters — no year arithmetic, no century pivot, no
  2-digit-year *computation*. Dismissed 11.
- **D7 — 3 dismissed.** The three `WHEN OTHER` clauses are intentional invalid-key
  handlers (each sets a message and re-sends the screen), not silent fallbacks.
- **D9 — 17 judged, 0 confirmed as leaks** (every `OPEN` paired with a `CLOSE`;
  abend path releases handles). The CBTRN01C dead opens are reported under D1 as
  unused resources.
- **S3 — 0 in-scope**; the corpus's single S3 candidate sits in `_unassigned`
  (out of scope), and no in-scope action concatenates unvalidated input into a
  command or query.

**Graph-lens note (D2 / D9 graph half):** `parse.sh lens find` ran (e.g. `find
TCATBAL` → 26 hits, `find WS-TRNSEQ` → 0). The graph's `reads`/`writes` edges are
sparse (186 reads / 51 writes corpus-wide; only one lands on an in-scope node —
`COSGN00C cbl -> WS-USRSEC-FILE`, [graph.json]). The D2 "read-then-write a counter
without locking" query therefore returns no in-scope structural match, which is
consistent with the manual reading: the shared-mutation concern in these units is
the *un-locked, ordered* TCATBAL/ACCOUNT rewrites (A-007), not a shared-field
read-add-rewrite idiom the graph can see. D9's "opened on a path that exits before
close" query likewise found no in-scope open-without-close, consistent with the
paired `CLOSE`s above. No lens invocation failed; both were judged from the graph
hits **and** direct source read.

*Anchors: all `[path:line(-range)]` above point into files present in
`retrospec/ledger/inventory.json`. `●` = read directly; `◐` = read direct but the
deductive consequence is inference; no `●` is used un-anchored.*
