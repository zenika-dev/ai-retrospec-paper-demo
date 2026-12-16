# transaction-posting — knowledge fragments (business lens: rules / state machines / permissions)

Per-unit fragment for the merge worker; the merge worker assigns global BR-NNN ids.
Glyphs per `references/confidence.md`: `●` confirmed, `◐` inferred, `○` gap.
Sources: `analysis.md`, `flows.md`, `entities.md`, `data-dictionary.md`, `questions.md` of this unit (excavation complete; both .cbl read end-to-end); no blockage.

## 1. Rules (candidate BRs, TEMP ids)

### RULE-post-01 — card unresolvable ⇒ reject 100, no posting
- BEHAVIORAL: for every record read from the daily transaction input, the card is resolved in the card cross-reference using `DALYTRAN-CARD-NUM` as key; if the XREF read returns `INVALID KEY`, the transaction fails with reason `100` / `INVALID CARD NUMBER FOUND`, no TCATBAL / account / master write occurs, and the record goes to the daily reject file.
- Anchors: [app/cbl/CBTRN02C.cbl:380-392] (1500-A-LOOKUP-XREF), [app/cbl/CBTRN02C.cbl:385-387] (reason 100), reject routing [app/cbl/CBTRN02C.cbl:213-215]
- Unit affected: transaction-posting
- Glyph: ●

### RULE-post-02 — resolved account missing ⇒ reject 101
- BEHAVIORAL: when the XREF resolves, the account is read by `XREF-ACCT-ID`; if the account read returns `INVALID KEY`, the transaction fails with reason `101` / `ACCOUNT RECORD NOT FOUND` and is rejected without any balance or master write.
- Anchors: [app/cbl/CBTRN02C.cbl:393-422] (1500-B-LOOKUP-ACCT), [app/cbl/CBTRN02C.cbl:397-399] (reason 101)
- Unit affected: transaction-posting
- Glyph: ●

### RULE-post-03 — credit-limit test (net-credit side only)
- BEHAVIORAL: if the account exists, the program computes `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; if `ACCT-CREDIT-LIMIT < WS-TEMP-BAL` the transaction fails with reason `102` / `OVERLIMIT TRANSACTION`; otherwise the credit-limit check passes.
- Anchors: [app/cbl/CBTRN02C.cbl:403-413], `WS-TEMP-BAL PIC S9(09)V99` [app/cbl/CBTRN02C.cbl:187]
- Rule note: the formula bounds only the net-credit side — a negative (debit) amount decreases `WS-TEMP-BAL` and therefore cannot be the factor that fails this check by itself ◐ (arithmetic consequence of the formula; the business meaning "limit bounds net credit outflow" is interpretation).
- Unit affected: transaction-posting (reads `ACCTDATA.VSAM.KSDS`, owner out-of-unit)
- Glyph: ● (check as coded); ◐ (note)

### RULE-post-04 — expiry test against transaction date
- BEHAVIORAL: after the credit-limit test, if `ACCT-EXPIRAION-DATE` (verbatim source misspelling) is string-less-than the first 10 bytes (YYYY-MM-DD) of `DALYTRAN-ORIG-TS`, the transaction fails with reason `103` / `TRANSACTION RECEIVED AFTER ACCT EXPIRATION`; otherwise it passes.
- Anchors: [app/cbl/CBTRN02C.cbl:414-420]
- Rule note: the comparison is a string comparison against a slice of a 26-byte timestamp; the storage format of `ACCT-EXPIRAION-DATE` is not resolvable in this unit's sources ○.
- Unit affected: transaction-posting (reads `ACCTDATA.VSAM.KSDS`, owner out-of-unit)
- Glyph: ● (check as coded); ○ (expiry field format)

### RULE-post-05 — posting order, non-atomic, partial-posting fallthrough
- BEHAVIORAL: a validated transaction is posted by three writes in strict order: (1) TCATBAL create-or-ADD, (2) account update + REWRITE, (3) transaction-master WRITE. There is no back-out: if the step-2 REWRITE hits `INVALID KEY`, the program sets reason `109` / `ACCOUNT RECORD NOT FOUND` without abending and still executes step 3, so the TCATBAL update stays committed while the master receives the transaction — a persisted partial-posting state.
- Anchors: order [app/cbl/CBTRN02C.cbl:440-442]; reason 109 set, no abend [app/cbl/CBTRN02C.cbl:554-560]; master write unconditional after [app/cbl/CBTRN02C.cbl:562-579]
- Rule note: a non-`'00'` status on the master WRITE (incl. a duplicate key) aborts the run via CEE3ABD 999 [app/cbl/CBTRN02C.cbl:566-578], [app/cbl/CBTRN02C.cbl:707-711], whereas the account-REWRITE failure path does not — two different failure contracts for the same posting.
- Unit affected: transaction-posting
- Glyph: ●

### RULE-post-06 — balance arithmetic and the sign convention
- BEHAVIORAL: posting adds `DALYTRAN-AMT` to `ACCT-CURR-BAL`; additionally, if `DALYTRAN-AMT >= 0` it is added to `ACCT-CURR-CYC-CREDIT`, otherwise to `ACCT-CURR-CYC-DEBIT`. System convention as coded: positive = credit, negative = debit (`DALYTRAN-AMT` / `TRAN-AMT` are `PIC S9(09)V99`).
- Anchors: [app/cbl/CBTRN02C.cbl:547-552]; signed amount [app/cpy/CVTRA06Y.cpy:10], [app/cpy/CVTRA05Y.cpy:10]
- Rule note: whether every TYPE-CD/CAT-CD producer obeys this signed convention upstream of the batch is not visible in this unit's sources ○.
- Unit affected: transaction-posting (mutates `ACCTDATA.VSAM.KSDS`, owner out-of-unit)
- Glyph: ● (code as-is); ○ (upstream producers)

### RULE-post-07 — TCATBAL create-or-increment
- BEHAVIORAL: for key (account, type, category) the category balance is updated: if no record exists, a new record is created with `TRAN-CAT-BAL` = the transaction's amount (after INITIALIZE) and WRITE; if it exists, `TRAN-CAT-BAL` is incremented by the amount and REWRITE. Both read statuses `'00'` and `'23'` are treated as acceptable.
- Anchors: key build [app/cbl/CBTRN02C.cbl:469-471], AOK treatment of `'00'`/`'23'` [app/cbl/CBTRN02C.cbl:481-493], create [app/cbl/CBTRN02C.cbl:504-510], update [app/cbl/CBTRN02C.cbl:527-528]
- Rule note: composite key = `FD-TRANCAT-ACCT-ID 9(11)` + `FD-TRANCAT-TYPE-CD X(02)` + `FD-TRANCAT-CD 9(04)` = 17 bytes [app/cbl/CBTRN02C.cbl:93-96]; the `TRAN-CAT-BAL` field sits inside the opaque `FD-FD-TRAN-CAT-DATA PIC X(33)` [app/cbl/CBTRN02C.cbl:97] — its PIC/offset is declared in a copybook outside this unit ○.
- Unit affected: transaction-posting (owns the write to `TCATBALF.VSAM.KSDS`)
- Glyph: ● (mechanics); ○ (balance-field type)

### RULE-post-08 — reject capture
- BEHAVIORAL: every rejected transaction is appended to the daily rejects file as the 350-byte daily record copied verbatim (`MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA`) plus an 80-byte validation trailer (`WS-VALIDATION-FAIL-REASON 9(04)` + `WS-VALIDATION-FAIL-REASON-DESC X(76)`); the rejects file is a 5-generation SCRATCH GDG of LRECL 430.
- Anchors: [app/cbl/CBTRN02C.cbl:446-465], [app/cbl/CBTRN02C.cbl:176-182], [app/jcl/POSTTRAN.jcl:34-38], [app/jcl/DALYREJS.jcl:21-29]
- Unit affected: transaction-posting
- Glyph: ●

### RULE-post-09 — batch exit contract
- BEHAVIORAL: when the run finishes, `RETURN-CODE` is set to 4 if and only if at least one transaction was rejected, otherwise it stays 0; any open/read/write I/O failure (other than the reason-109 fallthrough path) terminates the run via `CALL 'CEE3ABD'` with abend code 999, `TIMING = 0`.
- Anchors: [app/cbl/CBTRN02C.cbl:229-231], [app/cbl/CBTRN02C.cbl:707-711]
- Rule note: `POSTTRAN.jcl` contains no step-conditional reacting to MAXCC 4 [app/jcl/POSTTRAN.jcl:23-43]; whether a downstream job consumes the exit code is not visible in this unit ○.
- Unit affected: transaction-posting (JCL layer)
- Glyph: ● (code + JCL absence as written); ○ (downstream consumer)

### RULE-post-10 — no uniqueness guard on the master write
- BEHAVIORAL: before writing the transaction master, the program does not test whether the `TRAN-ID` already exists; the WRITE accepts only status `'00'` and abends (999) on anything else, so a duplicate surfaces as an abend, never as a skip. Because no such guard exists, re-running the batch over the same daily input re-adds the amounts to TCATBAL and the account accumulators.
- Anchors: unconditional WRITE + status check [app/cbl/CBTRN02C.cbl:562-579]; re-run consequence [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527], [app/cbl/CBTRN02C.cbl:547-552]; primary key `KEYS(16 0)` [app/jcl/TRANFILE.jcl:49-62]
- Rule note: the double-add on re-run is a deduction from the absence of any existence check ◐; an external single-posting control (rotation, job dependency) is not visible in this unit ○.
- Unit affected: transaction-posting
- Glyph: ● (absence of the guard, as read); ◐ (re-run consequence); ○ (external control)

### RULE-post-11 — CBTRN01C AS-IS: read-only verification pass, not a posting program
- BEHAVIORAL (as-is): the program opens its six files, reads the daily transaction file record by record, and for each record: XREF lookup by card → on hit, account read → DISPLAY only. On a card that cannot be verified it displays `'CARD NUMBER … COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID- …'` and moves to the next record — no counter, no reject record, no other persisted effect. All six file opens are `OPEN INPUT`; the program contains no WRITE or REWRITE of any of the files it opens.
- Anchors: loop [app/cbl/CBTRN01C.cbl:164-186]; six `OPEN INPUT` at [app/cbl/CBTRN01C.cbl:254], [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:291], [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:327], [app/cbl/CBTRN01C.cbl:345]; skip-and-continue [app/cbl/CBTRN01C.cbl:180-184]; CUSTOMER/CARD files opened but never read [app/cbl/CBTRN01C.cbl:273-322]
- Rule note (divergence flag): the header at [app/cbl/CBTRN01C.cbl:5] claims "Post the records from daily transaction file"; the code refutes this — header/behavior divergence, confirmed ●. No JCL in this unit's packet invokes CBTRN01C, so its operational role is unresolved ○.
- Unit affected: transaction-posting
- Glyph: ● (as-is behavior and divergence); ○ (operational role)

### RULE-post-12 — processing timestamp stamped at post-time
- BEHAVIORAL: at posting, `TRAN-PROC-TS` in the master record is overwritten with a 26-byte value assembled from `FUNCTION CURRENT-DATE` as `YYYY-MM-DD.UU.MM.SS` with `'0000'` in the trailing 4 characters — i.e. the master's PROC-TS records the batch post moment, not the value carried in the daily input record.
- Anchors: [app/cbl/CBTRN02C.cbl:437-438], Z-GET-DB2-FORMAT-TIMESTAMP [app/cbl/CBTRN02C.cbl:692-705]; field `TRAN-PROC-TS PIC X(26)` [app/cpy/CVTRA05Y.cpy:17]
- Rule note: whether the emitted value is a genuine DB2 TIMESTAMP (the source comment at [app/cbl/CBTRN02C.cbl:149] documents `EEEE-MM-DD-UU.MM.SS.HH0000`) is open ○.
- Unit affected: transaction-posting
- Glyph: ● (code as-is); ○ (DB2 conformance)

## 2. State machines

### SM-post-1 — transaction record (state encoded by file location, no status field)
Persisted states: DAILY (in `AWS.M2.CARDDEMO.DALYTRAN.PS`, ● [app/jcl/POSTTRAN.jcl:30-31]); POSTED (in `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`, ● [app/jcl/POSTTRAN.jcl:28-29]); REJECTED (in `AWS.M2.CARDDEMO.DALYREJS(+1)`, ● [app/jcl/POSTTRAN.jcl:34-38]). The 14-field layouts contain no state/status field [app/cpy/CVTRA05Y.cpy:5-18], [app/cpy/CVTRA06Y.cpy:5-18] ● — "state" being file membership is interpretation ◐.
Transitions (batch, one-shot per run):
- DAILY → POSTED: on validation pass, via master WRITE [app/cbl/CBTRN02C.cbl:562-579] (issued at [app/cbl/CBTRN02C.cbl:442]) ●
- DAILY → REJECTED: on fail-reason 100/101/102/103, via reject write [app/cbl/CBTRN02C.cbl:213-215], [app/cbl/CBTRN02C.cbl:446-465] ●
- POSTED → (master replaced): delete + define + seed rebuild [app/jcl/TRANFILE.jcl:32-75] ●; COMBTRAN REPRO of BKUP+SYSTRAN into the master [app/jcl/COMBTRAN.jcl:41-49] ●
- REJECTED → POSTED (retry): ○ not observed in this unit's code — no program here reads the rejects file (it is opened OUTPUT only [app/cbl/CBTRN02C.cbl:293]); a retry path, if any, lives elsewhere ○
- DAILY → DAILY, POSTED → REJECTED: ○ not observed anywhere in the unit's 9 files

### SM-post-2 — TCATBAL category-balance record
Persisted entity: record in `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`, key (ACCT-ID, TYPE-CD, CAT-CD), value `TRAN-CAT-BAL` inside `FD-FD-TRAN-CAT-DATA PIC X(33)` [app/cbl/CBTRN02C.cbl:91-97] ●.
Transitions:
- ABSENT → EXISTING: INVALID KEY on read → `INITIALIZE` + `TRAN-CAT-BAL` = amount + WRITE [app/cbl/CBTRN02C.cbl:473-479], [app/cbl/CBTRN02C.cbl:504-510] ●
- EXISTING → EXISTING: `ADD` + REWRITE [app/cbl/CBTRN02C.cbl:526-542] ●
- EXISTING → ABSENT (delete): ● no delete path exists in the unit's 9 files
- State field on the record: ○ none observed in this unit (the value field is an opaque X(33) [app/cbl/CBTRN02C.cbl:97]; any status field would be invisible)

### SM-post-3 — account record
Persisted entity: record in `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, key `FD-ACCT-ID PIC 9(11)` [app/cbl/CBTRN02C.cbl:86-89], opened I-O [app/cbl/CBTRN02C.cbl:311] ●.
Mutated fields per posting: `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` [app/cbl/CBTRN02C.cbl:547-552] ●.
Transitions: there is no state/status field read or written by this unit — only numeric fields accumulate; ○ no state machine of the account (open/frozen/…) is observable from this unit's sources. Values this unit relies on (`ACCT-CREDIT-LIMIT` [app/cbl/CBTRN02C.cbl:407], `ACCT-EXPIRAION-DATE` [app/cbl/CBTRN02C.cbl:414]) are maintained by the owning unit, not visible here ○.

### SM-post-4 — CBTRN01C claimed transitions
○ unobserved transitions: the header claims the program posts daily transactions (a DAILY → POSTED transition) [app/cbl/CBTRN01C.cbl:5], but the code performs none — all six files are opened INPUT [app/cbl/CBTRN01C.cbl:254], [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:291], [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:327], [app/cbl/CBTRN01C.cbl:345] and the 494-line program (read end-to-end [app/cbl/CBTRN01C.cbl:22-494]) contains no WRITE, REWRITE, or state mutation of any file. Evidence checked: all open paragraphs, the main loop [app/cbl/CBTRN01C.cbl:164-186], both lookup paragraphs [app/cbl/CBTRN01C.cbl:227-250], all close paragraphs, and the error routines [app/cbl/CBTRN01C.cbl:469-489]. The claimed transition is absent in code; only the observed behavior is the skip-within-DAILY display pass [app/cbl/CBTRN01C.cbl:180-184] ●.

### SM-post-5 — rejects GDG lifecycle
Persisted entity: generation data group `AWS.M2.CARDDEMO.DALYREJS`, LIMIT(5) SCRATCH [app/jcl/DALYREJS.jcl:21-29] ●.
Transitions:
- (no generation) → (+1): POSTTRAN opens `DALYREJS(+1)` OUTPUT and appends rejects [app/jcl/POSTTRAN.jcl:34-38], [app/cbl/CBTRN02C.cbl:293] ●
- (+N) → purged: SCRATCH auto-removes beyond 5 generations [app/jcl/DALYREJS.jcl:21-29] ●
- REJECTED → re-posted from the GDG: ○ not observed (no reader of the GDG in this unit)

## 3. Permissions

- P-post-1: **No persisted role/authority field exists on the posted or daily transaction record.** The complete layouts (14 fields each) include no user, role, operator or authorization field [app/cpy/CVTRA05Y.cpy:5-18], [app/cpy/CVTRA06Y.cpy:5-18] — absence verified against the full field lists ●.
- P-post-2: **No enforcement point on the posting path.** The validation paragraph consists exactly of the XREF lookup, the account lookup, the limit check, the expiry check, and the comment `* ADD MORE VALIDATIONS HERE` [app/cbl/CBTRN02C.cbl:370-378], [app/cbl/CBTRN02C.cbl:380-420] — none of it evaluates an identity, role, or authorization; the four checks are data-domain (existence and limit) ●.
- P-post-3: **The batch layer enforces nothing beyond dataset allocation.** `POSTTRAN.jcl` allocates the six datasets (all `DISP=SHR`), names the program, and stops [app/jcl/POSTTRAN.jcl:23-42] — no security step, no user/role parameter, no MAXCC gate [app/jcl/POSTTRAN.jcl:23-43] ●. That run authority therefore rests solely with the submitting batch operator, outside the corpus ◐.
- P-post-4 (feeds S2 — actions lacking any check):
  - Posting accepts **any** record present in `DALYTRAN.PS`: `DALYTRAN-SOURCE` is moved through verbatim to `TRAN-SOURCE` and never tested [app/cbl/CBTRN02C.cbl:425-436]; the exhaustive validation list of P-post-2 contains no source/authenticity check ●.
  - **Re-posting / replay**: no uniqueness guard on `TRAN-ID` (RULE-post-10; absence ●, consequence ◐).
  - **Silent drop**: CBTRN01C skips unverified cards with no counter, no reject record, no persisted trace [app/cbl/CBTRN01C.cbl:180-184] ●.
  - **Bypass via bulk load**: COMBTRAN REPROs BKUP+SYSTRAN into the master with no per-record re-validation — records enter POSTED state without ever passing RULE-post-01..04 [app/jcl/COMBTRAN.jcl:19-49] ●.

## 4. Cross-unit notes

- **interest-calculation / TCATBAL**: transaction-posting is the writer of `TRAN-CAT-BAL` in `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:41-42], [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527]; this unit's ledger notes the record layout is shared with the interest-calculation unit, whose consumption of the balance is not in this unit's sources ○. The sign convention of RULE-post-06 therefore propagates into interest base amounts — a shared contract whose other party's side is unverified here ◐.
- **interest-calculation / transaction master**: both units act on `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`. Posting writes it [app/cbl/CBTRN02C.cbl:562-579]; the interest side is believed to produce `AWS.M2.CARDDEMO.SYSTRAN(0)`, which COMBTRAN sorts and REPROs back into the master [app/jcl/COMBTRAN.jcl:25-26], [app/jcl/COMBTRAN.jcl:41-49] — a round-trip dependency across units; the producer of SYSTRAN is not in this unit ○.
- **transaction master AIX**: the non-unique alternate index on `TRAN-PROC-TS` (`KEYS(26 304) NONUNIQUEKEY`) [app/jcl/TRANFILE.jcl:79-92], [app/jcl/TRANIDX.jcl:25-45] exists so consumers can select master records by post-time; whether interest-calculation (or any online region — CICS files `TRANSACT`/`CXACAIX` are closed/reopened around maintenance [app/jcl/TRANFILE.jcl:26-27], [app/jcl/TRANFILE.jcl:120-121]) uses it is not established in this unit ◐.
- **account-management**: the account master `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:39-40] and the card cross-reference `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:32-33] are owned elsewhere. Posting is read-rewrite on the account (I-O [app/cbl/CBTRN02C.cbl:311]) and read-only on the XREF [app/cbl/CBTRN02C.cbl:275] ●; the account fields posting reads (`ACCT-CREDIT-LIMIT`, `ACCT-EXPIRAION-DATE`, accumulators) are set by the owning unit (layout in copybooks outside this unit) ○. The card→account mapping used for RULE-post-01/02 is maintained outside this unit ○.
- **open questions carried forward**: see `questions.md` of this unit (CBTRN01C role; partial-posting recovery; TRAN-CAT-BAL type; amount sign convention; OPEN OUTPUT vs DISP=SHR semantics; DALYTRAN producer).
