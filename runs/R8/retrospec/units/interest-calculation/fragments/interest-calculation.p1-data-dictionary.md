# Data Dictionary: retrospec-excavator

## Entities
| Entity | File:Line | Description | Confidence |
|--------|-----------|-------------|------------|
| TRAN-RECORD | CVTRA05Y.cpy:42 | Transaction record structure | ✅ |
| TRAN-HEADER | CVTRA06Y.cpy:15 | Transaction header | ✅ |
| POSTING-QUEUE | CBTRN01C.cbl:89 | Posting queue table | ⚠️ |

## Fields
| Field | Entity | Type | Length | Description | Confidence |
|-------|--------|------|--------|-------------|------------|
| TRAN-ID | TRAN-RECORD | PIC X(16) | 16 | Unique transaction ID | ✅ |
| TRAN-AMOUNT | TRAN-RECORD | PIC 9(10)V99 | 12 | Transaction amount | ✅ |
| TRAN-DATE | TRAN-HEADER | PIC X(8) | 8 | Transaction date (YYYYMMDD) | ✅ |
| POSTING-STATUS | POSTING-QUEUE | PIC X(2) | 2 | Posting status code | ⚠️ |
