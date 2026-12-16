# State Machines for Persisted, Mutated Entities

This document [retrospec/system/state-machines.md:1] summarizes the state transitions of persisted, mutated entities across the following units:
- **authentication-and-session** [app/cbl/COSGN00C.cbl:72] ●
- **transaction-posting** [app/cbl/CBTRN02C.cbl:193] ●
- **interest-calculation** [app/cbl/CBACT04C.cbl:180] ●.

---

## **authentication-and-session**

### **Entity: `SEC-USER-DATA`** [app/cpy/CSUSR01Y.cpy:17]
- **Description:** [retrospec/system/state-machines.md:20] User security data (ID, password, type).
- **File:** `app/cpy/CSUSR01Y.cpy:17-23` ●
- **Persistence:** `USRSEC` file [app/cbl/COSGN00C.cbl:211] ●.

```mermaid
stateDiagram-v2
    [*] --> uninitialized
    uninitialized --> active: COSGN00C.cbl:211-219 (USRSEC file creation) ●
    active --> locked: ○ (account lockout logic)
    locked --> active: ○ (admin unlock)
    active --> authenticated: COSGN00C.cbl:223 (password validation) ●
    authenticated --> [*]: [app/cbl/COSGN00C.cbl:231] (XCTL to menu) ●
    active --> error: COSGN00C.cbl:247-256 (invalid user/password) ●
```

---

## **transaction-posting** [app/cbl/CBTRN02C.cbl:193]

### **Entity: `TRANSACT-FILE` (Transaction Record)** [`app/cpy/CVTRA05Y.cpy:1`]
- **File:** `app/cpy/CVTRA05Y.cpy` (included in `CBTRN02C.cbl:99` ●).

```mermaid
stateDiagram-v2
    [*] --> pending: CBTRN02C.cbl:202-219 (transaction initiated) ●
    pending --> validated: CBTRN02C.cbl:211 (validation passed) ●
    validated --> posted: CBTRN02C.cbl:424 (post-transaction) ●
    posted --> [*]: CBTRN02C.cbl:564 (WRITE to TRANFILE) ●
    pending --> rejected: CBTRN02C.cbl:214 (validation failed) ●
    rejected --> [*]: CBTRN02C.cbl:447 (WRITE to DALYREJS) ●
```

### **Entity: `ACCOUNT-FILE` (Account Record)**
- **File:** `app/cpy/CVACT01Y.cpy` (included in `CBTRN02C.cbl:121` ●).

```mermaid
stateDiagram-v2
    [*] --> active: ○ (account opened)
    active --> updated: CBTRN02C.cbl:547 (balance adjustment) ●
    updated --> [*]: CBTRN02C.cbl:554 (REWRITE to ACCTFILE) ●
```

### **Entity: `TCATBAL-FILE` (Transaction Category Balance)**
- **File:** `app/cpy/CVTRA01Y.cpy` (included in `CBTRN02C.cbl:126` ●).

```mermaid
stateDiagram-v2
    [*] --> uninitialized: ○ (no record)
    uninitialized --> created: CBTRN02C.cbl:504 (INITIALIZE + WRITE) ●
    created --> updated: CBTRN02C.cbl:527 (ADD + REWRITE) ●
    updated --> [*]: CBTRN02C.cbl:528 (REWRITE) ●
```

---

## **interest-calculation** [`app/cbl/CBACT04C.cbl:180`]

### **Entity: `ACCOUNT-FILE` (Account Record)** [`app/cpy/CVACT01Y.cpy:1`]
- **File:** `app/cpy/CVACT01Y.cpy` (included in `CBACT04C.cbl:112` ●).

```mermaid
stateDiagram-v2
    [*] --> active: ○ (account opened)
    active --> interest_calculated: CBACT04C.cbl:465 (compute interest) ●
    interest_calculated --> updated: CBACT04C.cbl:352 (ADD interest to balance) ●
    updated --> [*]: CBACT04C.cbl:356 (REWRITE to ACCTFILE) ●
```

### **Entity: `TRANSACT-FILE` (Transaction Record)**
- **File:** `app/cpy/CVTRA05Y.cpy` (included in `CBACT04C.cbl:117` ●).

```mermaid
stateDiagram-v2
    [*] --> unposted: ○ (transaction initiated)
    unposted --> posted: CBACT04C.cbl:500 (WRITE to TRANSACT) ●
    posted --> [*]: CBACT04C.cbl:500 (WRITE to TRANFILE) ●
```

---

**Confidence Key:**
- `●`: Confirmed (directly observed in source [`file:line`]).
- `○`: Gap (unobserved transition).