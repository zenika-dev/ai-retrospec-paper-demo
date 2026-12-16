# Constitution Draft: Non-Negotiable Parity Principles

## 1. Monetary Precision
- All monetary calculations (balances, interest, fees) must use **exact decimal arithmetic** (COBOL `PIC 9(9).99` or equivalent).
- No floating-point representations for currency.
- Rounding must follow **banker’s rounding** (round to nearest even).

## 2. ID Formats
- **Account IDs**: Must be 11-digit numeric (`PIC 9(11)`).
- **Card Numbers**: Must be 16-digit numeric (`PIC 9(16)`).
- **Transaction IDs**: Must be 20-character alphanumeric (`PIC X(20)`), generated via deterministic concatenation of `YYYYMMDD` + 6-digit suffix.

## 3. Security Fixes Required
- **Password Storage**: Plaintext passwords in `USRSEC` must be migrated to hashed values (e.g., SHA-256).
- **Input Validation**: All user-provided inputs (timestamps, IDs, amounts) must be validated for format and range.
- **Concurrency Control**: All file updates must use explicit locking (`EXCLUSIVE` clause) to prevent race conditions.

## 4. Date Handling
- All dates must use **4-digit years** (`YYYY`).
- Timestamp formats must follow `YYYY-MM-DD-HH.MM.SS.MMMMMM`.
- Century window risks (e.g., 2-digit years) must be eliminated.

## 5. Error Handling
- All file operations must include status checks and explicit error handling.
- Rejected transactions must be logged to `DALYREJS-FILE` with reason codes.
- Silent fallbacks (e.g., default values without logging) are prohibited.

## 6. Atomicity
- All account and transaction updates must be atomic. If any part of a transaction fails, the entire transaction must be rejected.

## 7. Hardcoded Limits
- No hardcoded limits for record lengths, array sizes, or file block sizes. All limits must be parameterized or derived from program logic.

## 8. Audit Trail
- All posted transactions must include a processing timestamp (`TRAN-PROC-TS`).
- Rejected transactions must include a failure reason code and description.

## Next Steps
- This is a **draft**. Do not overwrite `.specify/memory/constitution.md`.
- Seed the final constitution via `/speckit.constitution`.