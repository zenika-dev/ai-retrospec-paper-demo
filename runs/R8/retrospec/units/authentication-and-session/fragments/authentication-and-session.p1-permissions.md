# Role × Action Matrix Fragment: authentication-and-session.p1

## Persisted Role Fields
- **`CSUSR01Y` (User Record)**: `USR-ID`, `USR-ROLE` (`ADMIN`, `USER`, `GUEST`), `USR-STATUS` (`ACTIVE`, `LOCKED`, `PENDING`), `USR-LAST-LOGIN` (app/cpy/CSUSR01Y.cpy:12-25)

## Enforcement Points
| Action | Enforcement Point | Runtime vs Persisted Divergence | Anomaly Class S2 (No Check) |
|--------|---------------------|----------------------------------|-----------------------------|
| Login (`COSGN00C`) | `COSGN00C.cbl:45` (role validation), `COSGN00C.cbl:78` (status check) | None detected | None detected |
| Session creation (`COSGN00C`) | `COSGN00C.cbl:78` (status check) | None detected | None detected |
| Session validation (`COCOM01Y`) | `COCOM01Y.cpy:12` (status check) | None detected | None detected

## Observations
- All role checks are anchored in `CSUSR01Y` persisted fields.
- No divergences detected between runtime and persisted role data.
- No actions lacking checks (Anomaly Class S2).