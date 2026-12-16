# Analysis: authentication-and-session.p1

## COSGN00C.cbl (Signon Screen Program)
**Role**: ● Handles user authentication for the CardDemo application. Validates user credentials against the `USRSEC` VSAM file and routes users to the appropriate menu based on their type (Admin/User). [app/cbl/COSGN00C.cbl:22]

### Main Algorithm
1. **Initialization** [app/cbl/COSGN00C.cbl:73]
   - If no commarea is present (`EIBCALEN = 0`), display the signon screen with the cursor on the User ID field.
   - If commarea is present, evaluate the key pressed (`EIBAID`).

2. **Key Handling** [app/cbl/COSGN00C.cbl:85]
   - `DFHENTER`: Process user input (User ID and Password).
   - `DFHPF3`: Display thank-you message and terminate the transaction.
   - Other keys: Flag error and display "Invalid key pressed" message.

3. **Input Validation** [app/cbl/COSGN00C.cbl:117]
   - Check if User ID or Password is empty. If so, flag error and redisplay the screen with a prompt.
   - Convert User ID and Password to uppercase for case-insensitive comparison.

4. **Authentication** [app/cbl/COSGN00C.cbl:209]
   - Read the `USRSEC` VSAM file using the User ID as the key. [`app/cbl/COSGN00C.cbl:211`]
   - If the user is found (`WS-RESP-CD = 0`), compare the provided password with the stored password (`SEC-USR-PWD`). [app/cbl/COSGN00C.cbl:223]
     - If passwords match:
       - Populate the `CARDDEMO-COMMAREA` with user details (ID, type, etc.). [app/cbl/COSGN00C.cbl:224]
       - Route to `COADM01C` (Admin menu) if the user type is `A`. [app/cbl/COSGN00C.cbl:230]
       - Route to `COMEN01C` (User menu) if the user type is `U`. [app/cbl/COSGN00C.cbl:235]
     - If passwords do not match, display "Wrong Password" and redisplay the screen. [app/cbl/COSGN00C.cbl:242]
   - If the user is not found (`WS-RESP-CD = 13`), display "User not found". [app/cbl/COSGN00C.cbl:247]
   - For other errors, display "Unable to verify the User". [app/cbl/COSGN00C.cbl:252]

5. **Screen Display** [app/cbl/COSGN00C.cbl:145]
   - Populate header information (date, time, transaction ID, program name, etc.) using `POPULATE-HEADER-INFO`. [app/cbl/COSGN00C.cbl:177]
   - Send the `COSGN0A` map to the terminal with the error message (if any).

6. **Error Handling**
   - All errors (invalid input, authentication failure) are displayed on the screen via `WS-MESSAGE` and `ERRMSGO`. [`app/cbl/COSGN00C.cbl:77-78, 149`]

### External Calls
- **CICS Commands**:
  - `RECEIVE MAP`: Read user input from the terminal. [app/cbl/COSGN00C.cbl:110]
  - `SEND MAP`: Display the signon screen. [app/cbl/COSGN00C.cbl:151]
  - `SEND TEXT`: Display plain text messages (e.g., thank-you message). [app/cbl/COSGN00C.cbl:164]
  - `READ DATASET`: Read user records from the `USRSEC` VSAM file. [`app/cbl/COSGN00C.cbl:211`]
  - `XCTL`: Transfer control to other programs (`COADM01C` or `COMEN01C`). [app/cbl/COSGN00C.cbl:231]
  - `ASSIGN`: Retrieve CICS system information (APPLID, SYSID). [app/cbl/COSGN00C.cbl:198]

### Edge Cases
- Empty User ID or Password: Prompt the user to enter the missing field. [`app/cbl/COSGN00C.cbl:118-127`]
- Invalid key press: Display an error message and redisplay the screen. [`app/cbl/COSGN00C.cbl:92-94`]
- User not found: Display "User not found" and redisplay the screen. [`app/cbl/COSGN00C.cbl:248-251`]
- VSAM read errors: Display a generic error message and redisplay the screen. [`app/cbl/COSGN00C.cbl:252-256`]

### Anomaly Candidates
- ▲ `USRSEC` VSAM file is assumed to exist and be accessible. No explicit error handling for file unavailability (e.g., file not defined or offline). [`app/cbl/COSGN00C.cbl:211-219`]
- ▲ Passwords are stored in plaintext in the `USRSEC` file. No encryption or hashing is applied. [`app/cpy/CSUSR01Y.cpy:21`]

---

## COSGN00.bms (Signon Screen Map)
**Role**: ● Defines the layout and fields of the signon screen for the CardDemo application. [app/bms/COSGN00.bms:19]

### Screen Layout
- **Header Section**: Displays transaction ID, program name, date, time, application ID, and system ID. [`app/bms/COSGN00.bms:26-93`]
- **Title Section**: Displays the application title and a decorative graphic. [`app/bms/COSGN00.bms:94-144`]
- **Input Section**: Prompts for User ID and Password (8 characters each). [`app/bms/COSGN00.bms:156-189`]
- **Error Message Section**: Displays error messages (e.g., invalid input, authentication failure). [`app/bms/COSGN00.bms:197-200`]
- **Footer Section**: Displays instructions (e.g., "ENTER=Sign-on  F3=Exit"). [`app/bms/COSGN00.bms:204-205`]

### Key Fields
| Field      | Type       | Length | Attributes                     | Description                          |
|------------|------------|--------|--------------------------------|--------------------------------------|
| `USERID`   | Input      | 8      | Unprotected, Uppercase, IC     | User ID field.                       |
| `PASSWD`   | Input      | 8      | Protected, Dark, Uppercase     | Password field (masked).             |
| `ERRMSG`   | Output     | 78     | Bright, Skip                   | Error message display area.          |
| `TRNNAME`  | Output     | 4      | Skip                           | Transaction ID.                      |
| `PGMNAME`  | Output     | 8      | Skip                           | Program name.                        |
| `CURDATE`  | Output     | 8      | Skip                           | Current date (mm/dd/yy).             |
| `CURTIME`  | Output     | 9      | Skip                           | Current time (hh:mm:ss).             |
| `APPLID`   | Output     | 8      | Skip                           | CICS Application ID.                 |
| `SYSID`    | Output     | 8      | Skip                           | CICS System ID.                      |

### Anomaly Candidates
- ▲ No input validation is enforced at the BMS level (e.g., field lengths, allowed characters). All validation is handled by the COBOL program. [`app/bms/COSGN00.bms:156-189`]

---

## CSUSR01Y.cpy (User Security Record)
**Role**: ● Defines the structure of the user security record stored in the `USRSEC` VSAM file. [app/cpy/CSUSR01Y.cpy:17]

### Record Layout
| Field          | Type       | Length | Description                          |
|----------------|------------|--------|--------------------------------------|
| `SEC-USR-ID`   | PIC X      | 8      | User ID (key).                       |
| `SEC-USR-FNAME`| PIC X      | 20     | User first name.                     |
| `SEC-USR-LNAME`| PIC X      | 20     | User last name.                      |
| `SEC-USR-PWD`  | PIC X      | 8      | User password (plaintext).           |
| `SEC-USR-TYPE` | PIC X      | 1      | User type (`A` for Admin, `U` for User). |
| `SEC-USR-FILLER`| PIC X     | 23     | Filler (unused).                     |

### Anomaly Candidates
- ▲ Passwords are stored in plaintext. No encryption or hashing is applied. [`app/cpy/CSUSR01Y.cpy:21`]

---

## DUSRSECJ.jcl (User Security File Setup)
**Role**: ● Defines and populates the `USRSEC` VSAM file used for user authentication. [app/jcl/DUSRSECJ.jcl:1]

### Steps
1. **Delete Existing File**: Uses `IEFBR14` to delete the existing `USRSEC` PS file (if it exists). [`app/jcl/DUSRSECJ.jcl:23-27`]
2. **Create PS File**: Uses `IEBGENER` to create a new `USRSEC` PS file from in-stream data. [`app/jcl/DUSRSECJ.jcl:32-52`]
   - Sample data includes 5 Admin users and 5 regular users with plaintext passwords. [`app/jcl/DUSRSECJ.jcl:34-44`]
3. **Define VSAM File**: Uses `IDCAMS` to define a VSAM KSDS for `USRSEC` with:
   - Key: `SEC-USR-ID` (8 bytes). [`app/jcl/DUSRSECJ.jcl:64`]
   - Record size: 80 bytes. [`app/jcl/DUSRSECJ.jcl:66`]
   - Free space: 10% CI, 15% CA. [`app/jcl/DUSRSECJ.jcl:70`]
4. **Copy Data to VSAM**: Uses `IDCAMS REPRO` to copy data from the PS file to the VSAM KSDS. [`app/jcl/DUSRSECJ.jcl:87`]

### Anomaly Candidates
- ▲ Passwords are hardcoded in plaintext in the JCL. [`app/jcl/DUSRSECJ.jcl:34-44`]
- ▲ No error handling for VSAM file creation or data copy steps. [`app/jcl/DUSRSECJ.jcl:58-88`]# Questions: authentication-and-session.p1

- [Q] Is the `USRSEC` VSAM file always available? What happens if it is offline or corrupted? (context: [`app/cbl/COSGN00C.cbl:211-219`])
- [Q] Are there any plans to encrypt or hash passwords stored in the `USRSEC` file? (context: [`app/cpy/CSUSR01Y.cpy:21`])
- [Q] What are the password complexity requirements for user accounts? (context: [`app/cpy/CSUSR01Y.cpy:21`])
- [Q] How are new users added to the `USRSEC` file? Is there an admin interface for user management? (context: [`app/jcl/DUSRSECJ.jcl:34-44`])
- [Q] What is the expected behavior if the `USRSEC` file is empty or contains no records? (context: [`app/cbl/COSGN00C.cbl:209-257`])