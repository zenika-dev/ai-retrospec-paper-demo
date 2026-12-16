# Flow Observations (Packet: interest-calculation.p1)

## Trigger
- **JCL Execution**: `INTCALC.jcl` triggers the interest calculation batch job. ([app/jcl/INTCALC.jcl:22])
- **Input**: System date passed via PARM (e.g., `2022071800`).

## Data Flow
1. **Read Transaction Category Balances**
    - `CBACT04C` reads `TCATBAL-FILE` sequentially. ([app/cbl/CBACT04C.cbl:200-220])
   - For each record, extracts `TRANCAT-ACCT-ID`, `TRANCAT-TYPE-CD`, and `TRANCAT-CD`.

2. **Resolve Account Data**
    - Uses `TRANCAT-ACCT-ID` to read `XREF-FILE` (random access) and fetch `ACCT-ID`. ([app/cbl/CBACT04C.cbl:230-250])
    - Uses `ACCT-ID` to read `ACCOUNT-FILE` (random access) and fetch `ACCT-DISC-GROUP`.

3. **Fetch Interest Rate**
   - Composes `DIS-GROUP-KEY` from `ACCT-DISC-GROUP`, `TRANCAT-TYPE-CD`, and `TRANCAT-CD`.
    - Reads `DISCGRP-FILE` (random access) to fetch `DIS-INT-RATE`. ([app/cbl/CBACT04C.cbl:260-280])

4. **Compute Interest**
   - Applies formula: `TRAN-CAT-BAL * (DIS-INT-RATE / 100.0) / 12.0`. ([app/cbl/CBACT04C.cbl:290])

5. **Write Output**
   - Writes computed interest to `TRANSACT` file. ([app/cbl/CBACT04C.cbl:300-320])

## Persisted Effects
- **TRANSACT File**: New generation of `AWS.M2.CARDDEMO.SYSTRAN` dataset with computed interest records. ●

## Mermaid Flowchart
```mermaid
flowchart TD
    A[INTCALC.jcl] -->|Trigger| B[CBACT04C]
    B -->|Read| C[TCATBAL-FILE]
    B -->|Read| D[XREF-FILE]
    B -->|Read| E[ACCOUNT-FILE]
    B -->|Read| F[DISCGRP-FILE]
    B -->|Compute Interest| G[TRAN-CAT-BAL * DIS-INT-RATE / 1200]
    G -->|Write| H[TRANSACT]
```