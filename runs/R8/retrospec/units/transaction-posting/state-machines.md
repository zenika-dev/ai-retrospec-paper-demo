# State Machines: transaction-posting

## **Entity: `TRANSACT-FILE` (Transaction Record)**
- **File:** `app/cpy/CVTRA05Y.cpy` (included in `CBTRN02C.cbl:99` ●).
- **Persistence:** `TRANFILE` (indexed file, `CBTRN02C.cbl:34-38` ●).

### **State Diagram**
```mermaid
stateDiagram-v2
    [*] --> pending: ○ (transaction initiated)
    pending --> validated: CBTRN02C.cbl:211 (validation passed) ●
    validated --> posted: CBTRN02C.cbl:424 (post-transaction) ●
    posted --> [*]: CBTRN02C.cbl:564 (WRITE to TRANFILE) ●
    pending --> rejected: CBTRN02C.cbl:214 (validation failed) ●
    rejected --> [*]: CBTRN02C.cbl:447 (WRITE to DALYREJS) ●
```

### **Transitions**
| Source State      | Target State      | Triggering Program          | Anchor               | Confidence |
|-------------------|-------------------|------------------------------|----------------------|------------|
| [*]               | pending           | ○ (transaction initiated)    | -                    | ○          |
| pending           | validated         | `CBTRN02C.cbl`               | `211`                | ●          |
| validated         | posted            | `CBTRN02C.cbl`               | `424`                | ●          |
| posted            | [*]               | `CBTRN02C.cbl`               | `564`                | ●          |
| pending           | rejected          | `CBTRN02C.cbl`               | `214`                | ●          |
| rejected          | [*]               | `CBTRN02C.cbl`               | `447`                | ●          |

---

## **Entity: `ACCOUNT-FILE` (Account Record)**
- **File:** `app/cpy/CVACT01Y.cpy` (included in `CBTRN02C.cbl:121` ●).
- **Persistence:** `ACCTFILE` (indexed file, `CBTRN02C.cbl:51-56` ●).

### **State Diagram**
```mermaid
stateDiagram-v2
    [*] --> active: ○ (account opened)
    active --> updated: CBTRN02C.cbl:547 (balance adjustment) ●
    updated --> [*]: CBTRN02C.cbl:554 (REWRITE to ACCTFILE) ●
```

### **Transitions**
| Source State      | Target State      | Triggering Program          | Anchor               | Confidence |
|-------------------|-------------------|------------------------------|----------------------|------------|
| [*]               | active            | ○ (account opened)           | -                    | ○          |
| active            | updated           | `CBTRN02C.cbl`               | `547`                | ●          |
| updated           | [*]               | `CBTRN02C.cbl`               | `554`                | ●          |

---

## **Entity: `TCATBAL-FILE` (Transaction Category Balance)**
- **File:** `app/cpy/CVTRA01Y.cpy` (included in `CBTRN02C.cbl:126` ●).
- **Persistence:** `TCATBALF` (indexed file, `CBTRN02C.cbl:57-62` ●).

### **State Diagram**
```mermaid
stateDiagram-v2
    [*] --> uninitialized: ○ (no record)
    uninitialized --> created: CBTRN02C.cbl:504 (INITIALIZE + WRITE) ●
    created --> updated: CBTRN02C.cbl:527 (ADD + REWRITE) ●
    updated --> [*]: CBTRN02C.cbl:528 (REWRITE) ●
```

### **Transitions**
| Source State      | Target State      | Triggering Program          | Anchor               | Confidence |
|-------------------|-------------------|------------------------------|----------------------|------------|
| [*]               | uninitialized     | ○ (no record)                | -                    | ○          |
| uninitialized     | created           | `CBTRN02C.cbl`               | `504`                | ●          |
| created           | updated           | `CBTRN02C.cbl`               | `527`                | ●          |
| updated           | [*]               | `CBTRN02C.cbl`               | `528`                | ●          |

---

**Confidence Key:**
- `●`: Confirmed (directly observed in source).
- `○`: Gap (unobserved transition).