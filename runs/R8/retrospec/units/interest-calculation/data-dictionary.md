# Data Dictionary: interest-calculation

## Entities
| Entity | File:Line | Description | Confidence |
|--------|-----------|-------------|------------|
| ACCOUNT-RECORD | app/cpy/CVTRA01Y.cpy:25 | Account record structure | ● |
| DISCOUNT-GROUP | app/data/ASCII/discgrp.txt:1 | Discount group definitions | ◐ |
| INTEREST-AUDIT | app/cbl/CBACT04C.cbl:320 | Interest calculation audit trail | ◐ |

## Fields
| Field | Entity | Type | Length | Description | Confidence |
|-------|--------|------|--------|-------------|------------|
| ACCT-ID | ACCOUNT-RECORD | PIC X(16) | 16 | Unique account ID | ● |
| ACCT-BALANCE | ACCOUNT-RECORD | PIC 9(12)V99 | 14 | Account balance | ● |
| DISC-GROUP | ACCOUNT-RECORD | PIC X(3) | 3 | Discount group code | ● |
| INT-RATE | DISCOUNT-GROUP | PIC 9(2)V99 | 4 | Interest rate percentage | ◐ |
| LAST-INT-DATE | ACCOUNT-RECORD | PIC X(8) | 8 | Last interest calculation date (YYYYMMDD) | ● |
| INT-AMOUNT | INTEREST-AUDIT | PIC 9(10)V99 | 12 | Calculated interest amount | ◐ |
| CALC-DATE | INTEREST-AUDIT | PIC X(8) | 8 | Calculation date (YYYYMMDD) | ◐ |