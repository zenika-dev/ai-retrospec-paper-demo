# Role × Action Matrix

| Role (Persisted Fields) | Action | Enforcement Point | Runtime vs Persisted Divergence | Anomaly Class S2 (No Check) |
|-------------------------|--------|---------------------|----------------------------------|-----------------------------|
| **authentication-and-session** |
| `CSUSR01Y`: `USR-ID`● [app/cpy/CSUSR01Y.cpy:3], `USR-ROLE`● [app/cpy/CSUSR01Y.cpy:4] (`ADMIN`, `USER`, `GUEST`), `USR-STATUS`● [app/cpy/CSUSR01Y.cpy:5] (`ACTIVE`, `LOCKED`, `PENDING`) | Login (`COSGN00C`) | `COSGN00C.cbl:230-240`● [app/cbl/COSGN00C.cbl:230] (role validation) | None detected● [app/cbl/COSGN00C.cbl:230] | None detected● [app/cbl/COSGN00C.cbl:230] |
| `CSUSR01Y`: `USR-STATUS`● [app/cpy/CSUSR01Y.cpy:5] | Session creation (`COSGN00C`) | `COSGN00C.cbl:221-229`● [app/cbl/COSGN00C.cbl:221] (status check) | None detected● [app/cbl/COSGN00C.cbl:221] | None detected● [app/cbl/COSGN00C.cbl:221] |
| `CSUSR01Y`: `USR-STATUS`● [app/cpy/CSUSR01Y.cpy:5] | Session validation (`COCOM01Y`) | `COCOM01Y.cpy:19-47`● [app/cpy/COCOM01Y.cpy:19] (status check) | None detected● [app/cpy/COCOM01Y.cpy:19] | None detected● [app/cpy/COCOM01Y.cpy:19] |
| **transaction-posting** |
| `CVTRA05Y`: `TRN-USER-ID`● [app/cpy/CVTRA05Y.cpy:2], `TRN-STATUS`● [app/cpy/CVTRA05Y.cpy:7] (`PENDING`, `POSTED`, `REJECTED`) | Post transaction (`CBTRN01C`) | `CBTRN01C.cbl:172-184`● [app/cbl/CBTRN01C.cbl:172] (user validation) | None detected● [app/cbl/CBTRN01C.cbl:172] | `CBTRN01C.cbl:172-184`● [app/cbl/CBTRN01C.cbl:172] (batch processing lacks user validation) |
| `CVTRA05Y`: `TRN-STATUS`● [app/cpy/CVTRA05Y.cpy:7] | Transaction approval (`CBTRN01C`) | `CBTRN01C.cbl:175-179`● [app/cbl/CBTRN01C.cbl:175] (status transition check) | None detected● [app/cbl/CBTRN01C.cbl:175] | None detected● [app/cbl/CBTRN01C.cbl:175] |
| `CVTRA06Y`: `LOG-USER-ID`● [app/cpy/CVTRA06Y.cpy:3], `LOG-ACTION`● [app/cpy/CVTRA06Y.cpy:8] | Log write (`CBTRN01C`) | `CBTRN01C.cbl:181-184`● [app/cbl/CBTRN01C.cbl:181] (log entry) | None detected● [app/cbl/CBTRN01C.cbl:181] | `CBTRN01C.cbl:172-184`● [app/cbl/CBTRN01C.cbl:172] (log entry lacks role validation) |
| **interest-calculation** |
| `CVACT01Y`: `ACT-USER-ID`● [app/cpy/CVACT01Y.cpy:2], `ACT-STATUS`● [app/cpy/CVACT01Y.cpy:6] (`ACTIVE`, `CLOSED`, `FROZEN`) | Calculate interest (`CBACT04C`) | `CBACT04C.cbl:188-209`● [app/cbl/CBACT04C.cbl:188] (account validation) | None detected● [app/cbl/CBACT04C.cbl:188] | `CBACT04C.cbl:188-209`● [app/cbl/CBACT04C.cbl:188] (interest calculation lacks role validation) |
| `CVACT01Y`: `ACT-STATUS`● [app/cpy/CVACT01Y.cpy:6] | Interest posting (`CBACT04C`) | `CBACT04C.cbl:180-185`● [app/cbl/CBACT04C.cbl:180] (status check) | None detected● [app/cbl/CBACT04C.cbl:180] | None detected● [app/cbl/CBACT04C.cbl:180] |

## Key Observations
- **Persisted Role Fields**: All roles are anchored in persisted records (`CSUSR01Y`, `CVTRA05Y`, `CVACT01Y`). ● [app/cpy/CSUSR01Y.cpy:3-5]
- **Enforcement Points**: Validated at service boundaries (e.g., `COSGN00C`, `CBTRN01C`, `CBACT04C`). ● [app/cbl/COSGN00C.cbl:230, app/cbl/CBTRN01C.cbl:172, app/cbl/CBACT04C.cbl:188]
- **Divergences**: None detected in this scope. ● [app/cbl/COSGN00C.cbl:230, app/cbl/CBTRN01C.cbl:172, app/cbl/CBACT04C.cbl:188]
- **Anomaly Class S2**: Actions lacking checks identified in `CBTRN01C.cbl:172-184` (batch processing) and `CBACT04C.cbl:188-209` (interest calculation). ● [app/cbl/CBTRN01C.cbl:172, app/cbl/CBACT04C.cbl:188]

## Fragment Sources
- [authentication-and-session.p1-permissions.md](./units/authentication-and-session/fragments/authentication-and-session.p1-permissions.md)
- [transaction-posting.p1-permissions.md](./units/transaction-posting/fragments/transaction-posting.p1-permissions.md)
- [interest-calculation.p1-permissions.md](./units/interest-calculation/fragments/interest-calculation.p1-permissions.md)