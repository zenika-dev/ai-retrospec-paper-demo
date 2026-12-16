# Unit `authentication-and-session` — open questions

One question per `○` GAP or unresolved `◐`. Each is phrased for a domain or
operations expert who does NOT read code, and cites the anchor that raised it.
Numbered locally; the orchestrator renumbers on merge (the shared ledger
currently runs to Q-048).

---

- [Q-01] Is the list of ten sign-on accounts (five named "ADMIN", five named
  "USER") the real user population of this application, or demonstration data
  that a real installation replaces? If it is demo data, who owns the real
  list and where does it come from?
  (context: [app/jcl/DUSRSECJ.jcl:35-44])

- [Q-02] Are staff genuinely expected to sign on with a password that is the
  same for every account, or has the password been changed since the system was
  set up? If it has, by what process — there is no password-change function
  anywhere in this part of the system. Any replacement password would also have
  to be exactly eight characters and all capitals to be usable (see Q-10 and
  Q-07), so please confirm what has actually been set.
  (context: [app/jcl/DUSRSECJ.jcl:35-44], [app/cpy/CSUSR01Y.cpy:21],
  [app/cbl/COSGN00C.cbl:223])

- [Q-03] Is there a business or regulatory requirement that sign-on passwords
  be unreadable at rest? Today the password is held and compared as ordinary
  readable text, so anyone able to read the security file or the set-up job can
  read every password.
  (context: [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223])

- [Q-04] Should the sign-on screen tell the person whether the user id exists?
  Today an unknown id and a known id with the wrong password produce two
  different messages, so anyone can discover which user ids are valid. Is that
  distinction wanted for helpdesk reasons, or should both say the same thing?
  (context: [app/cbl/COSGN00C.cbl:242], [app/cbl/COSGN00C.cbl:249])

- [Q-05] What is the intended policy after repeated failed sign-on attempts —
  how many are allowed, should the account lock, and for how long? Nothing
  counts, delays or blocks attempts today, and the security record has no place
  to store an attempt count or a lock.
  (context: [app/cbl/COSGN00C.cbl:209-257], [app/cpy/CSUSR01Y.cpy:17-23])

- [Q-06] Must successful and failed sign-ons be recorded for audit — who signed
  on, when, from which terminal? Nothing is written anywhere today, so a
  sign-on leaves no trace.
  (context: [app/cbl/COSGN00C.cbl:211-219])

- [Q-07] Are passwords meant to be case-sensitive? Today whatever the person
  types is converted to capitals before it is checked, so "password" and
  "PASSWORD" are the same, and a password stored in lower case could never be
  accepted.
  (context: [app/cbl/COSGN00C.cbl:135-136], [app/cbl/COSGN00C.cbl:223])

- [Q-08] Is the eight-character limit on user ids and passwords a business
  rule, a screen constraint, or an accident of the original design? Are there
  minimum length or complexity rules that should apply and currently do not?
  Note that for the password it is not merely a maximum: in practice the
  password has to be EXACTLY eight characters to be usable at all (see Q-10),
  which is a rule nobody wrote down and nobody can see on the screen. Should
  the replacement keep a fixed length, or accept shorter passwords?
  (context: [app/bms/COSGN00.bms:156-160], [app/bms/COSGN00.bms:175-180],
  [app/cbl/COSGN00C.cbl:223])

- [Q-09] The sign-on screen sends the password field pre-filled with eight
  underscore characters. Has anyone reported that pressing ENTER without typing
  a password gives a "wrong password" message rather than "please enter
  password"? Is that the behaviour the business expects?
  (context: [app/bms/COSGN00.bms:175-180], [app/cbl/COSGN00C.cbl:123-127])

- [Q-10] The password box arrives on the screen already filled with eight
  underscore characters. If someone types a password shorter than eight — say
  six — the last two positions still hold underscores when they press ENTER,
  and the system compares all eight positions exactly. So a password of fewer
  than eight characters can never be accepted unless the person deliberately
  presses the space bar to blank out the leftover positions, which nothing on
  the screen tells them to do. Is every password in this business exactly eight
  characters long, and has anyone ever been unable to sign on with a short
  password they believed was correct? (The user id box does NOT behave this
  way — it is not pre-filled.)
  (context: [app/bms/COSGN00.bms:175-180], [app/cbl/COSGN00C.cbl:223],
  [app/bms/COSGN00.bms:156-160])

- [Q-11] Besides "administrator" and "regular user", are there other kinds of
  user the business needs (read-only, supervisor, auditor, service account)?
  Today only a single one-character role exists and only the value meaning
  "administrator" is recognised.
  (context: [app/cpy/COCOM01Y.cpy:26-28], [app/cbl/COSGN00C.cbl:230])

- [Q-12] If a user's role value is blank, missing or something unexpected,
  should that person be let in as a regular user or refused? Today they are let
  in as a regular user.
  (context: [app/cbl/COSGN00C.cbl:230-240])

- [Q-13] Once someone has signed on, can they reach the administrator screens
  or any other function without signing on again — for example by typing a
  different transaction code straight at the terminal? Which screens is the
  business relying on sign-on to protect? And in the other direction: is the
  sign-on screen only ever reached by the person typing its transaction code,
  or does some other program hand control to it? We can see that the sign-on
  program ignores anything a caller would pass it, but nothing in the files we
  hold can tell us whether such a caller exists.
  (context: [app/cbl/COSGN00C.cbl:231-239], [app/cpy/COCOM01Y.cpy:25-28],
  [app/cbl/COSGN00C.cbl:64-67], [app/cbl/COSGN00C.cbl:72-73])

- [Q-14] Is a signed-on session supposed to expire — after a period of
  inactivity, at end of day, or not at all? Nothing in the session context
  records when sign-on happened or when it should stop being valid.
  (context: [app/cpy/COCOM01Y.cpy:19-31], [app/cbl/COSGN00C.cbl:224-228])

- [Q-15] Does the installation have a central security product (such as RACF or
  an equivalent) that owns user identities, and if so should this application
  be using it instead of its own private user file?
  (context: [app/cbl/COSGN00C.cbl:211-219])

- [Q-16] Is it acceptable for the sign-on screen — visible before anyone has
  proved who they are — to display the name of the mainframe region and system
  it is running on?
  (context: [app/cbl/COSGN00C.cbl:198-204], [app/bms/COSGN00.bms:80-93])

- [Q-17] Which physical user file does the online sign-on actually read? The
  program refers to it by a short internal name only; we have matched it by
  name and size to the file the set-up job builds, but nothing in the code
  proves the link. Who maintains that mapping?
  (context: [app/cbl/COSGN00C.cbl:39], [app/jcl/DUSRSECJ.jcl:64])

- [Q-18] How are users added, changed or removed in day-to-day operation?
  Re-running the set-up job rebuilds the file from its built-in list and would
  discard anything added since. Is there another procedure, and who is
  authorised to run it?
  (context: [app/jcl/DUSRSECJ.jcl:62-73], [app/jcl/DUSRSECJ.jcl:87])

- [Q-19] Is the user set-up job allowed to run while the online application is
  available to staff? It deletes and rebuilds the user file without first
  taking it out of service online.
  (context: [app/jcl/DUSRSECJ.jcl:58-88])

- [Q-20] When the user file cannot be reached at all — not there, not open,
  hardware error — the screen says only "Unable to verify the User". Who should
  be alerted when that happens, and does the business need a distinguishable
  message or an operations alarm?
  (context: [app/cbl/COSGN00C.cbl:252-256])

- [Q-21] Should the sign-on screen offer anything besides ENTER and F3 — for
  instance a "forgotten password" or "change password" path? Today every other
  key is simply rejected as invalid.
  (context: [app/cbl/COSGN00C.cbl:91-94], [app/bms/COSGN00.bms:205])

- [Q-22] The screen header shows the date as a two-digit year. Is that
  acceptable to the business, or is a four-digit year required on operator
  screens?
  (context: [app/cbl/COSGN00C.cbl:188], [app/cpy/CSDAT01Y.cpy:30-35])

- [Q-23] The user's first and last names are held on the security record but
  are never shown anywhere during or after sign-on. Was the intention to greet
  the user by name, or are those fields kept purely for administration?
  (context: [app/cpy/CSUSR01Y.cpy:19-20], [app/cbl/COSGN00C.cbl:224-228])

- [Q-24] Is the card number a purely numeric value across the business? The
  session context declares it as digits only, while the stored records
  elsewhere in the system treat it as free text — which is correct for the
  business?
  (context: [app/cpy/COCOM01Y.cpy:41])

- [Q-25] When a sign-on fails, the screen is redrawn with the error message —
  and the way the program is built, the password just typed goes back down the
  line to the terminal along with it. It is not shown to anyone: the password
  box is set to display nothing. But the value is in the terminal's memory
  rather than only in the mainframe's. Does the business consider that
  acceptable for the terminals and emulators actually in use (including any
  that record or replay sessions, or run over a network), or must the
  replacement clear the password before redrawing? Is there a policy or audit
  finding on this already?
  (context: [app/cbl/COSGN00C.cbl:151-157], [app/cpy-bms/COSGN00.CPY:85],
  [app/bms/COSGN00.bms:175])

- [Q-26] After a failed sign-on, the user id stays filled in on the screen so
  the person only has to retype the password. Is that the behaviour the
  business wants kept? It is not written anywhere in the program — it happens
  as a side effect of how the screen is redrawn — so a rewrite would not
  reproduce it unless it is asked for. Should the password box likewise keep or
  clear whatever was typed?
  (context: [app/bms/COSGN00.bms:156], [app/cbl/COSGN00C.cbl:151-157],
  [app/cpy-bms/COSGN00.CPY:85])
