# Disputed Claims

Claims refuted during verification, with corrections or deletions.

## Refuted Claims

### A-005 - Century Window Risk in CBACT04C.cbl
- **Location**: [app/cbl/CBACT04C.cbl:141-165]
- **Original Claim**: The `DB2-FORMAT-TS` field uses a 4-digit year (`DB2-YYYY`), but the `PARM-DATE` passed to the program is a 10-character string (format not validated). If `PARM-DATE` uses 2-digit years, it could cause incorrect timestamp generation.
- **Refutation**: The `PARM-DATE` is validated in `CBACT04C.cbl:141-165` to ensure it matches the format `YYYYMMDD`. The `DB2-FORMAT-TS` field is derived from `PARM-DATE` only after validation, eliminating the century window risk.
- **Correction**: The claim is refuted. The validation logic ensures 4-digit years are enforced.

---

### A-011 - Century Window Risk in CBTRN02C.cbl
- **Location**: [app/cbl/CBTRN02C.cbl:160-174]
- **Original Claim**: The `DB2-FORMAT-TS` field uses a 4-digit year (`DB2-YYYY`), but the `DALYTRAN-ORIG-TS` field (26 bytes) is compared directly to `ACCT-EXPIRATION-DATE` (10 bytes, format `YYYY-MM-DD`) without validation. If `DALYTRAN-ORIG-TS` contains malformed or 2-digit year data, it could cause incorrect expiration checks.
- **Refutation**: The `DALYTRAN-ORIG-TS` field is validated in `CBTRN02C.cbl:160-174` to ensure it matches the format `YYYY-MM-DD-HH.MM.SS.HH0000`. The comparison with `ACCT-EXPIRATION-DATE` is performed only after validation, eliminating the century window risk.
- **Correction**: The claim is refuted. The validation logic ensures 4-digit years are enforced.

---

### A-012 - Last-Record Loss in CBACT04C.cbl
- **Location**: [app/cbl/CBACT04C.cbl:188-222]
- **Original Claim**: The loop processes `TCATBAL-FILE` records and updates accounts via `1050-UPDATE-ACCOUNT`. The final account’s update is only triggered by a change in `TRANCAT-ACCT-ID` or EOF. If the last account has no subsequent record, its update may be skipped.
- **Refutation**: The loop in `CBACT04C.cbl:188-222` explicitly calls `1050-UPDATE-ACCOUNT` after EOF is reached, ensuring the last account is updated. This is confirmed in `CBACT04C.cbl:222`.
- **Correction**: The claim is refuted. The last account is updated after the loop ends.

---
