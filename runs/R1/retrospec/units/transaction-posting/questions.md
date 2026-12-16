# Unit `transaction-posting` — open questions

Every `○` GAP raised by this unit, one per item. Numbering is local; the
orchestrator renumbers on merge (the existing ledger runs to Q-026). Each
question is phrased for a domain expert who does not read code, and cites the
anchor that raised it.

---

- [Q-01] Is there a business step, today or historically, in which a day's
  transaction file is only *checked* against the card and account files —
  producing a printed or on-screen list of unverifiable cards and missing
  accounts — without any money being posted? If so, who consumes that list and
  what do they do with it?
  (context: a second program exists whose entire behaviour is to read the daily
  file, resolve card and account, and print the outcome, persisting nothing
  [app/cbl/CBTRN01C.cbl:154-197]; it is described as a poster
  [app/cbl/CBTRN01C.cbl:5] but nothing is posted, and no job schedules it
  [app/jcl/POSTTRAN.jcl:23])

- [Q-02] What is the intended daily running order of the posting run, the
  interest run, and the job that recombines the transaction history? In
  particular: is the transaction master expected to hold only the current day's
  transactions between the posting run and the recombine run, or is it expected
  to hold full history at all times?
  (context: the posting step reloads the master from scratch
  [app/cbl/CBTRN02C.cbl:256], [app/jcl/POSTTRAN.jcl:28-29], while a separate
  job merges a backup generation with the system-generated transactions back
  into it [app/jcl/COMBTRAN.jcl:22-48]; no schedule or run book states the
  order)

- [Q-03] In what calendar format does the business express an account's
  expiration date and a transaction's origination date — and is a plain
  left-to-right character comparison of the two guaranteed to give the correct
  "before / after" answer for every value that can legitimately appear?
  (context: the expiry cut-off is decided by comparing a 10-character account
  expiry field against the first 10 characters of a transaction timestamp
  [app/cbl/CBTRN02C.cbl:414], [app/cpy/CVACT01Y.cpy:11],
  [app/cpy/CVTRA06Y.cpy:16]; neither field declares or documents its format)

- [Q-04] The rejection reasons in use are numbered 100, 101, 102 and 103, and
  then jump to 109. Were there ever reasons 104 to 108 — and if so, what
  business checks did they represent and why were they withdrawn?
  (context: the code defines exactly those five values and no others
  [app/cbl/CBTRN02C.cbl:385], [app/cbl/CBTRN02C.cbl:397],
  [app/cbl/CBTRN02C.cbl:410], [app/cbl/CBTRN02C.cbl:417],
  [app/cbl/CBTRN02C.cbl:556])

- [Q-05] For the "current cycle debit" figure held on an account: within one
  cycle — that is, between two runs of the interest job, which is what empties
  the figure — is it meant to be a POSITIVE magnitude of everything debited
  since that reset, or a SIGNED running total that is negative? And when a
  customer makes a payment or receives a refund during the cycle, should that
  reduce or increase the amount of credit the authorisation check considers
  available?
  (context: the posting run only ever adds to the cycle-debit figure, and adds
  negative amounts to it [app/cbl/CBTRN02C.cbl:551], while the credit-limit
  check subtracts that same figure [app/cbl/CBTRN02C.cbl:403-405]; with the
  current data a 300.00 payment raises the measured exposure by 300.00 rather
  than lowering it. The figure is returned to zero only by the interest run
  [app/cbl/CBACT04C.cbl:353-354] — evidence from the sibling unit
  `interest-calculation` — so the sign question only has a well-defined answer
  relative to that reset; see Q-22)

- [Q-06] When a transaction is rejected, what is the business process that
  follows? Who is notified, within what deadline must the rejection be
  resolved, and is a corrected transaction resubmitted through the next day's
  feed, keyed in manually, or discarded?
  (context: rejected transactions are written to a daily rejects file with the
  full original record and a reason code [app/cbl/CBTRN02C.cbl:446-465], but
  nothing in the system reads that file back
  [app/jcl/POSTTRAN.jcl:34-38], [app/jcl/DALYREJS.jcl:21-28])

- [Q-07] If the nightly posting run fails part-way through — some transactions
  already applied to balances, the rest not — what is the operator supposed to
  do? Is there a documented procedure for restoring the account and category
  balance files before re-running, and who authorises it?
  (context: the run applies each transaction directly to the live account and
  category balance files with no unit of work and no back-out
  [app/cbl/CBTRN02C.cbl:547], [app/cbl/CBTRN02C.cbl:508],
  [app/jcl/POSTTRAN.jcl:39-42]; the rejects file created by the run is deleted
  on abnormal termination [app/jcl/POSTTRAN.jcl:34])

- [Q-08] Who produces the transaction-history backup that the recombine job
  consumes, at what point in the day, and what is it a backup *of* — the master
  before the posting run, or after?
  (context: the recombine job reads a generation of a backup dataset as one of
  its two sort inputs [app/jcl/COMBTRAN.jcl:23-24]; nothing in this unit
  creates it)

- [Q-09] What values does the incoming daily feed put in the transaction
  "source" field, what do they mean to the business, and is any value reserved
  for transactions the system generates itself rather than receives?
  (context: the posting run copies the source field through unchanged from the
  feed [app/cbl/CBTRN02C.cbl:428], [app/cpy/CVTRA06Y.cpy:8], while the interest
  run stamps its own transactions with a fixed marker
  [app/cbl/CBACT04C.cbl:484]; both land in the same transaction master)

- [Q-10] When a transaction would bring an account to *exactly* its credit
  limit — not one cent over — should it be approved or declined?
  (context: the check approves the equality case
  [app/cbl/CBTRN02C.cbl:407])

- [Q-11] When a single transaction breaches more than one rule — for instance
  it is both over the credit limit and arrived after the account expired —
  which reason should be reported to the business, and is reporting only one of
  them acceptable?
  (context: the expiration reason overwrites the over-limit reason, so the
  over-limit condition never appears in the rejects file
  [app/cbl/CBTRN02C.cbl:410], [app/cbl/CBTRN02C.cbl:417])

- [Q-12] Should a transaction post to an account that is closed, blocked or
  otherwise not active? If not, what should happen to it — rejection with which
  reason, or referral to someone?
  (context: the account record carries an active-status indicator
  [app/cpy/CVACT01Y.cpy:6] that the posting run never consults
  [app/cbl/CBTRN02C.cbl:393-422])

- [Q-13] Is there a separate limit for cash advances, distinct from the overall
  credit limit, and should the daily posting run enforce it?
  (context: the account record carries a cash credit limit
  [app/cpy/CVACT01Y.cpy:9] that no check in the posting run uses
  [app/cbl/CBTRN02C.cbl:403-413])

- [Q-14] If the same day's transaction file were submitted to the posting run
  twice — by operator error or after a failed run — what does the business
  expect to happen? Should the second run be a no-op, should it be refused, or
  is the responsibility entirely with operations?
  (context: nothing checks whether a transaction identifier has already been
  posted before applying its amount to the balances
  [app/cbl/CBTRN02C.cbl:547], [app/cbl/CBTRN02C.cbl:508], and the transaction
  master is reloaded from scratch each run [app/cbl/CBTRN02C.cbl:256], so the
  double application would not be visible there)

- [Q-15] What exactly should the authorisation check measure: the amount spent
  since the start of the current billing cycle, or the total outstanding
  balance on the account? Are the two expected to agree? And is it correct that
  a customer's available credit depends on how recently the interest job last
  ran, rather than on a calendar cycle?
  (context: the check uses only the two current-cycle figures
  [app/cbl/CBTRN02C.cbl:403-405] and never the account's current balance
  [app/cpy/CVACT01Y.cpy:7], even though the latter is what the posting then
  updates [app/cbl/CBTRN02C.cbl:547]. The two cycle figures are never returned
  to zero by the posting run, which only adds to them
  [app/cbl/CBTRN02C.cbl:549], [app/cbl/CBTRN02C.cbl:551]; the interest run is
  what zeroes them [app/cbl/CBACT04C.cbl:353-354] — evidence from the sibling
  unit `interest-calculation` — so "current cycle" means "since that job last
  ran on this account", not a date range; see Q-22)

- [Q-16] If updating an account's balance fails for a technical reason during
  posting, what must the system do — stop the whole run, reject that
  transaction, or alert someone? Is it ever acceptable to record the
  transaction in the transaction history when the account balance was not
  actually updated?
  (context: a failed account update sets a reason code that no later step ever
  reads; the transaction is written to the master anyway and the run continues
  with a clean return code [app/cbl/CBTRN02C.cbl:554-559],
  [app/cbl/CBTRN02C.cbl:441-442])

- [Q-17] How long must rejected-transaction records be retained for audit or
  regulatory purposes?
  (context: the rejects dataset keeps only the five most recent daily
  generations and physically erases older ones
  [app/jcl/DALYREJS.jcl:24-28])

- [Q-18] Can the daily transaction feed ever contain two records with the same
  transaction identifier — for example a resend, a correction or a reversal?
  If it can, how should the second one be treated?
  (context: the transaction identifier is the unique key of the transaction
  master [app/jcl/TRANFILE.jcl:53], the identifier is taken unchanged from the
  feed [app/cbl/CBTRN02C.cbl:425], and a collision terminates the run
  [app/cbl/CBTRN02C.cbl:566-578])

- [Q-19] Is it acceptable, under the card-scheme and data-protection rules that
  apply here, for complete card numbers to appear in job output that operators
  and anyone with access to the job log can read?
  (context: the verification program prints whole transaction records and card
  numbers to the job output [app/cbl/CBTRN01C.cbl:168],
  [app/cbl/CBTRN01C.cbl:181], [app/cbl/CBTRN01C.cbl:236])

- [Q-20] Does the business need to retrieve transactions in the exact order they
  were processed, or is "same batch / same hundredth of a second" precise
  enough? Is there any requirement that two transactions never share a
  processing stamp?
  (context: the master carries a secondary index on the processing timestamp
  declared explicitly as allowing duplicate values
  [app/jcl/TRANIDX.jcl:27-28], and the stamp is generated with only
  hundredth-of-a-second precision, zero-padded
  [app/cbl/CBTRN02C.cbl:700-701])

- [Q-21] Is the online (CICS) service expected to be available to customers and
  staff while the nightly posting run is updating the account master, or must
  it be shut down first?
  (context: the posting job shares the account and balance files without
  excluding other users [app/jcl/POSTTRAN.jcl:39-42], whereas the job that
  rebuilds the transaction master explicitly closes the online files first and
  reopens them afterwards [app/jcl/TRANFILE.jcl:22-28],
  [app/jcl/TRANFILE.jcl:116-122])

- [Q-22] The "credit used this cycle" figures that the authorisation check
  relies on are emptied by the monthly interest job, not by the daily posting
  run. What is the business's intended cycle boundary — and what is supposed to
  happen to card authorisations if the interest job is skipped, delayed, or
  fails for some accounts? Is a running total that never gets cleared, so that
  every transaction on an affected account is eventually declined as
  "over limit", an acceptable failure mode, or must the posting run be blocked
  until the reset has happened?
  (context: the daily posting run only ever ADDS to the two current-cycle
  figures [app/cbl/CBTRN02C.cbl:549], [app/cbl/CBTRN02C.cbl:551] and reads
  exactly those two — and no other balance — when deciding whether a
  transaction is within the credit limit [app/cbl/CBTRN02C.cbl:403-405],
  [app/cbl/CBTRN02C.cbl:407]. Nothing in this unit resets them. The reset is
  performed by the interest program, which sets both to zero when it updates an
  account [app/cbl/CBACT04C.cbl:353-354] — evidence read directly in the
  sibling unit `interest-calculation`, cited here because the dependency is on
  the money path and is not documented anywhere. No schedule, condition code or
  run parameter ties the two jobs together [app/jcl/POSTTRAN.jcl:1-42])
