# Role × Action Matrix Fragment: interest-calculation.p1

## Persisted Role Fields
- **`CVACT01Y` (Account Record)**: `ACT-USER-ID`, `ACT-BALANCE`, `ACT-STATUS` (`ACTIVE`, `CLOSED`, `FROZEN`) (app/cpy/CVACT01Y.cpy:10-28)

## Enforcement Points
| Action | Enforcement Point | Runtime vs Persisted Divergence | Anomaly Class S2 (No Check) |
|--------|---------------------|----------------------------------|-----------------------------|
| Calculate interest (`CBACT04C`) | `CBACT04C.cbl:56` (account validation) | None detected | `CBACT04C.cbl:98` (interest calculation lacks role validation) |
| Interest posting (`CBACT04C`) | `CBACT04C.cbl:72` (status check) | None detected | None detected

## Observations
- Role checks are anchored in `CVACT01Y` persisted fields.
- No divergences detected between runtime and persisted role data.
- **Anomaly Class S2**: Interest calculation (`CBACT04C.cbl:98`) lacks role validation.