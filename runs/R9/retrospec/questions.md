# RetroSpec — open questions

Open-question lifecycle per `.specify/extensions/retrospec/commands/questions.md`.
Answers are written by a human under `Answer:`; status then moves to ANSWERED
and `/speckit.retrospec.questions integrate` flows them back into the artifacts.

## Q-001 - What are the semantics of the run parameter PARM-DATE = '2022071800' — is it YYYYMMDD + a 2-digit suffix (hour? sequence?), and is INTCALC guaranteed to run at most once per distinct parameter value?
- Status: OPEN
- Context: Transaction ids are `PARM-DATE` ++ a run-local counter with no other uniqueness component, so two runs sharing a parameter produce colliding `TRAN-ID`s. [app/cbl/CBACT04C.cbl:176-178] [app/cbl/CBACT04C.cbl:474-480], [app/jcl/INTCALC.jcl:22]
- Affects: retrospec/units/interest-calculation/ (unit analysis; specs not yet written)
- Impact if unanswered: uniqueness semantics of generated transaction ids stay ○; a rewrite cannot decide whether it must add a run identifier.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-002 - Which upstream job/program builds AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS, and are its (TRANCAT-TYPE-CD, TRANCAT-CD) values guaranteed to stay within the 17 seed combinations per group?
- Status: OPEN
- Context: `CBACT04C` survives a group lookup miss only if the `DEFAULT` group covers the same (type, cat); otherwise the batch abends. [app/jcl/INTCALC.jcl:27-28], [app/cbl/CBACT04C.cbl:443-459], [app/data/ASCII/discgrp.txt:1-51]
- Affects: retrospec/units/interest-calculation/ (unit analysis; specs not yet written)
- Impact if unanswered: the input contract of the interest batch stays ○; the abend-on-unknown-category risk is unassessed.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-003 - Do account-master ACCT-GROUP-ID values match the seeded disclosure group ids (A000000000, DEFAULT, ZEROAPR, all 10 characters), or do real accounts carry a different format so that every lookup falls through to the DEFAULT group?
- Status: OPEN
- Context: The account master layout and seed accounts belong to another unit. [app/cbl/CBACT04C.cbl:210] [app/cbl/CBACT04C.cbl:436-439], [app/data/ASCII/discgrp.txt:1-51]
- Affects: retrospec/units/interest-calculation/ (unit analysis; specs not yet written)
- Impact if unanswered: which rate actually applies to real accounts stays ○; the whole rate path may silently reduce to the DEFAULT rows.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-004 - Is transaction category '05' under type '01' the canonical "interest" category, and do generated interest transactions (written as type '01' / category '05') flow back into TCATBALF category balances?
- Status: OPEN
- Context: No disclosure-group rate row exists for `(01, 0005)` in the seed, so a round trip would make the next run's rate lookup miss and — with no `DEFAULT` row for it either — abend. [app/cbl/CBACT04C.cbl:482-483], [app/data/ASCII/discgrp.txt:1-4]
- Affects: retrospec/units/interest-calculation/ (unit analysis; specs not yet written)
- Impact if unanswered: whether interest compounds into the next run stays ○; a rewrite may repeat or drop an intended compounding step.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-005 - 1400-COMPUTE-FEES is a stub ("* To be implemented") but is performed for every rate-bearing row — was fee logic planned, and does any downstream consumer depend on fees existing in the SYSTRAN output?
- Status: OPEN
- Context: [app/cbl/CBACT04C.cbl:216] [app/cbl/CBACT04C.cbl:518-520]
- Affects: retrospec/units/interest-calculation/ (unit analysis; specs not yet written)
- Impact if unanswered: whether a rewrite owes a fee step stays ○; downstream consumers of `SYSTRAN` are undesigned for.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-006 - Is app/data/EBCDIC/AWS.M2.CARDDEMO.DISCGRP.PS (the flat file REPRO'd into the VSAM by DISCGRP.jcl STEP15) byte-equivalent to app/data/ASCII/discgrp.txt?
- Status: OPEN
- Context: The EBCDIC image is outside this unit's packet and was not read. [app/jcl/DISCGRP.jcl:54-61], [app/data/ASCII/discgrp.txt:1-51]
- Affects: retrospec/units/interest-calculation/ (unit analysis; specs not yet written)
- Impact if unanswered: the effective seeded rates stay ○ — the analysis describes the ASCII seed, the batch may load different rows.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-007 - The ACCTFILE DD is allocated DISP=SHR while CBACT04C opens it I-O and REWRITEs account records after a long read-to-rewrite window; is the online (CICS) region expected to update the same records concurrently, and is the resulting lost-update window accepted operationally?
- Status: OPEN
- Context: [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:291] [app/cbl/CBACT04C.cbl:350-356]
- Affects: retrospec/units/interest-calculation/ (unit analysis; specs not yet written)
- Impact if unanswered: the concurrency contract between batch and online regions stays ○; a rewrite must guess its locking behavior.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-008 - Is `CBTRN01C` dead code, or is it a manually-run diagnostic still used by operations? No invoker exists anywhere in the corpus, yet it duplicates the posting program's header comment. Should it be decommissioned or archived?
- Status: OPEN
- Context: [app/cbl/CBTRN01C.cbl:5], [app/jcl/POSTTRAN.jcl:23]
- Affects: retrospec/units/transaction-posting/ (unit analysis; specs not yet written)
- Impact if unanswered: whether a rewrite owes a standalone verification pass stays ○; duplicated validation logic could be wrongly kept or silently dropped.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-009 - Does `OPEN OUTPUT TRANSACT-FILE` on the existing `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (allocated `DISP=SHR`) preserve the cluster's existing records and append (duplicate `TRAN-ID` → file status `'22'` → abend path), or does it empty/replace the dataset? The `COMBTRAN` → `POSTTRAN` daily sequence only makes sense if prior records survive — needs a z/OS VSAM semantics ruling.
- Status: OPEN
- Context: [app/cbl/CBTRN02C.cbl:256], [app/jcl/POSTTRAN.jcl:28-29], [app/jcl/COMBTRAN.jcl:43-48]
- Affects: retrospec/units/transaction-posting/ (unit analysis; specs not yet written)
- Impact if unanswered: the transaction master's append-vs-replace semantics stay ○; a rewrite cannot decide whether posting must merge against existing transactions.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-010 - What is the operational job sequence of the daily cycle (`TRANBKP`? → `COMBTRAN` → `POSTTRAN`, with `INTCALC` feeding `SYSTRAN`), and where does `TRANFILE.jcl` (full cluster re-create from `DALYTRAN.PS.INIT`) belong — one-time provisioning or a recurring step? Nothing in this unit declares the schedule or ordering, and `COMBTRAN`'s `REPRO` assumes the master does not already contain the combined records.
- Status: OPEN
- Context: [app/jcl/COMBTRAN.jcl:24-26], [app/jcl/POSTTRAN.jcl:23], [app/jcl/TRANFILE.jcl:49]
- Affects: retrospec/units/transaction-posting/ (unit analysis; specs not yet written)
- Impact if unanswered: the daily orchestration contract stays ○; a rewrite cannot safely order the combine → post → backup steps or reproduce the provisioning job's role.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-011 - Who produces `AWS.M2.CARDDEMO.DALYTRAN.PS`, and what is the exact format of `DALYTRAN-ORIG-TS` (X(26))? The expiry validation compares `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` as a string compare, so both sides must be `YYYY-MM-DD`-prefixed for the decision to be correct; `ACCT-EXPIRAION-DATE`'s PIC lives in `CVACT01Y` (outside this unit).
- Status: OPEN
- Context: [app/cbl/CBTRN02C.cbl:414], [app/jcl/POSTTRAN.jcl:30-31]
- Affects: retrospec/units/transaction-posting/ (unit analysis; specs not yet written)
- Impact if unanswered: the daily feed's input contract stays ○; the expiry validation may be comparing incompatible string formats and silently passing expired cards.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-012 - Is the account-master `REWRITE` `INVALID KEY` (validation reason 109) being set but never consumed — posting continues, the transaction record is still written, no display/reject/abend — intended behavior or a defect?
- Status: OPEN
- Context: [app/cbl/CBTRN02C.cbl:554-559], [app/cbl/CBTRN02C.cbl:442]
- Affects: retrospec/units/transaction-posting/ (unit analysis; specs not yet written)
- Impact if unanswered: the posting failure semantics stay ○; a rewrite cannot tell whether a failed account update must fail the transaction or be recorded and skipped.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-013 - What is the CICS resource `CXACAIX` (used in `CEMT SET FIL(CXACAIX ) CLO/OPE` alongside `TRANSACT`)? Presumably the FCT entry for `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH`, but the FCT definitions are outside this unit.
- Status: OPEN
- Context: [app/jcl/TRANFILE.jcl:26-27], [app/jcl/TRANFILE.jcl:120-121]
- Affects: retrospec/units/transaction-posting/ (unit analysis; specs not yet written)
- Impact if unanswered: which CICS resources the provisioning job toggles stays ○; a rewrite of the provisioning step cannot name its file resources.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-014 - What CICS resource definitions bind transaction `CC00` to program `COSGN00C` (PCT/RDO), and the file name `USRSEC` to the physical cluster `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (FCT)? Neither definition is in the corpus packet; the sign-on flow depends on both.
- Status: OPEN
- Context: The program drives itself as transaction `CC00` and opens the CICS file `USRSEC`; neither binding exists in this unit's sources. [app/cbl/COSGN00C.cbl:37], [app/cbl/COSGN00C.cbl:39], [app/jcl/DUSRSECJ.jcl:64]
- Affects: retrospec/units/authentication-and-session/ (unit analysis; specs not yet written)
- Impact if unanswered: the sign-on flow's transaction and file resource bindings stay ○; a rewrite cannot name its CICS resource definitions from the corpus alone.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-015 - Do `COADM01C` and `COMEN01C` (the `XCTL` targets) re-validate `CDEMO-USER-TYPE` before acting on it, or do they trust the commarea byte this program copies from `SEC-USR-TYPE`? The admin/user split is decided here and never re-checked in this packet.
- Status: OPEN
- Context: The user type is copied from the security record into the commarea and the menu program is chosen by it; the targets are outside this packet. [app/cbl/COSGN00C.cbl:224-239]
- Affects: retrospec/units/authentication-and-session/ (unit analysis; specs not yet written)
- Impact if unanswered: the trust boundary of the admin/user split stays ○; a rewrite cannot decide whether routing on a commarea byte without re-validation is a security defect.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-016 - Is the credential policy intentional demo looseness or an oversight: both id and password are case-folded with `FUNCTION UPPER-CASE` before comparison, and all ten seeded accounts share the literal password `PASSWORD`?
- Status: OPEN
- Context: Both `WS-USER-ID` and `WS-USER-PWD` are upper-cased before the file read; every seed record carries the same 8-byte password. [app/cbl/COSGN00C.cbl:132-136], [app/jcl/DUSRSECJ.jcl:35-44]
- Affects: retrospec/units/authentication-and-session/ (unit analysis; specs not yet written)
- Impact if unanswered: the intended strength of the credential check stays ○; a rewrite cannot decide whether case-sensitivity or a real password policy is a requirement.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-017 - Is an external sign-on control (RACF, CICS transaction security, or an operations monitor) expected around this screen? The program has no failure counter, delay, or lockout — a wrong password simply re-prompts indefinitely.
- Status: OPEN
- Context: The invalid-credential path re-sends the map with an error message and no state accumulates; there is no lockout anywhere in the program. [app/cbl/COSGN00C.cbl:241-256]
- Affects: retrospec/units/authentication-and-session/ (unit analysis; specs not yet written)
- Impact if unanswered: the brute-force exposure of the sign-on screen stays ○; a rewrite cannot decide whether throttling or lockout must be designed in.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-018 - Who writes `CDEMO-TO-TRANID` and `CDEMO-TO-PROGRAM`? They are declared in the commarea this unit owns but no statement in this unit assigns them; the routing convention they imply (target transaction/program) has no producer here.
- Status: OPEN
- Context: The two routing fields are declared in the commarea copybook; no `MOVE` to either exists in `COSGN00C`. [app/cpy/COCOM01Y.cpy:23-24]
- Affects: retrospec/units/authentication-and-session/ (unit analysis; specs not yet written)
- Impact if unanswered: the producer of the commarea's routing fields stays ○; the session handoff contract is incomplete for any consumer that relies on them.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-019 - What do `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO` and `CDEMO-MORE-INFO` contain on the first `XCTL` after sign-on? `COSGN00C` initializes only `CDEMO-GENERAL-INFO` before handing the commarea over, so the subgroups travel in their task-initial working-storage state (no `VALUE`/`MOVE` initializes them in this unit's source).
- Status: OPEN
- Context: Only the general-info group is initialized before the `XCTL` handoff; the four subgroups have no initializer in this unit. [app/cbl/COSGN00C.cbl:224-239], [app/cpy/COCOM01Y.cpy:32-44]
- Affects: retrospec/units/authentication-and-session/ (unit analysis; specs not yet written)
- Impact if unanswered: the initial commarea state at menu entry stays ○; a rewrite cannot decide whether the subgroups must be zero-initialized before the handoff.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-020 - The corpus ships `app/data/EBCDIC/AWS.M2.CARDDEMO.USRSEC.PS` (per `retrospec/ledger/units.json`); is it byte-identical to the `DUSRSECJ` in-stream seed data, and is `DUSRSECJ` one-time provisioning or re-run on deployment?
- Status: OPEN
- Context: `STEP01` writes the ten seed records from in-stream data and `IDCAMS` REPROs them into the KSDS; the shipped EBCDIC dataset is not referenced by this job. [app/jcl/DUSRSECJ.jcl:32-52]
- Affects: retrospec/units/authentication-and-session/ (unit analysis; specs not yet written)
- Impact if unanswered: the user-security seed data's provenance stays ○; a rewrite cannot decide whether the shipped EBCDIC dataset or the in-stream cards are authoritative.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_
