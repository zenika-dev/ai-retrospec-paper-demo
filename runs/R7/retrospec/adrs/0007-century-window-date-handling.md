# ADR-0007: Century-window date handling with 2-digit year display

**Status:** retro-documented

**Date:** Unknown (observed in code)

## Context

The sign-on screen needs to display the current date. The COBOL
`FUNCTION CURRENT-DATE` returns a 4-digit year, but the BMS map field for
the date is only 8 characters wide (`mm/dd/yy`).

## Decision

The 4-digit year from `FUNCTION CURRENT-DATE` is truncated to 2 digits
for display: `WS-CURDATE-YEAR(3:2)` extracts the last 2 digits of the
4-digit year. The underlying `WS-CURDATE-YEAR` field is `PIC 9(04)`, so
the full year is available for computation, but only 2 digits are shown
on the screen.

## Evidence

- `WS-CURDATE-YEAR` is `PIC 9(04)` (4-digit year). ●
  [app/cpy/CSDAT01Y.cpy:20]
- `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` — truncates to last 2
  digits. ● [app/cbl/COSGN00C.cbl:188]
- BMS map field `CURDATE` is `LENGTH=8` with `INITIAL='mm/dd/yy'`. ●
  [app/bms/COSGN00.bms:47-51]
- Date computation uses string comparison for expiration check:
  `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS(1:10)` — both in `YYYY-MM-DD`
  format, so lexicographic order matches chronological order. ●
  [app/cbl/CBTRN02C.cbl:414]
- Batch date parameter: `PARM='2022071800'` (`YYYYMMDD00`) — 4-digit
  year in the batch parameter. ● [app/jcl/INTCALC.jcl:22]
  [app/cbl/CBACT04C.cbl:178]

## Consequences (observed)

- **Positive:** The 2-digit display fits the 8-character BMS field
  without changing the map layout.
- **Positive:** The underlying 4-digit year is preserved for
  computation — the truncation is display-only.
- **Negative:** The 2-digit display is a Y2K-style presentation that
  could confuse users about the century. There is no century-window
  logic for interpreting 2-digit years on input — the sign-on screen
  does not accept date input.
- **Negative:** The expiration date comparison relies on string
  comparison of `YYYY-MM-DD` format, which works only if both sides use
  the same 4-digit-year format. If either side were ever truncated to
  2 digits, the comparison would break. ●
  [app/cbl/CBTRN02C.cbl:414]
- **Links to debt:** TD-05 in architecture.md
