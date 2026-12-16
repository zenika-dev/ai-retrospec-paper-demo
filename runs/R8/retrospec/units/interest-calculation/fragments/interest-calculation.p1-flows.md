# Flows: retrospec-excavator

## Transaction Posting Flow
\[COMBTRAN.jcl:1\] → \[CBTRN02C.cbl:180\] → \[CBTRN01C.cbl:210\] → \[POSTTRAN.jcl:45\]

1. **Ingestion** (COMBTRAN.jcl): Combines daily transaction files
2. **Validation** (CBTRN02C.cbl:180): Validates transaction records
   - Checks for required fields (TRAN-ID, TRAN-AMOUNT)
   - Validates account existence
3. **Posting** (CBTRN01C.cbl:210): Posts transactions to accounts
   - Updates account balances
   - Writes to transaction master
4. **Indexing** (TRANIDX.jcl): Rebuilds transaction indexes

## Error Handling Flow
\[CBTRN02C.cbl:300\] → \[DALYREJS.jcl:1\]

- Invalid transactions are written to error queue
- DALYREJS.jcl processes error queue

## Confidence
- ✅: Core posting flow (CBTRN01C.cbl:210-450)
- ⚠️: Error handling paths (CBTRN02C.cbl:300-500)
