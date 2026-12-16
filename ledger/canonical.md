# Canonical registry

Verbatim names across all excavated units, merged from each unit's
`entities.md` at its excavation checkpoint. Names are never renamed to resolve
a conflict; a conflict is recorded here.

# Entities

## interest-calculation

- `CBACT04C` — batch COBOL interest calculator program [app/cbl/CBACT04C.cbl:23]
- `INTCALC` — JCL job that runs `CBACT04C` ("INTEREST CALCULATOR") [app/jcl/INTCALC.jcl:1-2] [app/jcl/INTCALC.jcl:22]
- `DISCGRP` — JCL job that provisions the disclosure-group VSAM file [app/jcl/DISCGRP.jcl:1]
- `TRAN-CAT-BAL-RECORD` — transaction category balance record (RECLN = 50) [app/cpy/CVTRA01Y.cpy:4]
- `TRAN-CAT-KEY` — composite key of the balance record [app/cpy/CVTRA01Y.cpy:5]
- `TRANCAT-ACCT-ID` — account id in the balance record (`PIC 9(11)`) [app/cpy/CVTRA01Y.cpy:6]
- `TRANCAT-TYPE-CD` — transaction type code (`PIC X(02)`) [app/cpy/CVTRA01Y.cpy:7]
- `TRANCAT-CD` — transaction category code (`PIC 9(04)`) [app/cpy/CVTRA01Y.cpy:8]
- `TRAN-CAT-BAL` — category balance (`PIC S9(09)V99`) [app/cpy/CVTRA01Y.cpy:9]
- `DIS-GROUP-RECORD` — disclosure group record (RECLN = 50) [app/cpy/CVTRA02Y.cpy:4]
- `DIS-GROUP-KEY` — composite key of the disclosure record [app/cpy/CVTRA02Y.cpy:5]
- `DIS-ACCT-GROUP-ID` — account group id (`PIC X(10)`) [app/cpy/CVTRA02Y.cpy:6]
- `DIS-TRAN-TYPE-CD` — transaction type code (`PIC X(02)`) [app/cpy/CVTRA02Y.cpy:7]
- `DIS-TRAN-CAT-CD` — transaction category code (`PIC 9(04)`) [app/cpy/CVTRA02Y.cpy:8]
- `DIS-INT-RATE` — annual interest rate percent (`PIC S9(04)V99`) [app/cpy/CVTRA02Y.cpy:9]
- `FD-TRAN-CAT-BAL-RECORD` — TCATBALF file record [app/cbl/CBACT04C.cbl:62]
- `FD-TRAN-CAT-KEY` — TCATBALF VSAM record key [app/cbl/CBACT04C.cbl:63]
- `FD-FD-TRAN-CAT-DATA` — opaque TCATBALF data area [app/cbl/CBACT04C.cbl:67]
- `FD-XREFFILE-REC` — card/account cross-reference file record [app/cbl/CBACT04C.cbl:70]
- `FD-XREF-CARD-NUM` — xref primary key, card number [app/cbl/CBACT04C.cbl:71]
- `FD-XREF-CUST-NUM` — xref customer number [app/cbl/CBACT04C.cbl:72]
- `FD-XREF-ACCT-ID` — xref alternate key, account id [app/cbl/CBACT04C.cbl:73]
- `FD-DISCGRP-REC` — disclosure-group file record [app/cbl/CBACT04C.cbl:77]
- `FD-DISCGRP-KEY` — disclosure-group VSAM record key [app/cbl/CBACT04C.cbl:78]
- `FD-DISCGRP-DATA` — opaque disclosure data area [app/cbl/CBACT04C.cbl:82]
- `FD-ACCTFILE-REC` — account master file record [app/cbl/CBACT04C.cbl:85]
- `FD-ACCT-ID` — account master record key [app/cbl/CBACT04C.cbl:86]
- `FD-ACCT-DATA` — opaque account data area; name reused with length X(334) in the transaction FD [app/cbl/CBACT04C.cbl:87] [app/cbl/CBACT04C.cbl:92]
- `FD-TRANFILE-REC` — output transaction file record [app/cbl/CBACT04C.cbl:90]
- `FD-TRANS-ID` — output transaction id field (`PIC X(16)`) [app/cbl/CBACT04C.cbl:91]
- `TCATBAL-FILE` / `TCATBALF` — indexed balance file connector / DD [app/cbl/CBACT04C.cbl:28-32], [app/jcl/INTCALC.jcl:27-28]
- `XREF-FILE` / `XREFFILE` — indexed cross-reference connector / DD [app/cbl/CBACT04C.cbl:34-39], [app/jcl/INTCALC.jcl:29-30]
- `XREFFIL1` — DD for the xref alternate-index path [app/jcl/INTCALC.jcl:31-32]
- `ACCOUNT-FILE` / `ACCTFILE` — indexed account master connector / DD [app/cbl/CBACT04C.cbl:41-45], [app/jcl/INTCALC.jcl:33-34]
- `DISCGRP-FILE` / `DISCGRP` — indexed disclosure-group connector / DD [app/cbl/CBACT04C.cbl:47-51], [app/jcl/INTCALC.jcl:35-36]
- `TRANSACT-FILE` / `TRANSACT` — sequential output transaction connector / DD [app/cbl/CBACT04C.cbl:53-56], [app/jcl/INTCALC.jcl:37-41]
- `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` — disclosure-group KSDS (defined and loaded by the `DISCGRP` job) [app/jcl/DISCGRP.jcl:25-49] [app/jcl/DISCGRP.jcl:61]
- `AWS.M2.CARDDEMO.DISCGRP.PS` — disclosure-group seed flat file REPRO'd into the KSDS [app/jcl/DISCGRP.jcl:56-57] [app/jcl/DISCGRP.jcl:61]
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — transaction category balance KSDS (input) [app/jcl/INTCALC.jcl:27-28]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card/account xref KSDS (input) [app/jcl/INTCALC.jcl:29-30]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` — xref alternate-index path dataset [app/jcl/INTCALC.jcl:31-32]
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master KSDS (input + rewrite) [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:356]
- `AWS.M2.CARDDEMO.SYSTRAN` — generation data group receiving the interest transactions as `(+1)` [app/jcl/INTCALC.jcl:41]
- `A000000000` — disclosure seed account group id (rates 15.00 / 25.00 / 0.00) [app/data/ASCII/discgrp.txt:1-17]
- `DEFAULT` — fallback disclosure group id literal moved into the key on lookup miss [app/cbl/CBACT04C.cbl:437]; seed rows `DEFAULT   ` [app/data/ASCII/discgrp.txt:18-34]
- `ZEROAPR` — zero-rate disclosure seed group id [app/data/ASCII/discgrp.txt:35-51]
- `EXTERNAL-PARMS` — linkage parameter group (`PARM-LENGTH`, `PARM-DATE`) [app/cbl/CBACT04C.cbl:176-178]
- `WS-MONTHLY-INT` — computed monthly interest per balance row [app/cbl/CBACT04C.cbl:168] [app/cbl/CBACT04C.cbl:464-465]
- `WS-TOTAL-INT` — accumulated interest per account, posted on account switch [app/cbl/CBACT04C.cbl:169] [app/cbl/CBACT04C.cbl:352] [app/cbl/CBACT04C.cbl:467]
- `WS-TRANID-SUFFIX` — run-local 6-digit transaction-id counter [app/cbl/CBACT04C.cbl:173] [app/cbl/CBACT04C.cbl:474-477]
- `DB2-FORMAT-TS` — assembled DB2-style timestamp (26 chars) [app/cbl/CBACT04C.cbl:150] [app/cbl/CBACT04C.cbl:613-624]

Cross-unit (referenced by `CBACT04C`, layouts owned elsewhere — to be merged under their owning units):

- `ACCOUNT-RECORD` — account master layout (`COPY CVACT01Y`) [app/cbl/CBACT04C.cbl:112]
- `CARD-XREF-RECORD` — card/account xref layout (`COPY CVACT03Y`) [app/cbl/CBACT04C.cbl:102]
- `TRAN-RECORD` — transaction layout written to `SYSTRAN` (`COPY CVTRA05Y`) [app/cbl/CBACT04C.cbl:117] (owner excavated: `## transaction-posting` below)
- `CVACT01Y` / `CVACT03Y` / `CVTRA05Y` — copybooks included by `CBACT04C`, owned by other units [app/cbl/CBACT04C.cbl:102] [app/cbl/CBACT04C.cbl:112] [app/cbl/CBACT04C.cbl:117] (`CVTRA05Y` owner excavated: `## transaction-posting` below)

## transaction-posting

- `CBTRN01C` — batch COBOL daily-transaction verification pass; no invoker found in the corpus [app/cbl/CBTRN01C.cbl:23]
- `CBTRN02C` — batch COBOL daily transaction validation and posting engine [app/cbl/CBTRN02C.cbl:23]
- `POSTTRAN` — JCL job that runs `CBTRN02C` [app/jcl/POSTTRAN.jcl:1] [app/jcl/POSTTRAN.jcl:23]
- `COMBTRAN` — JCL job: sorts backup + system transactions into `TRANSACT.COMBINED(+1)` and REPROs them into the transaction master [app/jcl/COMBTRAN.jcl:1] [app/jcl/COMBTRAN.jcl:48]
- `DALYREJS` — JCL job that defines the rejects GDG [app/jcl/DALYREJS.jcl:1] [app/jcl/DALYREJS.jcl:24-28]
- `TRANFILE` — JCL job: CICS close → delete → define → seed → AIX/path/build → CICS open of the transaction master [app/jcl/TRANFILE.jcl:1] [app/jcl/TRANFILE.jcl:49]
- `TRANIDX` — JCL job: standalone AIX + path + BLDINDEX on the transaction master [app/jcl/TRANIDX.jcl:1] [app/jcl/TRANIDX.jcl:25]
- `CVTRA05Y` — transaction record copybook (RECLN = 350) [app/cpy/CVTRA05Y.cpy:2-4] (copybook owned here; referenced as cross-unit by interest-calculation)
- `TRAN-RECORD` — transaction master record laid out by `CVTRA05Y` [app/cpy/CVTRA05Y.cpy:4] (ownership claimed by this unit)
- `CVTRA06Y` — daily transaction record copybook (RECLN = 350) [app/cpy/CVTRA06Y.cpy:2-4]
- `DALYTRAN-RECORD` — daily transaction record laid out by `CVTRA06Y` [app/cpy/CVTRA06Y.cpy:4]
- `DALYTRAN-FILE` / `DALYTRAN` — sequential daily-transaction connector / DD [app/cbl/CBTRN02C.cbl:29-32]
- `FD-TRAN-RECORD` — DALYTRAN FD record (`FD-TRAN-ID` X(16), `FD-CUST-DATA` X(334)) [app/cbl/CBTRN02C.cbl:67-69]
- `TRANSACT-FILE` / `TRANFILE` — indexed transaction-master connector / DD, key `FD-TRANS-ID` [app/cbl/CBTRN02C.cbl:34-38]
- `FD-TRANFILE-REC` — transaction-master FD record (`FD-TRANS-ID` X(16), `FD-ACCT-DATA` X(334)) [app/cbl/CBTRN02C.cbl:72-74] (same name declared in interest-calculation — mirror layout, different program)
- `XREF-FILE` / `XREFFILE` — indexed card-xref connector / DD, key `FD-XREF-CARD-NUM` [app/cbl/CBTRN02C.cbl:40-44] (same name declared in interest-calculation)
- `FD-XREFFILE-REC` — xref FD record (`FD-XREF-CARD-NUM` X(16), `FD-XREF-DATA` X(34)) [app/cbl/CBTRN02C.cbl:77-79] (same name declared in interest-calculation)
- `ACCOUNT-FILE` / `ACCTFILE` — indexed account-master connector / DD, key `FD-ACCT-ID` [app/cbl/CBTRN02C.cbl:51-55] (same name declared in interest-calculation)
- `FD-ACCTFILE-REC` — account-master FD record (`FD-ACCT-ID` 9(11), `FD-ACCT-DATA` X(289)) [app/cbl/CBTRN02C.cbl:87-89] (same name declared in interest-calculation)
- `TCATBAL-FILE` / `TCATBALF` — indexed category-balance connector / DD, key `FD-TRAN-CAT-KEY` [app/cbl/CBTRN02C.cbl:57-61] (same name declared in interest-calculation)
- `FD-TRAN-CAT-BAL-RECORD` — TCATBALF FD record (50 bytes) [app/cbl/CBTRN02C.cbl:92-97] (same name declared in interest-calculation — identical mirror, different program)
- `DALYREJS-FILE` / `DALYREJS` — sequential rejects connector / DD (output) [app/cbl/CBTRN02C.cbl:46-49]
- `FD-REJS-RECORD` — rejects FD record (`FD-REJECT-RECORD` X(350), `FD-VALIDATION-TRAILER` X(80)) [app/cbl/CBTRN02C.cbl:82-84]
- `CUSTOMER-FILE` / `CUSTFILE` — customer connector / DD (CBTRN01C only; opened, never read) [app/cbl/CBTRN01C.cbl:34-38] [app/cbl/CBTRN01C.cbl:273]
- `FD-CUSTFILE-REC` — customer FD record (`FD-CUST-ID` 9(09), `FD-CUST-DATA` X(491)) [app/cbl/CBTRN01C.cbl:72-74]
- `CARD-FILE` / `CARDFILE` — card connector / DD (CBTRN01C only; opened, never read) [app/cbl/CBTRN01C.cbl:46-50] [app/cbl/CBTRN01C.cbl:309]
- `FD-CARDFILE-REC` — card FD record (`FD-CARD-NUM` X(16), `FD-CARD-DATA` X(134)) [app/cbl/CBTRN01C.cbl:82-84]
- `REJECT-RECORD` — 430-byte reject buffer (`REJECT-TRAN-DATA` X(350), `VALIDATION-TRAILER` X(80)) [app/cbl/CBTRN02C.cbl:176-178]
- `WS-VALIDATION-TRAILER` — reject trailer (`WS-VALIDATION-FAIL-REASON` 9(04), `WS-VALIDATION-FAIL-REASON-DESC` X(76)) [app/cbl/CBTRN02C.cbl:180-182]
- `WS-COUNTERS` — `WS-TRANSACTION-COUNT` 9(09), `WS-REJECT-COUNT` 9(09), `WS-TEMP-BAL` S9(09)V99 [app/cbl/CBTRN02C.cbl:184-187]
- `WS-CREATE-TRANCAT-REC` — TCATBAL create flag X(01) (`'N'`/`'Y'`) [app/cbl/CBTRN02C.cbl:190]
- `COBOL-TS` — 21-byte current-date buffer (`COB-YYYY`…`COB-REST`) [app/cbl/CBTRN02C.cbl:150-158]
- `DB2-FORMAT-TS` — assembled DB2-style timestamp (26 chars) [app/cbl/CBTRN02C.cbl:159-174] (same construction as interest-calculation's, different program)
- `APPL-RESULT` — result switch S9(9) COMP with 88s `APPL-AOK`/`APPL-EOF` [app/cbl/CBTRN02C.cbl:142-144] [app/cbl/CBTRN01C.cbl:142-144]
- `IO-STATUS` / `IO-STATUS-04` / `TWO-BYTES-BINARY` — file-status display helpers [app/cbl/CBTRN02C.cbl:131-140] [app/cbl/CBTRN01C.cbl:129-140]
- `END-OF-FILE` — CBTRN02C EOF flag [app/cbl/CBTRN02C.cbl:146]; `END-OF-DAILY-TRANS-FILE` — CBTRN01C EOF flag [app/cbl/CBTRN01C.cbl:146]
- `WS-MISC-VARIABLES` — `WS-XREF-READ-STATUS`, `WS-ACCT-READ-STATUS` 9(04) (CBTRN01C) [app/cbl/CBTRN01C.cbl:149-151]
- `ABCODE` / `TIMING` — `CEE3ABD` operands [app/cbl/CBTRN01C.cbl:147-148] [app/cbl/CBTRN02C.cbl:147-148]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — transaction master KSDS (`KEYS(16 0)`, `RECORDSIZE(350 350)`, `SHAREOPTIONS(2 3)`, `ERASE`) [app/jcl/TRANFILE.jcl:49-62]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` — processed-timestamp alternate index (`KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE`) [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANIDX.jcl:25-34]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` — AIX path dataset [app/jcl/TRANFILE.jcl:99-101] [app/jcl/TRANIDX.jcl:42-44]
- `AWS.M2.CARDDEMO.DALYREJS` — rejects generation data group (`LIMIT(5)`, `SCRATCH`) [app/jcl/DALYREJS.jcl:24-28]
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED` — combined-transaction GDG written `(+1)` by the SORT step [app/jcl/COMBTRAN.jcl:37]
- `AWS.M2.CARDDEMO.DALYTRAN.PS` — daily transaction input (sequential) [app/jcl/POSTTRAN.jcl:30-31]
- `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — initial seed flat file REPRO'd into the master [app/jcl/TRANFILE.jcl:69-70]
- `AWS.M2.CARDDEMO.TRANSACT.BKUP` — master backup GDG, read `(0)` by `COMBTRAN`; producer outside this unit [app/jcl/COMBTRAN.jcl:23-24]
- `AWS.M2.CARDDEMO.SYSTRAN` — system-transaction GDG, read `(0)` by `COMBTRAN` (written `(+1)` by interest-calculation) [app/jcl/COMBTRAN.jcl:25-26]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card/account xref KSDS (input) [app/jcl/POSTTRAN.jcl:32-33] (also registered under interest-calculation)
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master KSDS (input + rewrite) [app/jcl/POSTTRAN.jcl:39-40] (also registered under interest-calculation)
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — category-balance KSDS (read/create/rewrite) [app/jcl/POSTTRAN.jcl:41-42] (also registered under interest-calculation)
- `AWS.M2.CARDDEMO.LOADLIB` — load library (`STEPLIB`) [app/jcl/POSTTRAN.jcl:24-25]
- `AWSHJ1` — volume for the master cluster and AIX [app/jcl/TRANFILE.jcl:51] [app/jcl/TRANFILE.jcl:88]
- `TRAN-ID` — SYMNAMES sort symbol `TRAN-ID,1,16,CH` in `COMBTRAN` [app/jcl/COMBTRAN.jcl:28]

Cross-unit (referenced by `CBTRN01C`/`CBTRN02C`, layouts owned elsewhere — to be merged under their owning units):

- `ACCOUNT-RECORD` — account master layout (`COPY CVACT01Y`); fields used for expiry validation and posting [app/cbl/CBTRN02C.cbl:403-414] [app/cbl/CBTRN02C.cbl:547-552] (already registered as cross-unit under interest-calculation)
- `CARD-XREF-RECORD` — card/account xref layout (`COPY CVACT03Y`); fields used for card→account resolution [app/cbl/CBTRN02C.cbl:382-394] (already registered as cross-unit under interest-calculation)
- `TRAN-CAT-BAL-RECORD` — category-balance layout (`COPY CVTRA01Y`), owned by interest-calculation [app/cbl/CBTRN02C.cbl:474]
- `CARD-RECORD` — card layout (`COPY CVACT02Y`), `COPY`d but unused (CBTRN01C) [app/cbl/CBTRN01C.cbl:114]
- `CUSTOMER-RECORD` — customer layout (`COPY CVCUS01Y`), `COPY`d but unused (CBTRN01C) [app/cbl/CBTRN01C.cbl:104]
- `CICSAWSA` / `TRANSACT` / `CXACAIX` — CICS region and file resource names in `CEMT` commands (FCT definitions out of packet) [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:120-121]

No conflicts requiring a conflict entry: names shared with interest-calculation are duplicate declarations across programs with identical or mirror layouts (per this unit's reconciliation); nothing was renamed.

## authentication-and-session

- `COSGN00C` — CICS COBOL sign-on screen program [app/cbl/COSGN00C.cbl:23]
- `CC00` — CICS transaction id literal driving the pseudo-conversation [app/cbl/COSGN00C.cbl:37] [app/cbl/COSGN00C.cbl:99]
- `COSGN00` — BMS mapset (`DFHMSD`); the same token names the compiled map copybook (`COPY COSGN00`) and the `MAPSET('COSGN00')` operand of `SEND`/`RECEIVE` — the standard BMS mapset/copybook pairing, recorded, not renamed [app/bms/COSGN00.bms:19] [app/cbl/COSGN00C.cbl:50] [app/cbl/COSGN00C.cbl:112-113] [app/cbl/COSGN00C.cbl:153-154]
- `COSGN0A` — BMS map (`DFHMDI`, 24×80) [app/bms/COSGN00.bms:26-28]
- `COSGN0AI` — generated map input structure [app/cpy-bms/COSGN00.CPY:17]
- `COSGN0AO` — generated map output structure, `REDEFINES COSGN0AI` [app/cpy-bms/COSGN00.CPY:85]
- `USERID` / `PASSWD` / `ERRMSG` / `TRNNAME` / `PGMNAME` / `TITLE01` / `TITLE02` / `CURDATE` / `CURTIME` / `APPLID` / `SYSID` — BMS map fields of `COSGN0A` [app/bms/COSGN00.bms:34-93] [app/bms/COSGN00.bms:156-200]
- `COCOM01Y` — commarea copybook (`CARDDEMO-COMMAREA`), the shared CICS session context [app/cbl/COSGN00C.cbl:48] [app/cpy/COCOM01Y.cpy:19]
- `COTTL01Y` — screen-title copybook (`CCDA-SCREEN-TITLE`) [app/cbl/COSGN00C.cbl:52] [app/cpy/COTTL01Y.cpy:17]
- `CSDAT01Y` — current date/time copybook (`WS-DATE-TIME`) [app/cbl/COSGN00C.cbl:53] [app/cpy/CSDAT01Y.cpy:17]
- `CSMSG01Y` — common-messages copybook (`CCDA-COMMON-MESSAGES`) [app/cbl/COSGN00C.cbl:54] [app/cpy/CSMSG01Y.cpy:17]
- `CSUSR01Y` — user/security record copybook (`SEC-USER-DATA`) [app/cbl/COSGN00C.cbl:55] [app/cpy/CSUSR01Y.cpy:17]
- `SEC-USER-DATA` — 80-byte user/security record; key `SEC-USR-ID`; fields `SEC-USR-ID`, `SEC-USR-FNAME`, `SEC-USR-LNAME`, `SEC-USR-PWD`, `SEC-USR-TYPE`, `SEC-USR-FILLER` [app/cpy/CSUSR01Y.cpy:17-23]
- `CARDDEMO-COMMAREA` — 160-byte session commarea; groups `CDEMO-GENERAL-INFO`, `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO`, `CDEMO-MORE-INFO`; 88s `CDEMO-USRTYP-ADMIN`/`CDEMO-USRTYP-USER`, `CDEMO-PGM-ENTER`/`CDEMO-PGM-REENTER` [app/cpy/COCOM01Y.cpy:20-44]
- `WS-VARIABLES` — `COSGN00C` working storage (`WS-PGMNAME`, `WS-TRANID`, `WS-MESSAGE`, `WS-USRSEC-FILE`, `WS-ERR-FLG` + 88s `ERR-FLG-ON`/`ERR-FLG-OFF`, `WS-RESP-CD`, `WS-REAS-CD`, `WS-USER-ID`, `WS-USER-PWD`) [app/cbl/COSGN00C.cbl:35-46]
- `WS-DATE-TIME` — date/time staging (`WS-CURDATE-DATA`, `WS-CURDATE-MM-DD-YY`, `WS-CURTIME-HH-MM-SS`, `WS-TIMESTAMP`) [app/cpy/CSDAT01Y.cpy:17-55]
- `CCDA-SCREEN-TITLE` — `CCDA-TITLE01`, `CCDA-TITLE02`, `CCDA-THANK-YOU` (dead in this unit) [app/cpy/COTTL01Y.cpy:17-24]
- `CCDA-COMMON-MESSAGES` — `CCDA-MSG-THANK-YOU`, `CCDA-MSG-INVALID-KEY` [app/cpy/CSMSG01Y.cpy:17-21]
- `DFHCOMMAREA` / `LK-COMMAREA` — linkage commarea declaration in `COSGN00C`, never referenced [app/cbl/COSGN00C.cbl:64-67]
- `USRSEC` — CICS file name literal (as `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '`, space-padded to 8, recorded verbatim as declared) read by `COSGN00C`; FCT binding to the physical cluster outside this unit (Q-014) [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:211-219]
- `DUSRSECJ` — JCL job `JOB 'DEF USRSEC FILE'` provisioning the user-security file [app/jcl/DUSRSECJ.jcl:1-2]
- `AWS.M2.CARDDEMO.USRSEC.PS` — sequential seed file (`LRECL=80, RECFM=FB, DSORG=PS`), written by `STEP01` from in-stream data and REPRO'd into the KSDS [app/jcl/DUSRSECJ.jcl:46-49] [app/jcl/DUSRSECJ.jcl:82-87]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — user-security KSDS (`KEYS(8,0)`, `RECORDSIZE(80,80)`, `REUSE`, `INDEXED`), with data component `...KSDS.DAT` and index component `...KSDS.IDX` [app/jcl/DUSRSECJ.jcl:62-73]
- `ADMIN001` / `ADMIN002` / `ADMIN003` / `ADMIN004` / `ADMIN005` — seeded admin users (`SEC-USR-TYPE 'A'`) [app/jcl/DUSRSECJ.jcl:35-39]
- `USER0001` / `USER0002` / `USER0003` / `USER0004` / `USER0005` — seeded regular users (`SEC-USR-TYPE 'U'`) [app/jcl/DUSRSECJ.jcl:40-44]

Cross-unit (referenced by `COSGN00C`, owned by other units — to be merged under whichever unit excavates them):

- `COADM01C` — admin menu program, `XCTL` target on `CDEMO-USRTYP-ADMIN` [app/cbl/COSGN00C.cbl:231-234]
- `COMEN01C` — user menu program, `XCTL` target otherwise [app/cbl/COSGN00C.cbl:236-239]
- `DFHAID` / `DFHBMSCA` — CICS system copybooks included for `DFHENTER`/`DFHPF3` constants [app/cbl/COSGN00C.cbl:57-58]
- `IEFBR14` / `IEBGENER` / `IDCAMS` — system utilities executed by `DUSRSECJ` [app/jcl/DUSRSECJ.jcl:23] [app/jcl/DUSRSECJ.jcl:32] [app/jcl/DUSRSECJ.jcl:58] [app/jcl/DUSRSECJ.jcl:80]

No conflicts requiring a conflict entry: this unit's namespaces (`COSGN*`, `CO*01Y`, `SEC-*`, `CDEMO-*`, `CCDA-*`, `AWS.M2.CARDDEMO.USRSEC.*`) do not collide with the `interest-calculation` or `transaction-posting` sections (per this unit's reconciliation); nothing was renamed.
