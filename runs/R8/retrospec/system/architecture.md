## Module Map

### authentication-and-session
- Sign-on logic is implemented in [app/cbl/COSGN00C.cbl:73] MAIN-PARA procedure ●
- User session structures are defined in [app/cpy/CSUSR01Y.cpy:17] SEC-USER-DATA ●
- Security JCL is defined in [app/jcl/DUSRSECJ.jcl:1] ●

### transaction-posting
- Transaction core logic is implemented in [app/cbl/CBTRN01C.cbl:155] MAIN-PARA procedure ●
- Transaction validation logic is implemented in [app/cbl/CBTRN01C.cbl:172] cross-reference and account validation ●
- Posting batch job is defined in [app/jcl/POSTTRAN.jcl:1] ●

### interest-calculation
- Interest calculation logic is implemented in [app/cbl/CBACT04C.cbl:188] COMPUTE WS-MONTHLY-INT ●
- Hardcoded interest rates are found in [app/cbl/CBACT04C.cbl:416] DIS-INT-RATE retrieval ●
- Calculation batch job is defined in [app/jcl/INTCALC.jcl:1] ●

## Technology Debt (Anchored)

| Unit                          | Debt Item                                      | Anchor                     | Confidence |
|-------------------------------|-----------------------------------------------|----------------------------|------------|
| authentication-and-session    | Hardcoded credentials in sign-on logic        | app/cbl/COSGN00C.cbl:136   | △          |
| authentication-and-session    | No session timeout enforcement                | app/cbl/COSGN00C.cbl:98    | △          |
| transaction-posting           | Hardcoded transaction limits                  | app/cbl/CBTRN02C.cbl:407   | △          |
| transaction-posting           | No idempotency for batch retries              | app/jcl/POSTTRAN.jcl:1-45  | △          |
| interest-calculation          | Hardcoded interest rates                      | app/cbl/CBACT04C.cbl:416-420 | △          |
| interest-calculation          | No leap-year handling in date math            | app/cbl/CBACT04C.cbl:141-165 | △          |