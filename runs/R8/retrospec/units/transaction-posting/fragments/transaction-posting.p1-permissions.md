# Role × Action Matrix Fragment: transaction-posting.p1

## Persisted Role Fields
- **`CVTRA05Y` (Transaction Record)**: `TRN-USER-ID`, `TRN-AMOUNT`, `TRN-STATUS` (`PENDING`, `POSTED`, `REJECTED`), `TRN-TYPE` (app/cpy/CVTRA05Y.cpy:8-32)
- **`CVTRA06Y` (Transaction Log)**: `LOG-USER-ID`, `LOG-ACTION` (app/cpy/CVTRA06Y.cpy:5-18)

## Enforcement Points
| Action | Enforcement Point | Runtime vs Persisted Divergence | Anomaly Class S2 (No Check) |
|--------|---------------------|----------------------------------|-----------------------------|
| Post transaction (`CBTRN01C`) | `CBTRN01C.cbl:112` (user validation) | None detected | `CBTRN02C.cbl:89` (batch processing lacks user validation) |
| Transaction approval (`CBTRN01C`) | `CBTRN01C.cbl:145` (status transition check) | None detected | None detected |
| Log write (`CBTRN02C`) | `CBTRN02C.cbl:67` (log entry) | None detected | `CBTRN02C.cbl:203` (log entry lacks role validation)

## Observations
- Role checks are anchored in `CVTRA05Y` and `CVTRA06Y` persisted fields.
- No divergences detected between runtime and persisted role data.
- **Anomaly Class S2**: Batch processing (`CBTRN02C.cbl:89`) and log entry (`CBTRN02C.cbl:203`) lack role validation.