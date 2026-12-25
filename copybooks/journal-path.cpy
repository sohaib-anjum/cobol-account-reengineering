      *> ACCOUNT_FILE names the journal. Default: account.dat.
       FIND-JOURNAL.
           MOVE SPACES TO JOURNAL-PATH
           ACCEPT JOURNAL-PATH FROM ENVIRONMENT "ACCOUNT_FILE"
           IF JOURNAL-PATH = SPACES
               MOVE "account.dat" TO JOURNAL-PATH
           END-IF.
