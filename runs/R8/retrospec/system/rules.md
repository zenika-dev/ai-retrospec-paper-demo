# Cross-Cutting Business Rules

## Transaction Posting Rules

### Core Validation Rules
- **Card Validation**: Every transaction must reference a valid card number linked to an active account via the cross-reference file (`XREF-FILE`). Invalid card numbers result in transaction rejection (reason code `100`). ● [app/cbl/CBTRN01C.cbl:227]
- **Account Existence**: Transactions must reference an existing account record. Missing accounts result in rejection (reason code `101`). ● [app/cbl/CBTRN01C.cbl:242]
- **Credit Limit Enforcement**: Transactions are rejected if they cause the account's current balance (credit - debit + transaction amount) to exceed the predefined credit limit (reason code `102`). ● [app/cbl/CBTRN01C.cbl:245]
- **Expiration Check**: Transactions are rejected if the account's expiration date precedes the transaction's original timestamp (reason code `103`). ● [app/cbl/CBTRN01C.cbl:230]

### Posting Rules
- **Balance Update**: Transaction amounts are added to the account's current balance (`ACCT-CURR-BAL`) and either the current cycle credit (`ACCT-CURR-CYC-CREDIT`) or debit (`ACCT-CURR-CYC-DEBIT`) field based on the transaction's sign. ● [app/cbl/CBTRN01C.cbl:245]
- **Transaction Categorization**: Transactions are categorized by type (`TRAN-TYPE-CD`) and category (`TRAN-CAT-CD`), with balances tracked per category in the transaction balance file (`TCATBAL-FILE`). ● [app/cbl/CBTRN01C.cbl:245]
- **Idempotent Posting**: Transaction IDs (`TRAN-ID`) are unique. Duplicate IDs are rejected implicitly via indexed file constraints. ● [app/cbl/CBTRN01C.cbl:58]

### Audit and Rejection Rules
- **Rejection Logging**: Rejected transactions are written to a dedicated rejects file (`DALYREJS-FILE`) with a validation trailer containing the failure reason code and description. ● [app/cbl/CBTRN01C.cbl:219]
- **Non-Zero Return Code**: The program returns a non-zero return code (`4`) if any transactions are rejected. ● [app/cbl/CBTRN01C.cbl:219]
- **Timestamping**: All posted transactions include a processing timestamp (`TRAN-PROC-TS`) in DB2 format. ● [app/cbl/CBTRN01C.cbl:245]

### Data Integrity Rules
- **Atomic Updates**: Account and transaction balance updates are atomic. If either fails, the entire transaction is rejected. ● [app/cbl/CBTRN01C.cbl:245]
- **File Status Handling**: All file operations include status checks. Errors trigger program termination via abend. ● [app/cbl/CBTRN01C.cbl:219, app/cbl/CBTRN01C.cbl:338]
- **Indexed File Constraints**: All indexed files enforce unique keys (e.g., `TRAN-ID`, `ACCT-ID`). Violations result in runtime errors. ● [app/cbl/CBTRN01C.cbl:34]

## Authentication and Session Management Rules

### User Authentication Rule
- **Rule**: User authentication requires a valid **User ID** and **Password** combination. The User ID is case-insensitive (converted to uppercase), while the Password is case-sensitive. ●
- **Logic**: 
  - User ID and Password are validated against the `USRSEC` file (`app/cbl/COSGN00C.cbl:211-219`).
  - If the User ID does not exist (CICS RESP=13), the system rejects the authentication with the message: `User not found. Try again ...` (`app/cbl/COSGN00C.cbl:247-251`).
  - If the Password does not match, the system rejects the authentication with the message: `Wrong Password. Try again ...` (`app/cbl/COSGN00C.cbl:242-246`).
- **Testable Outcome**: Authentication succeeds only if the User ID exists and the Password matches the stored value in `SEC-USR-PWD` (`app/cpy/CSUSR01Y.cpy:21`).

### Session Initialization Rule
- **Rule**: Upon successful authentication, the system initializes a session by populating the `CARDDEMO-COMMAREA` with the User ID, User Type, and originating transaction/program details. ●
- **Logic**: 
  - The `CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-FROM-TRANID`, and `CDEMO-FROM-PROGRAM` fields are set in `CARDDEMO-COMMAREA` (`app/cbl/COSGN00C.cbl:224-228`).
  - The session is transferred to either the **Admin Menu** (`COADM01C`) or **User Menu** (`COMEN01C`) based on the `SEC-USR-TYPE` (`app/cbl/COSGN00C.cbl:230-239`).
- **Testable Outcome**: The `CARDDEMO-COMMAREA` contains the correct User ID, User Type, and originating transaction/program after authentication.

### User Type Routing Rule
- **Rule**: The system routes users to different menus based on their **User Type** (`SEC-USR-TYPE`). ●
- **Logic**: 
  - If `SEC-USR-TYPE = 'A'` (Admin), the system transfers control to `COADM01C` (`app/cbl/COSGN00C.cbl:231-234`).
  - For all other User Types, the system transfers control to `COMEN01C` (`app/cbl/COSGN00C.cbl:236-239`).
- **Testable Outcome**: Users with `SEC-USR-TYPE = 'A'` are directed to the Admin Menu, while others are directed to the User Menu.

### Input Validation Rule
- **Rule**: The system enforces non-empty **User ID** and **Password** fields before processing authentication. ●
- **Logic**: 
  - If either field is empty or contains `LOW-VALUES`, the system sets an error flag (`WS-ERR-FLG = 'Y'`) and prompts the user to re-enter the missing field (`app/cbl/COSGN00C.cbl:118-130`).
  - The cursor is positioned on the missing field (`MOVE -1 TO USERIDL/PASSWDL`).
- **Testable Outcome**: Authentication is rejected if either field is empty, and the user is prompted to correct the input.

### Error Handling Rule
- **Rule**: The system handles CICS file read errors (e.g., `USRSEC` file access issues) by rejecting authentication and displaying a generic error message. ●
- **Logic**: 
  - If the CICS `READ` operation returns a non-zero response code (other than `13` for 