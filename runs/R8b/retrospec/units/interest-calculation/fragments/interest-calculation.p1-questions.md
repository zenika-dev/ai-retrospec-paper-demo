# Open Questions (Packet: interest-calculation.p1)

- [Q] What is the format of the output records in `TRANSACT`? The file is allocated with `LRECL=350`, but the record layout is not documented. (context: [app/cbl/CBACT04C.cbl:300-320]) ○
- [Q] How are negative balances handled in interest calculation? The code does not explicitly check for negative `TRAN-CAT-BAL`. (context: [app/cbl/CBACT04C.cbl:290]) ○
- [Q] What is the purpose of the PARM value passed to `CBACT04C` (e.g., `2022071800`)? Is it a system date or a cutoff date? (context: [app/jcl/INTCALC.jcl:22]) ○
- [Q] Are there any validation rules for `DIS-INT-RATE` (e.g., minimum/maximum values)? (context: [app/cpy/CVTRA02Y.cpy:9]) ○