# Questions: interest-calculation

- [Q] What populates the TCATBALF (transaction category balance) VSAM file? Is it produced by another batch program or an online CICS transaction? The interest calculation reads it as its primary input but this unit's files do not show how it is built.  (context: app/cbl/CBACT04C.cbl:326, app/jcl/INTCALC.jcl:27-28)

- [Q] The JCL passes `PARM='2022071800'` — is the trailing `00` a batch sequence number, a padding value, or part of the date format? `PARM-DATE` is `PIC X(10)` and the full 10 characters are used as the prefix of `TRAN-ID`.  (context: app/jcl/INTCALC.jcl:22, app/cbl/CBACT04C.cbl:178, 476-480)

- [Q] The `1400-COMPUTE-FEES` paragraph is a stub (`* To be implemented`). Is there a planned fee model (late fees, over-limit fees, etc.) and was it ever implemented in a later version?  (context: app/cbl/CBACT04C.cbl:518-520)

- [Q] The account update (`1050-UPDATE-ACCOUNT`) zeroes `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` in addition to posting interest. Is this intended to reset the billing cycle, and if so, should this happen at interest calculation time rather than at a separate billing cycle close?  (context: app/cbl/CBACT04C.cbl:352-356)

- [Q] The error message in `0200-DISCGRP-OPEN` says `'ERROR OPENING DALY REJECTS FILE'` which does not match the disclosure-group file. Is this a copy-paste error from another program, and are there other such mismatches in the codebase?  (context: app/cbl/CBACT04C.cbl:281)

- [Q] `1100-GET-ACCT-DATA` and `1110-GET-XREF-DATA` display an "ACCOUNT NOT FOUND" message on INVALID KEY but then ABEND. Should these be handled more gracefully (e.g. skip the account and continue) rather than terminating the entire batch run?  (context: app/cbl/CBACT04C.cbl:374-390, 396-412)

- [Q] The `TRAN-CAT-BAL` field is `PIC S9(09)V99` (can be negative). When the balance is negative (a credit balance), the formula `(TRAN-CAT-BAL * DIS-INT-RATE) / 1200` produces a negative interest charge. Is this intended behavior, or should credit balances be exempt from interest?  (context: app/cpy/CVTRA01Y.cpy:9, app/cbl/CBACT04C.cbl:464-465)

- [Q] The TCATBALF file is read sequentially and the program relies on records being grouped by account ID. Is this ordering guaranteed by the VSAM key structure (key starts with account ID) or by a pre-sort step not shown in this JCL?  (context: app/cbl/CBACT04C.cbl:28-32, 188-194)

- [Q] The `TRAN-CAT-CD` for interest transaction records is hardcoded to `'05'`. What transaction category does code `05` represent in the card demo's category taxonomy, and is this documented anywhere?  (context: app/cbl/CBACT04C.cbl:483)

- [Q] The `TRAN-TYPE-CD` for interest transaction records is hardcoded to `'01'`. What transaction type does code `01` represent, and is this consistent with other transaction-generating programs?  (context: app/cbl/CBACT04C.cbl:482)

- [Q] The `ZEROAPR` disclosure group has all rates set to `0000` (0.00%). The program skips interest computation when `DIS-INT-RATE = 0` (line 214). Is `ZEROAPR` the only zero-rate group, or could specific account groups also have zero rates for certain categories?  (context: app/cbl/CBACT04C.cbl:214, app/data/ASCII/discgrp.txt:35-51)

- [Q] `WS-RECORD-COUNT` is incremented for every TCATBALF record (line 192) but is never displayed or used after the loop. Was this intended for logging or reporting, and is it a dead counter?  (context: app/cbl/CBACT04C.cbl:192)

- [Q] The `DB2-STREEP-1/2/3` field names in the timestamp REDEFINES appear to be a typo (likely intended as `STRIP` or `DASH`). Should these be corrected, or is the typo preserved intentionally for compatibility?  (context: app/cbl/CBACT04C.cbl:153,155,157)

- [Q] The `DB2-MIL` field is defined as `PIC 9(002)` (numeric) while all other timestamp components are `PIC X(002)` (alphanumeric). Is there a reason milliseconds need to be numeric while other components do not?  (context: app/cbl/CBACT04C.cbl:164)
