# Entities (Packet: interest-calculation.p1)

- **Transaction Category Balance** (`TRAN-CAT-BAL-RECORD`): Represents the balance for a specific transaction category of an account. Defined in [app/cpy/CVTRA01Y.cpy:4]. ●
- **Disclosure Group** (`DIS-GROUP-RECORD`): Represents interest rates for a disclosure group, transaction type, and category. Defined in [app/cpy/CVTRA02Y.cpy:4]. ●
- **Card-to-Account Cross-Reference** (`XREF-FILE`): Maps card numbers to account identifiers. Referenced in [app/cbl/CBACT04C.cbl:37]. ◐
- **Account** (`ACCOUNT-FILE`): Stores account details, including disclosure group. Referenced in [app/cbl/CBACT04C.cbl:44]. ◐