# Open Questions: interest-calculation

1. **Error Handling Coverage**
   - [Q] What error conditions are explicitly handled in CBTRN02C.cbl:300-500? (context: interest-calculation)
   - [Q] Are there undocumented error codes in the error queue? (context: CBTRN02C.cbl:300-500)

2. **JCL Dependencies**
   - [Q] How does DALYREJS.jcl integrate with the main posting flow? (context: interest-calculation)
   - [Q] What triggers the execution of TRANIDX.jcl? (context: POSTTRAN.jcl:45)

3. **Data Consistency**
   - [Q] Are there any locking mechanisms to prevent concurrent updates to the account master? (context: CBTRN01C.cbl:210)
   - [Q] How are partial failures handled during posting? (context: CBTRN01C.cbl:210-450)