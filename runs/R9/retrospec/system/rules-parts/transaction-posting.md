# Rules - transaction-posting

Extracted from the unit's own sources (`app/cbl/CBTRN01C.cbl`, `app/cbl/CBTRN02C.cbl`, `app/cpy/CVTRA05Y.cpy`, `app/cpy/CVTRA06Y.cpy`, `app/jcl/COMBTRAN.jcl`, `app/jcl/DALYREJS.jcl`, `app/jcl/POSTTRAN.jcl`, `app/jcl/TRANFILE.jcl`, `app/jcl/TRANIDX.jcl`). Anchors verified against the sources during extraction; cross-cutting rules name the sibling units visible through shared datasets (per `retrospec/ledger/canonical.md`).

## BR-050 - post-or-reject dispatch
- statement: Every successfully read daily transaction is either posted in full (all three file updates) or written to the reject file - never both, never neither; the only third outcome is an abend on a file error.
- anchors: `app/cbl/CBTRN02C.cbl:205-216`, `app/cbl/CBTRN02C.cbl:211-216`
- units affected: transaction-posting
- confidence: ●
- evidence: Reason 0 after `1500-VALIDATE-TRAN` → `2000-POST-TRANSACTION`; any other reason → reject count + `2500-WRITE-REJECT-REC`; no third branch exists.

## BR-051 - per-record counting and reason reset
- statement: For each record read, the validation reason is reset to 0 / SPACES before validation, and `WS-TRANSACTION-COUNT` is incremented for every record read - posted or rejected - so the end-of-run "TRANSACTIONS PROCESSED" count reports total records, not posted records; "TRANSACTIONS REJECTED" counts rejects only.
- anchors: `app/cbl/CBTRN02C.cbl:205-209`, `app/cbl/CBTRN02C.cbl:206`, `app/cbl/CBTRN02C.cbl:214`, `app/cbl/CBTRN02C.cbl:227-228`
- units affected: transaction-posting
- confidence: ●
- evidence: `ADD 1 TO WS-TRANSACTION-COUNT` at 206 runs before validation and unconditionally for each read record; rejects additionally increment `WS-REJECT-COUNT` at 214.

## BR-052 - card resolution through cross-reference
- statement: A transaction's card number must resolve to an account through the card cross-reference (key = `FD-XREF-CARD-NUM` = `DALYTRAN-CARD-NUM`); an unresolved card rejects the transaction with reason 100 `INVALID CARD NUMBER FOUND` and no further validation runs.
- anchors: `app/cbl/CBTRN02C.cbl:380-392`, `app/cbl/CBTRN02C.cbl:370-376`
- units affected: transaction-posting
- confidence: ●
- evidence: `1500-A-LOOKUP-XREF` reads `XREF-FILE` by card number; `INVALID KEY` sets reason 100; `1500-VALIDATE-TRAN` performs the account lookup only if the reason is still 0.

## BR-053 - account existence
- statement: The account id resolved by the cross-reference must exist in the account master; a missing account rejects the transaction with reason 101 `ACCOUNT RECORD NOT FOUND` before any limit or expiry test.
- anchors: `app/cbl/CBTRN02C.cbl:393-399`, `app/cbl/CBTRN02C.cbl:394-395`
- units affected: transaction-posting
- confidence: ●
- evidence: `1500-B-LOOKUP-ACCT` reads `ACCOUNT-FILE` by `FD-ACCT-ID` moved from `XREF-ACCT-ID`; `INVALID KEY` → reason 101; overlimit/expiry tests sit in the `NOT INVALID KEY` branch.

## BR-054 - overlimit test
- statement: A transaction passes the limit test iff `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; otherwise it is rejected with reason 102 `OVERLIMIT TRANSACTION` - the projected balance, not the current balance, is compared against the credit limit.
- anchors: `app/cbl/CBTRN02C.cbl:403-413`, `app/cbl/CBTRN02C.cbl:407`
- units affected: transaction-posting
- confidence: ●
- evidence: `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` then `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL` pass else reason 102.

## BR-055 - account expiry test
- statement: A transaction passes the expiry test iff `ACCT-EXPIRAION-DATE` (verbatim field name) is >= the first 10 bytes of `DALYTRAN-ORIG-TS`; otherwise it is rejected with reason 103 `TRANSACTION RECEIVED AFTER ACCT EXPIRATION`; the decision is a byte-string comparison, so its correctness requires both operands to be same-format sortable date strings.
- anchors: `app/cbl/CBTRN02C.cbl:414-420`, `app/cbl/CBTRN02C.cbl:414`
- units affected: transaction-posting
- confidence: ●
- evidence: `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` - an alphanumeric COBOL compare; the format of `ACCT-EXPIRAION-DATE` (owned by `CVACT01Y`, out of packet) and of the 26-char original timestamp's first 10 bytes is not defined in this unit's files.

## BR-056 - last-failure-wins reject reason
- statement: The overlimit and expiry tests run sequentially, not ELSE-chained: a transaction failing both is rejected with reason 103 (the later test's code overwrites 102), so the reject trailer records only the last failing check.
- anchors: `app/cbl/CBTRN02C.cbl:407-420`, `app/cbl/CBTRN02C.cbl:410-418`
- units affected: transaction-posting
- confidence: ●
- evidence: Two independent `IF`s inside the `NOT INVALID KEY` branch; each failure `MOVE`s its own reason over any previously set one.

## BR-057 - closed validation set
- statement: Posting validation consists of exactly four checks (card in xref, account exists, limit, expiry); any transaction passing all four posts, no matter what else is wrong with it - the source marks the set explicitly incomplete with `* ADD MORE VALIDATIONS HERE`.
- anchors: `app/cbl/CBTRN02C.cbl:370-378`, `app/cbl/CBTRN02C.cbl:377`
- units affected: transaction-posting
- confidence: ●
- evidence: `1500-VALIDATE-TRAN` performs only `1500-A-LOOKUP-XREF` and (conditionally) `1500-B-LOOKUP-ACCT`; the stub comment sits at the paragraph's end.

## BR-058 - posted record copies business fields and regenerates the processing timestamp
- statement: Posting copies the 12 business fields of the daily record verbatim into the master record (`DALYTRAN-ID`..`DALYTRAN-ORIG-TS` → `TRAN-*`), never copies the input's `DALYTRAN-PROC-TS`, and stamps `TRAN-PROC-TS` from the current time - a re-posted transaction always carries a fresh processing timestamp.
- anchors: `app/cbl/CBTRN02C.cbl:425-438`, `app/cbl/CBTRN02C.cbl:437-438`
- units affected: transaction-posting
- confidence: ●
- evidence: `2000-POST-TRANSACTION` MOVEs id, type, category, source, desc, amount, merchant id/name/city/zip, card number, orig ts; `Z-GET-DB2-FORMAT-TIMESTAMP` output is moved to `TRAN-PROC-TS`; no move touches `DALYTRAN-PROC-TS`.

## BR-059 - processing timestamp format
- statement: `TRAN-PROC-TS` is a 26-character string of the form `YYYY-MM-DD-HH.MIN.SS.hh0000` built from `FUNCTION CURRENT-DATE` with separators `-`/`.` moved explicitly and a literal `'0000'` as the trailing 4 bytes.
- anchors: `app/cbl/CBTRN02C.cbl:692-705`, `app/cbl/CBTRN02C.cbl:149-174`, `app/cbl/CBTRN02C.cbl:701`
- units affected: transaction-posting
- confidence: ●
- evidence: `Z-GET-DB2-FORMAT-TIMESTAMP` re-assembles `COBOL-TS` into `DB2-FORMAT-TS` X(26); `MOVE '0000' TO DB2-REST` and separator moves at 701-703; same construction pattern as the interest unit's `CBACT04C` per `retrospec/ledger/canonical.md`.

## BR-060 - category balance upsert
- statement: For every posted transaction, the category-balance row keyed by (`FD-TRANCAT-ACCT-ID` = `XREF-ACCT-ID`, `FD-TRANCAT-TYPE-CD` = `DALYTRAN-TYPE-CD`, `FD-TRANCAT-CD` = `DALYTRAN-CAT-CD`) is updated by adding `DALYTRAN-AMT` to `TRAN-CAT-BAL`; if no row exists (status '23'), a new initialized row is created with `TRAN-CAT-BAL` = the amount; any TCATBAL read/write/rewrite status other than '00'/'23' abends the run.
- anchors: `app/cbl/CBTRN02C.cbl:467-501`, `app/cbl/CBTRN02C.cbl:503-524`, `app/cbl/CBTRN02C.cbl:526-542`, `app/cbl/CBTRN02C.cbl:481-493`
- units affected: transaction-posting, interest-calculation
- confidence: ●
- evidence: `2700-UPDATE-TCATBAL` reads by the composite key, displays `TCATBAL record not found for key : ... .. Creating.` on miss; create path `INITIALIZE`s, re-moves the key, `ADD`s, `WRITE`s; update path `ADD`s and `REWRITE`s. `TCATBALF` KSDS is shared with the interest unit (`CBACT04C` reads/creates the same rows per `retrospec/ledger/canonical.md`).

## BR-061 - account balance arithmetic
- statement: Every posted transaction adds `DALYTRAN-AMT` to `ACCT-CURR-BAL`; if the amount is >= 0 it also adds it to `ACCT-CURR-CYC-CREDIT`, otherwise to `ACCT-CURR-CYC-DEBIT` - the debit bucket accumulates negative sums - and the account record is rewritten.
- anchors: `app/cbl/CBTRN02C.cbl:545-554`, `app/cbl/CBTRN02C.cbl:547-552`
- units affected: transaction-posting, interest-calculation
- confidence: ●
- evidence: `2800-UPDATE-ACCOUNT-REC`: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`; `IF DALYTRAN-AMT >= 0` credit else debit; `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`. The rewritten fields are the account-master values the interest pipeline consumes (shared `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`).

## BR-062 - posting order is fixed and non-atomic
- statement: Posting updates the three files in the fixed order category-balance → account master → transaction master, with no rollback: an error or abend at the transaction-master write leaves both balances already updated and no transaction record, so a rerun re-applies the balance updates for every record up to the failure point.
- anchors: `app/cbl/CBTRN02C.cbl:440-442`, `app/cbl/CBTRN02C.cbl:562-578`
- units affected: transaction-posting
- confidence: ●
- evidence: `PERFORM 2700-UPDATE-TCATBAL` / `2800-UPDATE-ACCOUNT-REC` / `2900-WRITE-TRANSACTION-FILE` in sequence; a non-'00' write status at 566-577 displays and abends after 440-441 have committed; no checkpoint or backout exists in the program.

## BR-063 - transaction master append
- statement: A posted transaction is appended to the transaction master by `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` under key `FD-TRANS-ID` (= `TRAN-ID`); any write status other than '00' (e.g. duplicate transaction id, status '22') displays the status and abends the run with code 999.
- anchors: `app/cbl/CBTRN02C.cbl:562-578`, `app/cbl/CBTRN02C.cbl:564`, `app/cbl/CBTRN02C.cbl:34-38`
- units affected: transaction-posting
- confidence: ●
- evidence: `2900-WRITE-TRANSACTION-FILE` writes the 350-byte record; `TRANSACT-FILE` is INDEXED/RANDOM keyed `FD-TRANS-ID`; error path calls `9999-ABEND-PROGRAM`.

## BR-064 - account rewrite failure is silent
- statement: If the account-master `REWRITE` fails (`INVALID KEY`), posting does not stop, flag, or reject: reason 109 `ACCOUNT RECORD NOT FOUND` is set but nothing consumes it, the transaction write proceeds, and the next record's reset wipes it - the balance update is lost without any message.
- anchors: `app/cbl/CBTRN02C.cbl:554-559`, `app/cbl/CBTRN02C.cbl:208`, `app/cbl/CBTRN02C.cbl:442`
- units affected: transaction-posting
- confidence: ●
- evidence: The `INVALID KEY` branch of the `REWRITE` at 554-559 only MOVEs reason 109; the reason-zero test at 211 runs before posting, never after it, so 109 never reaches the reject branch; `MOVE 0 TO WS-VALIDATION-FAIL-REASON` at 208 clears it on the next record.

## BR-065 - reject record contract
- statement: Every rejected transaction is written to a new rejects generation as a 430-byte record: the original 350-byte daily record verbatim, followed by an 80-byte trailer of reason `PIC 9(04)` plus description `X(76)`; a write failure abends the run.
- anchors: `app/cbl/CBTRN02C.cbl:446-465`, `app/cbl/CBTRN02C.cbl:176-182`, `app/cbl/CBTRN02C.cbl:81-84`, `app/jcl/POSTTRAN.jcl:34-38`
- units affected: transaction-posting
- confidence: ●
- evidence: `2500-WRITE-REJECT-REC` moves `DALYTRAN-RECORD` and `WS-VALIDATION-TRAILER` into `REJECT-RECORD` and `WRITE`s it; JCL allocates `AWS.M2.CARDDEMO.DALYREJS(+1)` with `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)` matching 350+80.

## BR-066 - job exit code reflects rejects
- statement: The posting job ends normally with `RETURN-CODE = 4` if and only if at least one transaction was rejected; with zero rejects the return code is 0; the processed/rejected counts are displayed to SYSOUT in either case.
- anchors: `app/cbl/CBTRN02C.cbl:221-231`, `app/cbl/CBTRN02C.cbl:229-231`
- units affected: transaction-posting
- confidence: ●
- evidence: `IF WS-REJECT-COUNT > 0 MOVE 4 TO RETURN-CODE` before `GOBACK` - the scheduler-visible condition for the daily cycle.

## BR-067 - file errors abend, business failures never do
- statement: Any open/read/write/close failure on any of the six files (except the tolerated TCATBAL '23') displays an error message, decodes the two-byte VSAM status, and abends via `CEE3ABD` code 999; business validation failures (bad card, missing account, overlimit, expired) never abend - they produce a reject record and the run continues.
- anchors: `app/cbl/CBTRN02C.cbl:236-343`, `app/cbl/CBTRN02C.cbl:707-711`, `app/cbl/CBTRN02C.cbl:211-216`, `app/cbl/CBTRN02C.cbl:714-727`
- units affected: transaction-posting
- confidence: ●
- evidence: Every error branch follows DISPLAY → `9910-DISPLAY-IO-STATUS` → `9999-ABEND-PROGRAM` (`CALL 'CEE3ABD' USING ABCODE, TIMING`, ABCODE 999); the reject path has no abend on the business reasons.

## BR-068 - daily input record contract
- statement: The daily transaction file is read sequentially as 350-byte records laid out by `CVTRA06Y` (`DALYTRAN-ID` X(16) ... `FILLER` X(20)), until a read returns status '10' (end of file); any other read failure abends.
- anchors: `app/cpy/CVTRA06Y.cpy:2-18`, `app/cbl/CBTRN02C.cbl:29-32`, `app/cbl/CBTRN02C.cbl:345-369`, `app/cbl/CBTRN02C.cbl:66-69`
- units affected: transaction-posting
- confidence: ●
- evidence: `READ DALYTRAN-FILE INTO DALYTRAN-RECORD` with status '00'/'10'/'other' branches; the FD record is 16+334 = 350 bytes matching the copybook.

## BR-069 - end-of-file guards the whole posting body
- statement: In the posting engine, the end-of-file condition terminates the record loop before any processing: the read that returns status '10' triggers no count, validation, posting, or reject for that attempt.
- anchors: `app/cbl/CBTRN02C.cbl:202-217`, `app/cbl/CBTRN02C.cbl:345-369`
- units affected: transaction-posting
- confidence: ●
- evidence: `1000-DALYTRAN-GET-NEXT` sets `END-OF-FILE 'Y'` at EOF; `IF END-OF-FILE = 'N'` at 205 wraps the entire body - the correct guard, in contrast to the verification pass (BR-073).

## BR-070 - verification pass never modifies data
- statement: The verification program `CBTRN01C` performs no posting and no file update of any kind: it contains no `WRITE` or `REWRITE`; every outcome (record echo, xref hit, account hit, skip) is a `DISPLAY` to SYSOUT only.
- anchors: `app/cbl/CBTRN01C.cbl:154-494`, `app/cbl/CBTRN01C.cbl:167-169`
- units affected: transaction-posting
- confidence: ●
- evidence: Whole procedure division read: the only outputs are `DISPLAY`s and the `CEE3ABD` call on file errors; all six files are opened INPUT - despite the header comment `Post the records from daily transaction file.` at `app/cbl/CBTRN01C.cbl:5`.

## BR-071 - unverified card skips the transaction
- statement: In the verification pass, a card number absent from the cross-reference is not an error: the program displays `CARD NUMBER <n> COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-<id>` and continues with the next record; nothing is persisted.
- anchors: `app/cbl/CBTRN01C.cbl:180-184`, `app/cbl/CBTRN01C.cbl:227-239`
- units affected: transaction-posting
- confidence: ●
- evidence: The `ELSE` of `WS-XREF-READ-STATUS = 0` displays the skip message; `2000-LOOKUP-XREF` sets status 4 on `INVALID KEY` and continues.

## BR-072 - verification resolves the account on every xref hit
- statement: In the verification pass, whenever the card resolves in the cross-reference, the account is read by `XREF-ACCT-ID`; a miss displays `ACCOUNT <id> NOT FOUND`, a hit displays `SUCCESSFUL READ OF ACCOUNT FILE`; in both cases the run continues.
- anchors: `app/cbl/CBTRN01C.cbl:173-179`, `app/cbl/CBTRN01C.cbl:241-250`
- units affected: transaction-posting
- confidence: ●
- evidence: `3000-READ-ACCOUNT` reads `ACCOUNT-FILE` by `FD-ACCT-ID`; the caller only `DISPLAY`s on a non-zero `WS-ACCT-READ-STATUS`.

## BR-073 - verification processes the last record's card twice after EOF
- statement: In the verification pass, after the read that sets the EOF flag, the xref and account lookups still execute once more using the previous record's stale `DALYTRAN-RECORD` contents - only the record echo is guarded - so the last transaction's card/account resolution is evaluated a second time before the loop exits.
- anchors: `app/cbl/CBTRN01C.cbl:164-186`, `app/cbl/CBTRN01C.cbl:167-169`
- units affected: transaction-posting
- confidence: ●
- evidence: The `IF END-OF-DAILY-TRANS-FILE = 'N'` guard at 167 protects only the `DISPLAY` at 168; the lookup block at 170-184 sits outside that guard (contrast `CBTRN02C` BR-069).

## BR-074 - close-failure status is misattributed
- statement: A close failure is reported with the wrong file's message and status: in the verification pass a `DALYTRAN` close failure displays `ERROR CLOSING CUSTOMER FILE` and decodes `CUSTFILE-STATUS`; in the posting engine a `DALYREJS` close failure decodes `XREFFILE-STATUS`.
- anchors: `app/cbl/CBTRN01C.cbl:361-377`, `app/cbl/CBTRN02C.cbl:637-653`, `app/cbl/CBTRN02C.cbl:648-649`
- units affected: transaction-posting
- confidence: ●
- evidence: `9000-DALYTRAN-CLOSE` tests `DALYTRAN-STATUS` for control flow but displays/decodes the customer-file message and status; `9300-DALYREJS-CLOSE` displays the right message but `MOVE XREFFILE-STATUS TO IO-STATUS`.

## BR-075 - verification requires allocated files it never reads
- statement: A verification run requires the customer, card and transaction-master datasets to be allocated and openable: `CBTRN01C` opens `CUSTFILE`, `CARDFILE` and `TRANFILE` and abends on any open failure, although no `READ` ever targets them.
- anchors: `app/cbl/CBTRN01C.cbl:157-162`, `app/cbl/CBTRN01C.cbl:271-289`, `app/cbl/CBTRN01C.cbl:202-250`
- units affected: transaction-posting
- confidence: ●
- evidence: `PERFORM 0100-CUSTFILE-OPEN` etc. at 158/160/162 with `OPEN INPUT` at 273/309/345 and abend on non-'00' status; the only `READ`s are `DALYTRAN-FILE`, `XREF-FILE`, `ACCOUNT-FILE`.

## BR-076 - transaction master record and key contract
- statement: The transaction master stores fixed 350-byte records laid out by `CVTRA05Y` with the 16-byte `TRAN-ID` at offset 0 as the unique key - the cluster is defined `KEYS(16 0)`, `RECORDSIZE(350 350)`, so a second record with the same `TRAN-ID` cannot coexist (write fails with status '22' and abends the posting run per BR-063).
- anchors: `app/cpy/CVTRA05Y.cpy:2-18`, `app/cbl/CBTRN02C.cbl:71-74`, `app/jcl/TRANFILE.jcl:49-62`, `app/jcl/TRANFILE.jcl:53-54`
- units affected: transaction-posting
- confidence: ●
- evidence: Copybook RECLN 350; FD `FD-TRANFILE-REC` = `FD-TRANS-ID` X(16) + `FD-ACCT-DATA` X(334); IDCAMS `DEFINE CLUSTER` with matching KEYS/RECORDSIZE.

## BR-077 - non-unique alternate index on the processing timestamp
- statement: The transaction master carries an alternate index keyed on the 26-byte processed timestamp at 0-based displacement 304, declared `NONUNIQUEKEY` (several transactions may share one processing timestamp) with `UPGRADE` (maintained on future writes); a standalone job rebuilds it identically when it is damaged.
- anchors: `app/jcl/TRANFILE.jcl:79-92`, `app/jcl/TRANIDX.jcl:22-35`, `app/jcl/TRANIDX.jcl:20`
- units affected: transaction-posting
- confidence: ●
- evidence: `DEFINE ALTERNATEINDEX ... KEYS(26 304) NONUNIQUEKEY UPGRADE`; the job comment reads `CREATE ALTERNATE INDEX ON PROCESSED TIMESTAMP`; 304 = the byte offset of `TRAN-PROC-TS` derived by summing the preceding `TRAN-RECORD` field lengths (16+2+4+10+100+11+9+50+50+10+16+26).

## BR-078 - master re-provisioning procedure
- statement: Re-provisioning the transaction master is a fixed eight-stage sequence: close the CICS files (`CEMT SET FIL(TRANSACT/CXACAIX) CLO`), delete the cluster and AIX idempotently (any `MAXCC LE 08` reset to 0), define the KSDS, seed it by `REPRO` from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT`, define the AIX and its path, `BLDINDEX`, then reopen the CICS files (`CEMT ... OPE`).
- anchors: `app/jcl/TRANFILE.jcl:22-28`, `app/jcl/TRANFILE.jcl:32-41`, `app/jcl/TRANFILE.jcl:49-62`, `app/jcl/TRANFILE.jcl:67-75`, `app/jcl/TRANFILE.jcl:79-92`, `app/jcl/TRANFILE.jcl:96-112`, `app/jcl/TRANFILE.jcl:116-122`
- units affected: transaction-posting
- confidence: ●
- evidence: Steps `CLCIFIL` (26-27), `STEP05` (35-40), `STEP10` (49), `STEP15` (70), `STEP20` (82), `STEP25` (99), `STEP30` (109), `OPCIFIL` (120-121) in job `TRANFILE`.

## BR-079 - merge ingestion bypasses validation
- statement: Transactions can enter the master through a second, validation-free path: `COMBTRAN` sorts `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` concatenated with `AWS.M2.CARDDEMO.SYSTRAN(0)` ascending by the 16-byte `TRAN-ID` into a new `TRANSACT.COMBINED(+1)` generation and `REPRO`s it into the master - no card, account, limit or expiry check runs on this path.
- anchors: `app/jcl/COMBTRAN.jcl:22-48`, `app/jcl/COMBTRAN.jcl:28`, `app/jcl/COMBTRAN.jcl:30`, `app/jcl/COMBTRAN.jcl:48`
- units affected: transaction-posting
- confidence: ●
- evidence: Job steps are only `PGM=SORT` (SYMNAMES `TRAN-ID,1,16,CH`, `SORT FIELDS=(TRAN-ID,A)`) and `PGM=IDCAMS` (`REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)`); no COBOL validation program is executed.

## BR-080 - rejects retention limit and per-run generation
- statement: Reject files are generation data sets: every posting run allocates a new `AWS.M2.CARDDEMO.DALYREJS(+1)` generation (created at file-open time, even if no reject is ever written), and the GDG is defined `LIMIT(5)` with `SCRATCH` - only five reject generations are retained, older ones are scratched.
- anchors: `app/jcl/DALYREJS.jcl:24-28`, `app/jcl/DALYREJS.jcl:26`, `app/jcl/POSTTRAN.jcl:34-38`, `app/cbl/CBTRN02C.cbl:198`
- units affected: transaction-posting
- confidence: ●
- evidence: `DEFINE GENERATIONDATAGROUP (NAME(AWS.M2.CARDDEMO.DALYREJS) LIMIT(5) SCRATCH)`; `POSTTRAN` allocates `DSN=AWS.M2.CARDDEMO.DALYREJS(+1)` `DISP=(NEW,CATLG,DELETE)` and `CBTRN02C` opens it OUTPUT before the read loop.

## BR-081 - posting mutates the shared account master
- statement: The posting run opens the account master I-O and rewrites `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` on the same `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` the interest pipeline consumes - cross-cutting: any account-level invariant the interest unit assumes must hold after a posting run, not just before it.
- anchors: `app/jcl/POSTTRAN.jcl:39-40`, `app/cbl/CBTRN02C.cbl:51-55`, `app/cbl/CBTRN02C.cbl:545-554`
- units affected: transaction-posting, interest-calculation
- confidence: ●
- evidence: `ACCOUNT-FILE` is opened I-O and `REWRITE`n; the dataset is shared with the interest unit per `retrospec/ledger/canonical.md`; the cycle buckets this rule updates are the same ones BR-054 reads for the limit test.

## BR-082 - posting owns category-balance rows jointly with the interest unit
- statement: The posting run creates and updates rows in `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` under the composite key (account id, transaction type code, category code) - the same file and key the interest unit seeds and reads - so both units' arithmetic must agree on the 50-byte record layout and the sign convention of `TRAN-CAT-BAL`.
- anchors: `app/jcl/POSTTRAN.jcl:41-42`, `app/cbl/CBTRN02C.cbl:57-61`, `app/cbl/CBTRN02C.cbl:91-97`, `app/cbl/CBTRN02C.cbl:467-528`
- units affected: transaction-posting, interest-calculation
- confidence: ●
- evidence: `FD-TRAN-CAT-KEY` = `FD-TRANCAT-ACCT-ID` 9(11) + `FD-TRANCAT-TYPE-CD` X(02) + `FD-TRANCAT-CD` 9(04); the file is shared with the interest unit's `CBACT04C` per `retrospec/ledger/canonical.md`; both units read/add/REWRITE without coordination.

## BR-083 - interest transactions re-enter the master through the merge
- statement: The transaction master ingests the interest unit's output through `COMBTRAN`: the generation `AWS.M2.CARDDEMO.SYSTRAN(0)` (written by the interest calculation job) is concatenated with the master backup and REPRO'd into the master - so a complete transaction history requires the COMBTRAN merge to run after the interest run.
- anchors: `app/jcl/COMBTRAN.jcl:24-26`, `app/jcl/COMBTRAN.jcl:41-48`
- units affected: transaction-posting, interest-calculation
- confidence: ◐
- evidence: `SORTIN` concatenates `TRANSACT.BKUP(0)` and `SYSTRAN(0)`; the `(+1)` producer of `SYSTRAN` is outside this unit's files - attributed to the interest unit (`INTCALC`/`CBACT04C`) via `retrospec/ledger/canonical.md`, not by an anchor in this unit's sources.

## BR-084 - card cross-reference is the shared resolution table
- statement: Posting resolves every transaction's card to an account through `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` (read by 16-byte card number) - the same cross-reference dataset the interest unit reads - so xref content changes ripple into both units' behavior.
- anchors: `app/jcl/POSTTRAN.jcl:32-33`, `app/cbl/CBTRN02C.cbl:40-44`, `app/cbl/CBTRN02C.cbl:380-392`
- units affected: transaction-posting, interest-calculation
- confidence: ●
- evidence: `XREF-FILE` is INDEXED/RANDOM keyed `FD-XREF-CARD-NUM`, read per record in `1500-A-LOOKUP-XREF`; the sharing with the interest unit is recorded in `retrospec/ledger/canonical.md`.

## BR-085 - batch posting is unserialized against the online region
- statement: The posting run updates the account and category-balance masters via read-`ADD`-`REWRITE` with the datasets allocated `DISP=SHR` and `SHAREOPTIONS(2 3)` while the CICS region holds the same files open - no enqueue or locking exists in the code, so a concurrent online update landing between the batch `READ` and `REWRITE` of the same record is lost.
- anchors: `app/jcl/POSTTRAN.jcl:39-42`, `app/jcl/TRANFILE.jcl:55`, `app/jcl/TRANFILE.jcl:116-122`, `app/cbl/CBTRN02C.cbl:474-528`, `app/cbl/CBTRN02C.cbl:547-554`
- units affected: transaction-posting, interest-calculation
- confidence: ◐
- evidence: The JCL allocates `ACCTFILE`/`TCATBALF` `DISP=SHR` during I-O REWRITEs, and `TRANFILE.jcl` reopens the same resources in CICS (`CEMT SET FIL(...) OPE`); the lost-update consequence is deduced from the absence of any serialization in both programs (same pattern flagged for the interest unit's `INTCALC` per the canonical notes).
