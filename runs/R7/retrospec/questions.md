# Open questions

Collected from unit excavations. Each question is answerable by a domain
expert who does NOT read code — they ask about intent and business truth,
never "what does line N do". Answers flow back via
`/speckit.retrospec.questions integrate`.

## Q-001 - What is the full field layout of TRAN-RECORD (CVTRA05Y)?
- Status: OPEN
- Unit: interest-calculation
- Context: The program sets 14 fields of TRAN-RECORD but the copybook CVTRA05Y is not in this unit's packet. [app/cbl/CBACT04C.cbl:117, 476-498]
- Affects: retrospec/units/interest-calculation/entities.md, retrospec/units/interest-calculation/data-dictionary.md
- Impact if unanswered: the settlement-transaction record layout stays ○ (inferred from usage, not verified from definition).
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-002 - What is the full field layout of ACCOUNT-RECORD (CVACT01Y)?
- Status: OPEN
- Unit: interest-calculation
- Context: The program touches 5 fields of ACCOUNT-RECORD but the copybook CVACT01Y is not in this unit's packet. [app/cbl/CBACT04C.cbl:112, 202, 352-356]
- Affects: retrospec/units/interest-calculation/entities.md, retrospec/units/interest-calculation/data-dictionary.md
- Impact if unanswered: the account-master record layout stays ○ (superseded by transaction-posting unit which owns the copybook).
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-003 - What is the full field layout of CARD-XREF-RECORD (CVACT03Y)?
- Status: OPEN
- Unit: interest-calculation
- Context: The program uses XREF-CARD-NUM but the copybook CVACT03Y is not in this unit's packet. [app/cbl/CBACT04C.cbl:102, 394, 495]
- Affects: retrospec/units/interest-calculation/entities.md, retrospec/units/interest-calculation/data-dictionary.md
- Impact if unanswered: the xref record layout stays ○ (superseded by transaction-posting unit which owns the copybook).
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-004 - Does the 'ZEROAPR' group id ever appear at runtime?
- Status: OPEN
- Unit: interest-calculation
- Context: 'ZEROAPR' exists in the seed data [app/data/ASCII/discgrp.txt:35-51] but no code path sets FD-DIS-ACCT-GROUP-ID to 'ZEROAPR'; it would only be used if an account's ACCT-GROUP-ID field contains 'ZEROAPR   '. Is any account assigned to this group?
- Affects: retrospec/units/interest-calculation/analysis.md (rate-lookup fallback logic)
- Impact if unanswered: the ZEROAPR group's runtime relevance is unknown; the DEFAULT-fallback analysis assumes no account maps to ZEROAPR.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-005 - Is the trailing '00' in PARM-DATE '2022071800' intentional padding or part of a date format?
- Status: OPEN
- Unit: interest-calculation
- Context: The PARM-DATE value '2022071800' is 10 characters. The program concatenates it with WS-TRANID-SUFFIX to form TRAN-ID but does not validate its structure. [app/jcl/INTCALC.jcl:22, app/cbl/CBACT04C.cbl:476-480]
- Affects: retrospec/units/interest-calculation/analysis.md (TRAN-ID generation), retrospec/units/interest-calculation/data-dictionary.md
- Impact if unanswered: the TRAN-ID format is inferred, not confirmed; downstream uniqueness assumptions are unverified.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-006 - Should 1050-UPDATE-ACCOUNT zero the cycle credit/debit totals?
- Status: OPEN
- Unit: interest-calculation
- Context: 1050-UPDATE-ACCOUNT unconditionally zeroes ACCT-CURR-CYC-CREDIT and ACCT-CURR-CYC-DEBIT. Is this intended to reset the billing cycle, or does it destroy cycle totals accumulated by transaction-posting? [app/cbl/CBACT04C.cbl:353-354]
- Affects: retrospec/units/interest-calculation/analysis.md (account update step), retrospec/units/interest-calculation/analysis.md (anomaly candidates)
- Impact if unanswered: whether interest calculation is a cycle-reset event or a data-destroying bug is unresolved.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-007 - Is XREFFIL1 the alternate-index path required for the XREF reverse lookup?
- Status: OPEN
- Unit: interest-calculation
- Context: The XREFFIL1 DD in INTCALC.jcl allocates AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH. Is this the alternate index path for FD-XREF-ACCT-ID, and is it required for the READ ... KEY IS FD-XREF-ACCT-ID in 1110-GET-XREF-DATA to succeed? [app/jcl/INTCALC.jcl:31-32, app/cbl/CBACT04C.cbl:38, 395]
- Affects: retrospec/units/interest-calculation/flows.md (xref read step), retrospec/units/interest-calculation/entities.md
- Impact if unanswered: the runtime viability of the reverse xref lookup depends on an AIX path whose binding to the COBOL SELECT is inferred, not confirmed.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-008 - Was WS-RECORD-COUNT intended for a display or audit log that was never implemented?
- Status: OPEN
- Unit: interest-calculation
- Context: WS-RECORD-COUNT is incremented per TCATBAL record [app/cbl/CBACT04C.cbl:192] but never displayed, tested, or used for any decision. Was this counter intended for a record-count display at end-of-job or an audit log that was never implemented?
- Affects: retrospec/units/interest-calculation/analysis.md (dead-code anomaly candidate)
- Impact if unanswered: the dead counter is flagged as an anomaly but its intent (debugging remnant vs. abandoned feature) is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-009 - Is the 'ERROR OPENING DALY REJECTS FILE' message a copy-paste bug?
- Status: OPEN
- Unit: interest-calculation
- Context: The error message in 0200-DISPCGRP-OPEN says 'ERROR OPENING DALY REJECTS FILE' but the file being opened is DISCGRP. Is this a copy-paste bug from CBTRN02C, and should it say 'ERROR OPENING DISCLOSURE GROUP FILE'? [app/cbl/CBACT04C.cbl:281]
- Affects: retrospec/units/interest-calculation/analysis.md (error-handling messages)
- Impact if unanswered: the mislabeled error message is flagged as an anomaly but its origin (copy-paste vs. intentional reuse) is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-010 - Was the dead ELSE branch at CBACT04C.cbl:219-220 intended as a final flush?
- Status: OPEN
- Unit: interest-calculation
- Context: The PERFORM 1050-UPDATE-ACCOUNT in the ELSE branch at CBACT04C.cbl:219-220 is dead code — the test-before PERFORM UNTIL at line 188 prevents entry when END-OF-FILE = 'Y', so no final flush of the last account's WS-TOTAL-INT ever occurs. Was this ELSE branch intended as a final flush that was misplaced inside the loop, or is the last account supposed to be handled by a downstream process? [app/cbl/CBACT04C.cbl:188, 219-222]
- Affects: retrospec/units/interest-calculation/analysis.md (dead-code / data-integrity anomaly), retrospec/units/interest-calculation/flows.md (loop-exit flow)
- Impact if unanswered: whether the last account losing its accrued interest is a bug or by-design is unresolved — this is the most significant open question for this unit.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-011 - What JCL invokes CBTRN01C?
- Status: OPEN
- Unit: transaction-posting
- Context: No JCL in this unit's file set binds CBTRN01C's DD cards (CUSTOMER-FILE, CARD-FILE, etc.) or executes PGM=CBTRN01C. The program exists but has no identified execution trigger. [app/cbl/CBTRN01C.cbl:155, app/jcl/POSTTRAN.jcl:23]
- Affects: retrospec/units/transaction-posting/flows.md, retrospec/units/transaction-posting/analysis.md
- Impact if unanswered: the execution context and purpose of CBTRN01C's read-only validation pass is unknown; it may be a diagnostic utility or part of a job stream outside this unit.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-012 - What DSN does CUSTOMER-FILE (ASSIGN CUSTFILE) bind to?
- Status: OPEN
- Unit: transaction-posting
- Context: CBTRN01C declares SELECT CUSTOMER-FILE ASSIGN TO CUSTFILE but no JCL DD card in this unit's file set assigns CUSTFILE. [app/cbl/CBTRN01C.cbl:34]
- Affects: retrospec/units/transaction-posting/entities.md, retrospec/units/transaction-posting/data-dictionary.md
- Impact if unanswered: the customer-master DSN binding is unknown; the file is opened but never read by the main loop.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-013 - What DSN does CARD-FILE (ASSIGN CARDFILE) bind to?
- Status: OPEN
- Unit: transaction-posting
- Context: CBTRN01C declares SELECT CARD-FILE ASSIGN TO CARDFILE but no JCL DD card in this unit's file set assigns CARDFILE. [app/cbl/CBTRN01C.cbl:46]
- Affects: retrospec/units/transaction-posting/entities.md, retrospec/units/transaction-posting/data-dictionary.md
- Impact if unanswered: the card-master DSN binding is unknown; the file is opened but never read by the main loop.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-014 - Is DALYTRAN-PROC-TS in the daily feed expected to be populated, or always overwritten?
- Status: OPEN
- Unit: transaction-posting
- Context: CVTRA06Y defines DALYTRAN-PROC-TS (PIC X(26)) in the daily feed record, but CBTRN02C never moves it to TRAN-PROC-TS — it computes a fresh timestamp from FUNCTION CURRENT-DATE instead. Is the feed field expected to carry a value? [app/cpy/CVTRA06Y.cpy:17, app/cbl/CBTRN02C.cbl:437-438]
- Affects: retrospec/units/transaction-posting/data-dictionary.md, retrospec/units/transaction-posting/analysis.md
- Impact if unanswered: whether DALYTRAN-PROC-TS is a feed-provided field or a program-computed field is unclear; the field exists in the feed layout but is ignored by the posting program.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-015 - Is the partial-post scenario (TCATBAL updated, ACCOUNT REWRITE fails) handled downstream?
- Status: OPEN
- Unit: transaction-posting
- Context: When REWRITE of the account record fails (reason 109), the TCATBAL update has already been committed. The reject path is NOT invoked for reason 109 — it is set inside 2000-POST-TRANSACTION after TCATBAL is already updated. Is there a downstream rollback or reconciliation step? [app/cbl/CBTRN02C.cbl:440, 554-559]
- Affects: retrospec/units/transaction-posting/analysis.md, retrospec/units/transaction-posting/flows.md
- Impact if unanswered: a failed account REWRITE leaves the per-category balance updated but the account master unchanged — a data-integrity gap if no downstream correction exists.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-016 - Does COMBTRAN's REPRO replace existing records or add duplicates in the transaction master?
- Status: OPEN
- Unit: transaction-posting
- Context: COMBTRAN's STEP10 REPROs the combined sorted file into AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS without first deleting existing records. Does this replace existing TRAN-ID keys, add duplicates, or fail on duplicate keys? [app/jcl/COMBTRAN.jcl:41-49]
- Affects: retrospec/units/transaction-posting/flows.md, retrospec/units/transaction-posting/analysis.md
- Impact if unanswered: the semantics of COMBTRAN's load into the master are unknown; it could be a full refresh, an additive load, or a no-op on existing keys.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-017 - How is the CICS file name USRSEC bound to the VSAM DSN?
- Status: OPEN
- Unit: authentication-and-session
- Context: The CSD (CICS System Definition) entry that maps the CICS file name USRSEC to the physical VSAM cluster AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS is not in this unit's file set. [app/cbl/COSGN00C.cbl:39, 212] [app/jcl/DUSRSECJ.jcl:64]
- Affects: retrospec/units/authentication-and-session/entities.md, retrospec/units/authentication-and-session/analysis.md
- Impact if unanswered: the CICS-to-VSAM binding for the user-security file is inferred, not confirmed.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-018 - Is the PASSWD DRK attribute sufficient to prevent password disclosure?
- Status: OPEN
- Unit: authentication-and-session
- Context: The BMS map hides typed characters on-screen (DRK), but the password travels in clear text in the BMS input data stream and is upper-cased before comparison. [app/bms/COSGN00.bms:175-180] [app/cbl/COSGN00C.cbl:135-136, 223]
- Affects: retrospec/units/authentication-and-session/analysis.md (credential-check security)
- Impact if unanswered: the true disclosure risk of the clear-text password path is unresolved.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-019 - Are there password complexity or expiration policies enforced outside this program?
- Status: OPEN
- Unit: authentication-and-session
- Context: The seed data shows all admins share PASSWORDA and all users share PASSWORDU, with no visible complexity or rotation mechanism in this unit. [app/jcl/DUSRSECJ.jcl:35-44] [app/cbl/COSGN00C.cbl:223]
- Affects: retrospec/units/authentication-and-session/analysis.md (credential-check security)
- Impact if unanswered: whether password policy exists outside sign-on is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-020 - What happens if SEC-USR-TYPE contains a value other than 'A' or 'U'?
- Status: OPEN
- Unit: authentication-and-session
- Context: The ELSE branch at line 235 routes any non-'A' value to COMEN01C (user menu) without validating it is 'U'. Is there upstream validation of SEC-USR-TYPE when user records are created or modified? [app/cbl/COSGN00C.cbl:230-239] [app/cpy/CSUSR01Y.cpy:22]
- Affects: retrospec/units/authentication-and-session/flows.md (routing logic), retrospec/units/authentication-and-session/analysis.md
- Impact if unanswered: the behavior for invalid SEC-USR-TYPE values is unresolved — it may grant user-menu access to malformed records.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-021 - Does the CICS RECEIVE ever fail, and what happens if it does?
- Status: OPEN
- Unit: authentication-and-session
- Context: The RESP/RESP2 codes from CICS RECEIVE at line 110-115 are captured but never checked — a failed RECEIVE would proceed to validate potentially stale COSGN0AI data. [app/cbl/COSGN00C.cbl:110-130]
- Affects: retrospec/units/authentication-and-session/flows.md (input-receive flow), retrospec/units/authentication-and-session/analysis.md
- Impact if unanswered: the robustness of the input-receive step is unknown; stale-data validation is a potential bug path.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-022 - Why is CDEMO-USER-ID populated before credential validation?
- Status: OPEN
- Unit: authentication-and-session
- Context: CDEMO-USER-ID is set at line 134 (before credential validation) rather than only after successful authentication at line 226. Is there a downstream consumer that relies on CDEMO-USER-ID being pre-populated even on failed authentication paths? [app/cbl/COSGN00C.cbl:132-134, 226]
- Affects: retrospec/units/authentication-and-session/analysis.md (commarea population logic)
- Impact if unanswered: whether the early population is intentional or a bug is unresolved.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-023 - Is there an account lockout or retry-limit mechanism elsewhere in the system?
- Status: OPEN
- Unit: authentication-and-session
- Context: This program allows unlimited retry attempts on failed credentials. [app/cbl/COSGN00C.cbl:241-257]
- Affects: retrospec/units/authentication-and-session/flows.md (error/retry flow), retrospec/units/authentication-and-session/analysis.md
- Impact if unanswered: whether brute-force protection exists outside sign-on is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-024 - Is CCDA-THANK-YOU in COTTL01Y dead code?
- Status: OPEN
- Unit: authentication-and-session
- Context: COTTL01Y defines CCDA-THANK-YOU but COSGN00C uses CCDA-MSG-THANK-YOU from CSMSG01Y instead. Is CCDA-THANK-YOU used by any other program? [app/cpy/COTTL01Y.cpy:23-24] [app/cpy/CSMSG01Y.cpy:18-19] [app/cbl/COSGN00C.cbl:89]
- Affects: retrospec/units/authentication-and-session/analysis.md (dead-code candidate)
- Impact if unanswered: whether CCDA-THANK-YOU is shared or vestigial is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-025 - Are CDEMO-TO-TRANID and CDEMO-TO-PROGRAM expected to be initialized?
- Status: OPEN
- Unit: authentication-and-session
- Context: These commarea fields are not set by COSGN00C. Are they expected to be initialized (e.g., to spaces) before the commarea is passed downstream, or do downstream programs check whether they are populated? [app/cpy/COCOM01Y.cpy:23-24] [app/cbl/COSGN00C.cbl:224-228]
- Affects: retrospec/units/authentication-and-session/analysis.md (commarea contract)
- Impact if unanswered: the initialization contract for TO-TRANID/TO-PROGRAM is unresolved.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-026 - Is WS-TIMESTAMP in CSDAT01Y used by other programs or vestigial?
- Status: OPEN
- Unit: authentication-and-session
- Context: The WS-TIMESTAMP structure in CSDAT01Y (full YYYY-MM-DD HH:MM:SS.SSSSSS format) is not used by COSGN00C. Is it used by other programs that include CSDAT01Y? [app/cpy/CSDAT01Y.cpy:42-55] [app/cbl/COSGN00C.cbl:179]
- Affects: retrospec/units/authentication-and-session/analysis.md (dead-code candidate)
- Impact if unanswered: whether WS-TIMESTAMP is shared or vestigial is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_
