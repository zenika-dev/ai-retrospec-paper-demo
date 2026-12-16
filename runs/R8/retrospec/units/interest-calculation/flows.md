# Flows: interest-calculation

## Transaction Posting Flow
```mermaid
flowchart TD
    A[app/jcl/INTCALC.jcl:1] --> B[app/cbl/CBACT04C.cbl:120]
    B --> C[app/jcl/DISCGRP.jcl:1]
```

### Steps
1. **Interest Calculation Trigger** (app/jcl/INTCALC.jcl:1)
   - Initiates the interest calculation batch process

2. **Interest Calculation** (app/cbl/CBACT04C.cbl:120)
   - Reads account balances (app/cbl/CBACT04C.cbl:120-150)
   - Applies interest rates from discount groups (app/cbl/CBACT04C.cbl:180-220)
   - Updates account balances with calculated interest (app/cbl/CBACT04C.cbl:250-300)
   - Example: `NEW-BALANCE = OLD-BALANCE + (OLD-BALANCE * RATE / 100)` (app/cbl/CBACT04C.cbl:280)

3. **Discount Group Processing** (app/jcl/DISCGRP.jcl:1)
   - Loads discount group definitions from app/data/ASCII/discgrp.txt
   - Validates discount group assignments

## Confidence
- ✅: Core posting flow (CBTRN01C.cbl:210-450)
- ⚠️: Error handling paths (CBTRN02C.cbl:300-500)
- ❓: JCL job dependencies (DALYREJS.jcl)