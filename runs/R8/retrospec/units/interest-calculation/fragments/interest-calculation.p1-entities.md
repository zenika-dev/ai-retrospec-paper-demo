# Entities: retrospec-excavator

## Transaction Record
- **File**: CVTRA05Y.cpy:42
- **Fields**: TRAN-ID, TRAN-AMOUNT, TRAN-DATE, TRAN-TYPE
- **Confidence**: ✅

## Account Master
- **File**: CBTRN01C.cbl:89 (POSTING-QUEUE)
- **Fields**: ACCT-ID, BALANCE, LAST-TRAN-DATE
- **Confidence**: ⚠️

## Transaction Master
- **File**: TRANFILE.jcl:12
- **Fields**: TRAN-ID, ACCT-ID, AMOUNT, POSTING-DATE
- **Confidence**: ✅

## Error Queue
- **File**: CBTRN02C.cbl:300
- **Fields**: TRAN-ID, ERROR-CODE, ERROR-MESSAGE
- **Confidence**: ⚠️
