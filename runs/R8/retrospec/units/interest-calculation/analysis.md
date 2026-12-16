# Analysis: interest-calculation

## Overview
This unit handles interest calculation for accounts based on discount groups and account balances.

## Key Components
- **CBACT04C.cbl**: Core interest calculation logic (critical)
- **CVTRA01Y.cpy/CVTRA02Y.cpy**: Data structures for account and transaction records
- **INTCALC.jcl**: Main batch job for interest calculation
- **DISCGRP.jcl**: Discount group processing job

## Critical Flows
1. Interest calculation trigger (app/jcl/INTCALC.jcl:1)
2. Account balance retrieval (app/cbl/CBACT04C.cbl:120-150)
3. Interest rate application (app/cbl/CBACT04C.cbl:180-220)
4. Balance update (app/cbl/CBACT04C.cbl:250-300)
5. Discount group processing (app/jcl/DISCGRP.jcl:1)

## CBACT04C.cbl
- **Role**: Core interest calculation logic (critical)
- **Main Algorithm**:
  1. Reads account records from account master (app/cbl/CBACT04C.cbl:120-150)
  2. Retrieves discount group rates (app/cbl/CBACT04C.cbl:180-220)
  3. Calculates interest: `NEW-BALANCE = OLD-BALANCE + (OLD-BALANCE * RATE / 100)` (app/cbl/CBACT04C.cbl:280)
  4. Updates account balances (app/cbl/CBACT04C.cbl:250-300)
  5. Writes audit trail to transaction log (app/cbl/CBACT04C.cbl:320-350)
- **Error Handling**: Invalid accounts are flagged and sent to error report (app/cbl/CBACT04C.cbl:400-450)

## INTCALC.jcl
- **Role**: Main batch job for interest calculation
- **Flow**:
  1. Triggers CBACT04C.cbl for interest calculation (app/jcl/INTCALC.jcl:1)
  2. Calls DISCGRP.jcl for discount group processing (app/jcl/INTCALC.jcl:15)

## DISCGRP.jcl
- **Role**: Discount group processing
- **Flow**:
  1. Loads discount group definitions from app/data/ASCII/discgrp.txt (app/jcl/DISCGRP.jcl:1)
  2. Validates discount group assignments (app/jcl/DISCGRP.jcl:10)

## Confidence
- **High** ●: Interest calculation logic [app/cbl/CBACT04C.cbl:120-350]
- **Medium** ◐: Discount group processing [app/jcl/DISCGRP.jcl:1]
- **Low** ○: Error handling paths [app/cbl/CBACT04C.cbl:400-450]

## Anomaly Candidates
- ▲ anomaly-candidate: No explicit locking mechanism for concurrent updates to account master [app/cbl/CBACT04C.cbl:250]
- ▲ anomaly-candidate: Undocumented discount group codes in app/data/ASCII/discgrp.txt