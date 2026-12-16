# Data Dictionary (Packet: interest-calculation.p1)

## Files

### TCATBAL-FILE (Transaction Category Balance File)
- **Description**: Stores balances for transaction categories per account.
- **Organization**: VSAM KSDS (Indexed).
- **Record Layout**: Defined in `CVTRA01Y.cpy`.
- **Key**: `FD-TRAN-CAT-KEY` (17 bytes: `TRANCAT-ACCT-ID` + `TRANCAT-TYPE-CD` + `TRANCAT-CD`). ●
- **File Status**: `TCATBALF-STATUS` (PIC XX).

#### Fields
| Field               | Type         | Length | Description                          |
|---------------------|--------------|--------|--------------------------------------|
| `TRANCAT-ACCT-ID`   | PIC 9(11)    | 11     | Account identifier. Defined in [app/cpy/CVTRA01Y.cpy:7]. ● |
| `TRANCAT-TYPE-CD`   | PIC X(02)    | 2      | Transaction type code (e.g., "01"). Defined in [app/cpy/CVTRA01Y.cpy:8]. ● |
| `TRANCAT-CD`        | PIC 9(04)    | 4      | Transaction category code. Defined in [app/cpy/CVTRA01Y.cpy:9]. ● |
| `TRAN-CAT-BAL`      | PIC S9(09)V99| 11     | Balance (signed, 9 digits + 2 decimals). Defined in [app/cpy/CVTRA01Y.cpy:10]. ● |

---

### DISCGRP-FILE (Disclosure Group File)
- **Description**: Stores interest rates for disclosure groups.
- **Organization**: VSAM KSDS (Indexed).
- **Record Layout**: Defined in [app/cpy/CVTRA02Y.cpy:4].
- **Key**: `FD-DISCGRP-KEY` (16 bytes: `DIS-ACCT-GROUP-ID` + `DIS-TRAN-TYPE-CD` + `DIS-TRAN-CAT-CD`). ●
- **File Status**: `DISCGRP-STATUS` (PIC XX).

#### Fields
| Field                  | Type         | Length | Description                          |
|------------------------|--------------|--------|--------------------------------------|
| `DIS-ACCT-GROUP-ID`    | PIC X(10)    | 10     | Disclosure group identifier. Defined in [app/cpy/CVTRA02Y.cpy:6]. ● |
| `DIS-TRAN-TYPE-CD`     | PIC X(02)    | 2      | Transaction type code (e.g., "01"). Defined in [app/cpy/CVTRA02Y.cpy:7]. ● |
| `DIS-TRAN-CAT-CD`      | PIC 9(04)    | 4      | Transaction category code. Defined in [app/cpy/CVTRA02Y.cpy:8]. ● |
| `DIS-INT-RATE`         | PIC S9(04)V99| 6      | Interest rate (signed, 4 digits + 2 decimals). Defined in [app/cpy/CVTRA02Y.cpy:9]. ● |

---

### XREF-FILE (Card-to-Account Cross-Reference File)
- **Description**: Maps card numbers to account identifiers.
- **Organization**: VSAM KSDS (Indexed).
- **Key**: `FD-XREF-CARD-NUM` (PIC X(16)). Referenced in [app/cbl/CBACT04C.cbl:37].
- **Alternate Key**: `FD-XREF-ACCT-ID` (PIC 9(11)).
- **File Status**: `XREFFILE-STATUS` (PIC XX).

#### Fields
| Field               | Type         | Length | Description                          |
|--------------------|--------------|--------|--------------------------------------|
| `FD-XREF-CARD-NUM` | PIC X(16)    | 16     | Card number.                         ● |
| `FD-XREF-ACCT-ID`  | PIC 9(11)    | 11     | Account identifier.                  ● |

---

### ACCOUNT-FILE (Account Data File)
- **Description**: Stores account details.
- **Organization**: VSAM KSDS (Indexed).
- **Key**: `FD-ACCT-ID` (PIC 9(11)). Referenced in [app/cbl/CBACT04C.cbl:44].
- **File Status**: `ACCTFILE-STATUS` (PIC XX).

#### Fields
| Field               | Type         | Length | Description                          |
|--------------------|--------------|--------|--------------------------------------|
| `FD-ACCT-ID`       | PIC 9(11)    | 11     | Account identifier.                  ● |
| `ACCT-DISC-GROUP`  | PIC X(10)    | 10     | Disclosure group identifier.         ● |

---

### TRANSACT (Transaction Output File)
- **Description**: Stores computed interest records.
- **Organization**: Sequential.
- **Record Length**: 350 bytes.
- **DCB Attributes**: `RECFM=F`, `LRECL=350`.

#### Fields
| Field               | Type         | Length | Description                          |
|--------------------|--------------|--------|--------------------------------------|
| (Custom layout)    | PIC X(350)   | 350    | Computed interest records (format not standardized). ◐ |