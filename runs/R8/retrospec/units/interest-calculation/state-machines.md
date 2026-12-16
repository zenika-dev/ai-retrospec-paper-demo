# State Machines: interest-calculation

## **Entity: `ACCOUNT-FILE` (Account Record)**
- **File:** `app/cpy/CVACT01Y.cpy` (included in `CBACT04C.cbl:112` ●).
- **Persistence:** `ACCTFILE` (indexed file, `CBACT04C.cbl:41-45` ●).

### **State Diagram**
```mermaid
stateDiagram-v2
    [*] --> active: ○ (account opened)
    active --> interest_calculated: CBACT04C.cbl:465 (compute interest) ●
    interest_calculated --> updated: CBACT04C.cbl:352 (ADD interest to balance) ●
    updated --> [*]: CBACT04C.cbl:356 (REWRITE to ACCTFILE) ●
```

### **Transitions**
| Source State          | Target State          | Triggering Program          | Anchor               | Confidence |
|-----------------------|-----------------------|------------------------------|----------------------|------------|
| [*]                   | active                | ○ (account opened)           | -                    | ○          |
| active                | interest_calculated   | `CBACT04C.cbl`               | `465`                | ●          |
| interest_calculated   | updated               | `CBACT04C.cbl`               | `352`                | ●          |
| updated               | [*]                   | `CBACT04C.cbl`               | `356`                | ●          |

---

## **Entity: `TRANSACT-FILE` (Transaction Record)**
- **File:** `app/cpy/CVTRA05Y.cpy` (included in `CBACT04C.cbl:117` ●).
- **Persistence:** `TRANSACT` (sequential file, `CBACT04C.cbl:53-56` ●).

### **State Diagram**
```mermaid
stateDiagram-v2
    [*] --> unposted: ○ (transaction initiated)
    unposted --> posted: CBACT04C.cbl:500 (WRITE to TRANSACT) ●
    posted --> [*]: CBACT04C.cbl:500 (WRITE) ●
```

### **Transitions**
| Source State      | Target State      | Triggering Program          | Anchor               | Confidence |
|-------------------|-------------------|------------------------------|----------------------|------------|
| [*]               | unposted          | ○ (transaction initiated)    | -                    | ○          |
| unposted          | posted            | `CBACT04C.cbl`               | `500`                | ●          |
| posted            | [*]               | `CBACT04C.cbl`               | `500`                | ●          |

---

**Confidence Key:**
- `●`: Confirmed (directly observed in source).
- `○`: Gap (unobserved transition).