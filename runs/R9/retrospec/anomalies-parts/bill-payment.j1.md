# bill-payment.j1 - unit: bill-payment
## Coverage
| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 3 | 0 | 3 | 0 | none confirmed - all three are layout/idiom mirrors, see Dismissals |
| D5 | 4 | 3 | 1 | 0 | F01 (family of 3: bms:51, cbl:330, cbl:332) |
| D7 | 9 | 5 | 4 | 0 | F02 (family of 3: cbl:429, cbl:460, cbl:489), F03 (cbl:540), F04 (cbl:396) |
| D1 | 0 | - | - | 0 | none found in this packet |
| D6 | 0 | - | - | 0 | none found in this packet |
| D8 | 0 | - | - | 3 | F05, F06, F07 |
| S2 | 0 | - | - | 1 | F08 |

Stack instantiation used (cobol/jcl/sql profile): D4 = PIC/OCCURS magic bounds; D5 = 2-digit-year display and century truncation; D7 = WHEN OTHER branches and ignored ERR-FLG/RESP codes; D1 = branches with no producer / code after XCTL; D6 = control-break flush (no loops here); D8 = flags set but never read, contradictory/dead conditions; S2 = financial action with no role/ownership check.

## Findings
### F01 - D5 - severity: low - ●
- anchor: `app/bms/COBIL00.bms:47-51`, `app/cbl/COBIL00C.cbl:330`, `app/cbl/COBIL00C.cbl:332`
- what: The bill-pay header date is displayed as mm/dd/yy - WS-CURDATE-YEAR (PIC 9(04), fed by FUNCTION CURRENT-DATE) is truncated to its last two digits via reference modification `(3:2)` into WS-CURDATE-YY (PIC 9(02)) and moved to CURDATEO; the BMS field's INITIAL is 'mm/dd/yy'.
- why: Display-only (ASKIP field), so no date arithmetic runs on the 2-digit form - stored transaction timestamps use the 4-digit YYYY-MM-DD form (F01 is the mm/dd/yy family covering candidates bms:51, cbl:330, cbl:332; impact is cosmetic century ambiguity for the human reader, kept for bug-for-bug parity).

### F02 - D7 - severity: high - ●
- anchor: `app/cbl/COBIL00C.cbl:210-235` (member error branches: `app/cbl/COBIL00C.cbl:429-435`, `app/cbl/COBIL00C.cbl:460-466`, `app/cbl/COBIL00C.cbl:489-495`)
- what: In the CONF-PAY-YES path, READ-CXACAIX-FILE, STARTBR-TRANSACT-FILE and READPREV-TRANSACT-FILE each set WS-ERR-FLG and send an error screen in their WHEN OTHER branches, but PROCESS-ENTER-KEY performs them back-to-back with no ERR-FLG re-check - the payment continues after any of them fails.
- why: After a failed XREF read, MOVE XREF-CARD-NUM TO TRAN-CARD-NUM (line 225) takes the stale/uninitialized CARD-XREF-RECORD working-storage value; after a failed READPREV WHEN OTHER, TRAN-ID still holds HIGH-VALUES (set at 212) and ADD 1 at 217 runs on non-numeric data; the transaction is written and the account debited anyway, while the user is shown "Unable to lookup..." - the payment in fact posts with corrupt fields. Family covering candidates cbl:429, cbl:460, cbl:489.

### F03 - D7 - severity: high - ●
- anchor: `app/cbl/COBIL00C.cbl:233-235` (branch group `app/cbl/COBIL00C.cbl:522-547`, candidate line 540)
- what: WRITE-TRANSACT-FILE's WHEN OTHER branch (and the DUPKEY/DUPREC branch at 533-539) sets WS-ERR-FLG and sends "Unable to Add Bill pay Transaction...", but the caller unconditionally executes COMPUTE ACCT-CURR-BAL = ACCT-CURR-BAL - TRAN-AMT and PERFORM UPDATE-ACCTDAT-FILE.
- why: When the transaction write fails, the account balance is still reduced and rewritten - the account is debited with no corresponding transaction record, leaving ACCTDAT and TRANSACT inconsistent (wrong financial result; the error return code is reported but its consequence is ignored).

### F04 - D7 - severity: medium - ●
- anchor: `app/cbl/COBIL00C.cbl:387-403` (candidate line 396)
- what: UPDATE-ACCTDAT-FILE's WHEN OTHER branch reports "Unable to Update Account..." and sets WS-ERR-FLG, but by then WRITE-TRANSACT-FILE (line 233) has already persisted the payment transaction; no compensating action removes it.
- why: On REWRITE failure the TRANSACT file holds a 'BILL PAYMENT - ONLINE' record while ACCT-CURR-BAL is unchanged - persisted inconsistency between the transaction log and the account under failure (edge) conditions.

### F05 - D8 - severity: medium - ●
- anchor: `app/cbl/COBIL00C.cbl:193-194` (also `app/cbl/COBIL00C.cbl:562-566`; screen field `app/bms/COBIL00.bms:98-106`)
- what: The balance is moved to CURBALI OF COBIL0AI - the map's INPUT area (lines 194 and 564) - while CURBALO OF COBIL0AO (the OUTPUT area, sent by EXEC CICS SEND ... FROM(COBIL0AO), lines 295-301) is never populated anywhere in the program.
- why: The "Your current balance is:" field on the screen always shows blanks: the user is asked "Do you want to pay your balance now. Please confirm: Y/N" without ever seeing the amount (the confirm decision is made blind). Aggravating context: lines 193-194 still execute after the 'N' and WHEN OTHER branches set WS-ERR-FLG inside the same IF NOT ERR-FLG-ON block (169-195, no re-check) - no visible effect only because the target field is itself dead.

### F06 - D8 - severity: low - ●
- anchor: `app/cbl/COBIL00C.cbl:48-58` (state set at `app/cbl/COBIL00C.cbl:102`)
- what: WS-USR-MODIFIED (88-levels USR-MODIFIED-YES/NO) is SET USR-MODIFIED-NO once at MAIN-PARA and never tested or set again; WS-TRAN-DATE (PIC X(08) VALUE '00/00/00') is declared and never referenced at all.
- why: Dead working-storage state - grep over the file shows no other reference for either item; the flag has no reader and the date no producer or consumer.

### F07 - D8 - severity: low - ●
- anchor: `app/cbl/COBIL00C.cbl:198-199`
- what: The nothing-to-pay guard includes `ACTIDINI OF COBIL0AI NOT = SPACES AND LOW-VALUES`, but an empty Acct ID was already rejected at 159-164, which sets ERR-FLG-ON and thereby skips this block via the IF NOT ERR-FLG-ON at 197.
- why: The conjunct is always true at this point - a dead condition that misleads the reader into thinking an empty ID can reach the balance check.

### F08 - S2 - severity: medium - ●
- anchor: `app/cbl/COBIL00C.cbl:154-244` (account id accepted at `app/cbl/COBIL00C.cbl:170-171`)
- what: PROCESS-ENTER-KEY takes any user-entered Acct ID and, on CONFIRM 'Y', posts a payment transaction and debits that account; the program performs no ownership or role check - CDEMO-USER-ID / CDEMO-USER-TYPE (defined in COCOM01Y with ADMIN 'A' / USER 'U' levels) and XREF-CUST-ID are never referenced in this program (grep: zero hits).
- why: The only gate is a non-empty commarea (EIBCALEN = 0 check at 107): any established session can pay any account ID - a financial action with no authorization decision in this program; whether an external CICS transaction-security layer gates CB00 cannot be determined from these sources.

## Dismissals
- `app/cbl/COBIL00C.cbl:93` - D4 - OCCURS 1 TO 32767 DEPENDING ON EIBCALEN is the canonical CICS DFHCOMMAREA declaration; 32767 is the architectural commarea maximum (EIBCALEN cannot exceed it) and the EIBCALEN=0 case is guarded at 107-111.
- `app/cbl/COBIL00C.cbl:57` - D4 - WS-TRAN-ID-NUM PIC 9(16) mirrors the 16-byte TRANSACT key TRAN-ID PIC X(16) (CVTRA05Y.cpy:5); silent wrap at 9999999999999999 + 1 requires 10^16 transaction records - unreachable, not an operational limit.
- `app/cbl/COBIL00C.cbl:67` - D4 - CDEMO-CB00-PAGE-NUM PIC 9(08) is a commarea layout field shared by the CB00 program family; it is never referenced in COBIL00C (no pagination happens in this program), so it bounds nothing here.
- `app/cbl/COBIL00C.cbl:257` - D5 - FORMATTIME YYYYMMDD into WS-CUR-DATE-X10 is the 4-digit-century form ("YYYY-MM-DD") and feeds the stored TRAN-ORIG-TS / TRAN-PROC-TS - correct handling, no truncation.
- `app/cbl/COBIL00C.cbl:138` - D7 - WHEN OTHER on EIBAID shows "Invalid key" to the user and resends the screen - an explicit message, not a silent fallback.
- `app/cbl/COBIL00C.cbl:165` - D7 - WHEN OTHER CONTINUE is the intended pass-through of the non-empty-Acct-ID case; the empty case is reported at 159-164.
- `app/cbl/COBIL00C.cbl:185` - D7 - WHEN OTHER reports "Invalid value. Valid values are (Y/N)..." to the user - not silent.
- `app/cbl/COBIL00C.cbl:365` - D7 - the handler reports "Unable to lookup Account..." and sets ERR-FLG; the guards at 197 and 208 then correctly stop the payment - the flag IS re-checked on this path (unlike F02/F03).

## Manual-class notes
**D1 unreachable/dead paths**: examined the full PROCEDURE DIVISION: the XCTL in RETURN-TO-PREV-SCREEN (281-284) never returns, so the EXEC CICS RETURN at 146-149 is unreachable on the EIBCALEN=0 and PF3 paths, but it serves the ENTER/invalid-key/first-entry paths - standard CICS pseudo-conversational idiom, not a dead branch. Every EVALUATE branch (CONFIRMI Y/y/N/n/blank/other, EIBAID, WS-RESP-CD) has a real producer (terminal input, CICS RESP codes). None found in this packet.

**D6 loop-tail / last-record loss**: no aggregation or control-break loops exist in this program; the TRANSACT access is STARTBR -> a single READPREV (max-ID read) -> ENDBR (443-505), with the empty-file case explicitly handled at 487-488 (ENDFILE sets TRAN-ID to ZEROS, so the first ID becomes 1). No loop tail to lose. None found in this packet.

**D8 dead or contradictory logic**: three findings - F05 (balance display dead: CURBALI populated, CURBALO never), F06 (WS-USR-MODIFIED set-never-read; WS-TRAN-DATE dead), F07 (dead conjunct at 198-199). The unreferenced CDEMO-CB00-TRNID-FIRST/LAST, CDEMO-CB00-PAGE-NUM, CDEMO-CB00-NEXT-PAGE-FLG and CDEMO-CB00-TRN-SEL-FLG fields (64-72) are shared commarea layout consumed by sibling CB00 programs, not dead logic - noted, not reported as findings.

**S2 authorization gaps**: one finding - F08: the payment action performs no ownership/role check; the session identity carried in the commarea (COCOM01Y: CDEMO-USER-ID, CDEMO-USER-TYPE) is never read by this program, and any account ID typed at the screen is paid on confirm.
